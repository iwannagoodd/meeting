"""会后 Agent - 生成总结和追踪任务"""
from agents.base import BaseAgent
from graph.state import MeetingState, Task
from memory.models import MemoryRecord


class PostMeetingAgent(BaseAgent):
    """
    会后 Agent
    职责：
    1. 用 LLM 生成会议总结报告
    2. 创建追踪任务
    3. 保存长期记忆
    """

    def __init__(self):
        super().__init__("PostMeetingAgent")

    def process(self, state: MeetingState) -> MeetingState:
        """处理会后总结流程"""
        self._log("开始会后总结...")

        if not state["realtime_notes"]:
            state = self._add_error(state, "没有会议记录，无法生成总结")
            return state

        notes_text = "\n".join([
            f"[{note.timestamp.strftime('%H:%M')}] {note.speaker}: {note.content}"
            for note in state["realtime_notes"]
        ])

        state["final_summary"] = self._generate_summary(notes_text, state)

        for action_item in state["action_items"]:
            task = Task(
                description=action_item.description,
                assignee=action_item.assignee,
                related_action_item_id=action_item.id
            )
            state["follow_up_tasks"].append(task)

        self._log(f"生成总结：{len(state['final_summary'])} 字符")
        self._log(f"创建追踪任务：{len(state['follow_up_tasks'])} 个")

        return state

    def _generate_summary(self, notes_text: str, state: MeetingState = None) -> str:
        """用 LLM 生成会议纪要"""
        system = """你是一个专业的会议纪要生成助手。请根据会议记录生成结构化的会议纪要，包含：
1. 会议要点（3-5条）
2. 达成的决议
3. 待办事项（包含负责人）
请使用 Markdown 格式输出。"""

        action_items_text = ""
        if state:
            items = state.get("action_items", [])
            if items:
                action_items_text = "\n已知待办事项：\n" + "\n".join(
                    f"- {item.description}（负责人：{item.assignee or '待定'}）" for item in items
                )

        user = f"请根据以下会议记录生成会议纪要：\n\n{notes_text[:4000]}{action_items_text}"
        result = self._call_llm(system, user)
        return result if result else self._build_simple_summary(notes_text, state)

    def _build_simple_summary(self, notes_text: str, state: MeetingState = None) -> str:
        """简单拼接回退"""
        lines = notes_text.split("\n")
        summary_parts = ["# 会议纪要", "", "## 讨论要点"]
        for i, line in enumerate(lines[:10], 1):
            summary_parts.append(f"{i}. {line}")
        if state:
            action_items = [note for note in state.get("realtime_notes", []) if note.is_action_item]
            if action_items:
                summary_parts.extend(["", "## 待办事项"])
                for item in action_items:
                    summary_parts.append(f"- [ ] {item.content}")
        return "\n".join(summary_parts)
