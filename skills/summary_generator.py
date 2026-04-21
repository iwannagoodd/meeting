"""总结生成技能"""
from typing import List, Optional


class SummaryGenerator:
    """文本总结生成器"""

    AGENDA_SUMMARY_PROMPT = """请分析以下会议文档，提取：
1. 会议主题
2. 会议时间
3. 会议地点
4. 参会人员列表
5. 议程项目列表

文档内容：
{document}

请以 JSON 格式返回，key 为：title, time, location, attendees, agenda
"""

    MEETING_SUMMARY_PROMPT = """请总结以下会议记录，包括：
1. 会议要点（3-5 条）
2. 达成的决议
3. 待办事项（包含负责人）

会议记录：
{notes}
"""

    def __init__(self):
        pass

    def generate_agenda_summary(self, document_content: str) -> str:
        """生成会前文档摘要"""
        return self.AGENDA_SUMMARY_PROMPT.format(document=document_content)

    def generate_meeting_summary(self, meeting_notes: str) -> str:
        """生成会后总结"""
        return self.MEETING_SUMMARY_PROMPT.format(notes=meeting_notes)

    def extract_key_info(self, text: str, info_type: str = "meeting_info") -> str:
        """
        提取关键信息
        info_type: "meeting_info" | "action_items" | "decisions"
        """
        prompts = {
            "meeting_info": "从以下文本中提取会议基本信息（时间、地点、人员、议程）：\n{text}",
            "action_items": "从以下文本中提取所有待办事项和负责人：\n{text}",
            "decisions": "从以下文本中提取所有达成的决议：\n{text}",
        }
        return prompts.get(info_type, "").format(text=text)
