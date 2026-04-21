"""会中 Agent - 实时会议支持"""
from datetime import datetime
from agents.base import BaseAgent
from graph.state import MeetingState, MeetingNote, ActionItem


class InMeetingAgent(BaseAgent):
    """
    会中 Agent
    职责：
    1. 记录实时会议笔记
    2. 用 LLM 判断和提取待办事项
    """

    def __init__(self):
        super().__init__("InMeetingAgent")

    def process(self, state: MeetingState) -> MeetingState:
        """处理会中流程"""
        self._log("会中支持已激活...")

        notes_to_process = [
            note for note in state["realtime_notes"]
            if note.is_action_item and not self._has_matching_action_item(state, note)
        ]

        for note in notes_to_process:
            action_item = self._extract_action_item(note)
            if action_item:
                state["action_items"].append(action_item)
                self._log(f"提取待办事项：{action_item.description[:30]}...")

        return state

    def add_note(self, state: MeetingState, content: str, speaker: str = "") -> MeetingState:
        """添加会议笔记"""
        is_action = self._is_action_item(content)
        note = MeetingNote(
            timestamp=datetime.now(),
            speaker=speaker,
            content=content,
            is_action_item=is_action
        )
        state["realtime_notes"].append(note)
        self._log(f"添加笔记：{content[:50]}...")
        return state

    def _is_action_item(self, text: str) -> bool:
        """用 LLM 判断是否是待办事项"""
        system = '你是一个待办事项识别助手。判断给定文本是否包含待办事项或行动项。只回答"是"或"否"。'
        user = f"以下文本是否包含待办事项？\n\n{text}"
        result = self._call_llm(system, user)
        if result:
            return "是" in result
        # fallback
        action_keywords = ["需要", "负责", "跟进", "完成", "处理", "待办", "TODO", "action"]
        return any(keyword in text for keyword in action_keywords)

    def _extract_action_item(self, note: MeetingNote) -> ActionItem:
        """用 LLM 从笔记中提取结构化待办事项"""
        system = '你是一个待办事项提取助手。请从给定文本中提取待办事项的描述和负责人，以JSON格式返回：{"description": "待办事项描述", "assignee": "负责人"}。只返回JSON。'
        user = f"请从以下文本中提取待办事项：\n\n{note.content}"
        result = self._call_llm(system, user)

        description = note.content
        assignee = note.speaker

        if result:
            import json
            try:
                cleaned = result.strip().strip("`").strip()
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:].strip()
                data = json.loads(cleaned)
                description = data.get("description", note.content)
                assignee = data.get("assignee", note.speaker) or assignee
            except (json.JSONDecodeError, AttributeError):
                pass

        return ActionItem(
            description=description,
            assignee=assignee,
            source_note_id=str(note.timestamp.timestamp())
        )

    def _has_matching_action_item(self, state: MeetingState, note: MeetingNote) -> bool:
        """检查是否已存在匹配的待办事项"""
        for item in state["action_items"]:
            if item.source_note_id == str(note.timestamp.timestamp()):
                return True
        return False
