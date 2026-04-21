"""会前 Agent - 准备会议"""
import json
from agents.base import BaseAgent
from graph.state import MeetingState, MeetingInfo


class PreMeetingAgent(BaseAgent):
    """
    会前准备 Agent
    职责：
    1. 用 LLM 分析会议文档
    2. 提取会议信息（时间、地点、人员、议程）
    3. 用 LLM 生成议程摘要
    """

    def __init__(self):
        super().__init__("PreMeetingAgent")

    def process(self, state: MeetingState) -> MeetingState:
        """处理会前准备流程"""
        self._log("开始会前准备...")

        if not state["uploaded_docs"]:
            state = self._add_error(state, "没有上传的文档，无法准备会议")
            return state

        all_content = "\n\n".join([doc.content for doc in state["uploaded_docs"] if doc.content])

        if not all_content:
            state = self._add_error(state, "文档内容为空")
            return state

        meeting_info = self._extract_meeting_info(all_content)
        state["meeting_info"] = meeting_info
        state["meeting_id"] = meeting_info.meeting_id

        state["agenda_summary"] = self._generate_agenda_summary(meeting_info)

        self._log(f"会议信息提取完成：{meeting_info.title}")
        self._log(f"参会人员：{len(meeting_info.attendees)} 人")
        self._log(f"议程项目：{len(meeting_info.agenda)} 项")

        return state

    def _extract_meeting_info(self, content: str) -> MeetingInfo:
        """用 LLM 从文档内容提取会议信息"""
        system = """你是一个会议信息提取助手。请从给定的会议文档中提取以下信息，以JSON格式返回：
{
  "title": "会议主题",
  "time": "会议时间",
  "location": "会议地点",
  "attendees": ["参会人员1", "参会人员2"],
  "agenda": ["议程1", "议程2"]
}
如果某项信息无法提取，对应值设为空字符串或空列表。只返回JSON，不要其他内容。"""

        user = f"请从以下文档中提取会议信息：\n\n{content[:4000]}"
        result = self._call_llm(system, user)

        info = MeetingInfo(raw_content=content)

        if result:
            try:
                # 清理可能的 markdown 标记
                cleaned = result.strip().strip("`").strip()
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:].strip()
                data = json.loads(cleaned)
                info.title = data.get("title", "")
                info.time = data.get("time", "")
                info.location = data.get("location", "")
                info.attendees = data.get("attendees", [])
                info.agenda = data.get("agenda", [])
                return info
            except (json.JSONDecodeError, AttributeError):
                self._log("LLM 返回的 JSON 解析失败，使用规则回退")

        # fallback: 规则匹配
        return self._extract_by_rules(content)

    def _extract_by_rules(self, content: str) -> MeetingInfo:
        """规则匹配回退方案"""
        info = MeetingInfo(raw_content=content)
        lines = content.strip().split("\n")
        if lines:
            info.title = lines[0].strip()
        for line in lines:
            line = line.strip()
            if "时间" in line or "日期" in line:
                info.time = line.split(":", 1)[-1].strip() if ":" in line else line
            elif "地点" in line or "地址" in line:
                info.location = line.split(":", 1)[-1].strip() if ":" in line else line
            elif "参会" in line or "人员" in line or "出席" in line:
                names_part = line.split(":", 1)[-1] if ":" in line else line
                info.attendees = [n.strip() for n in names_part.replace("、", ",").split(",") if n.strip()]
            elif "议程" in line or "议题" in line:
                agenda_part = line.split(":", 1)[-1] if ":" in line else line
                info.agenda = [a.strip() for a in agenda_part.replace("、", ",").split(",") if a.strip()]
        return info

    def _generate_agenda_summary(self, meeting_info: MeetingInfo) -> str:
        """用 LLM 生成议程摘要"""
        system = "你是一个会议议程摘要助手。请根据会议信息生成一段简洁的中文议程摘要，不超过200字。"
        user = f"""会议主题：{meeting_info.title}
时间：{meeting_info.time}
地点：{meeting_info.location}
参会人员：{', '.join(meeting_info.attendees) if meeting_info.attendees else '待定'}
议程：{'、'.join(meeting_info.agenda) if meeting_info.agenda else '待定'}

请生成议程摘要。"""

        result = self._call_llm(system, user)
        return result if result else self._build_simple_summary(meeting_info)

    def _build_simple_summary(self, meeting_info: MeetingInfo) -> str:
        """简单拼接回退"""
        parts = [f"会议主题：{meeting_info.title}"]
        if meeting_info.time:
            parts.append(f"会议时间：{meeting_info.time}")
        if meeting_info.location:
            parts.append(f"会议地点：{meeting_info.location}")
        if meeting_info.attendees:
            parts.append(f"参会人员：{', '.join(meeting_info.attendees)}")
        if meeting_info.agenda:
            parts.append(f"会议议程：{'、'.join(meeting_info.agenda)}")
        return "\n".join(parts)
