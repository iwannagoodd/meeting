"""短信生成技能 - 用 LLM 生成标准 JSON 格式通知"""
from typing import List, Dict
from pydantic import BaseModel
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import LLM_API_KEY, LLM_MODEL, LLM_BASE_URL


class NotificationAgentInput(BaseModel):
    """通知生成输入"""
    meeting_title: str
    meeting_time: str
    meeting_location: str
    attendees: List[str]
    agenda: List[str]
    special_notes: str = ""


class SMSGenerator:
    """短信生成器 - 使用 LLM 生成个性化通知"""

    SYSTEM_PROMPT = """你是一个专业的会议通知助手。请根据会议信息为指定参会人生成简洁、专业的通知短信。

要求：
1. 语气正式但友好
2. 包含所有关键信息（时间、地点、主题）
3. 长度控制在 140 字以内
4. 结尾包含确认回复提示"""

    def __init__(self):
        self.llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=LLM_API_KEY,
            base_url=LLM_BASE_URL,
            temperature=0.5,
        )

    def generate(self, meeting_info: NotificationAgentInput) -> List[Dict]:
        """为每个参会人用 LLM 生成个性化通知"""
        notifications = []
        agenda_text = ""
        if meeting_info.agenda:
            if len(meeting_info.agenda) <= 3:
                agenda_text = "、" .join(meeting_info.agenda)
            else:
                agenda_text = f"共{len(meeting_info.agenda)}项"

        for attendee in meeting_info.attendees:
            content = self._generate_sms_for_attendee(
                attendee, meeting_info, agenda_text
            )
            notifications.append({
                "recipient": attendee,
                "content": content,
                "metadata": {
                    "meeting_title": meeting_info.meeting_title,
                    "meeting_time": meeting_info.meeting_time,
                    "meeting_location": meeting_info.meeting_location,
                    "generated_at": datetime.now().isoformat()
                }
            })

        return notifications

    def _generate_sms_for_attendee(
        self, attendee: str, info: NotificationAgentInput, agenda_text: str
    ) -> str:
        """用 LLM 为单个参会人生成通知短信"""
        user_prompt = f"""请为参会人 {attendee} 生成一条会议通知短信：

会议主题：{info.meeting_title}
时间：{info.meeting_time}
地点：{info.meeting_location}
议程：{agenda_text}
{'备注：' + info.special_notes if info.special_notes else ''}

请直接输出短信内容，不要加引号或其他格式。"""

        try:
            messages = [
                SystemMessage(content=self.SYSTEM_PROMPT),
                HumanMessage(content=user_prompt),
            ]
            response = self.llm.invoke(messages)
            return response.content.strip()
        except Exception:
            # fallback
            return self._build_sms_content(
                name=attendee,
                title=info.meeting_title,
                time=info.meeting_time,
                location=info.meeting_location,
                agenda=agenda_text,
                notes=info.special_notes
            )

    def _build_sms_content(
        self, name: str, title: str, time: str, location: str, agenda: str, notes: str
    ) -> str:
        """拼接短信回退方案"""
        parts = [
            f"【会议通知】{name}您好，",
            f"会议主题：{title}",
            f"时间：{time}",
            f"地点：{location}",
        ]
        if agenda:
            parts.append(f"议程：{agenda}")
        if notes:
            parts.append(f"备注：{notes}")
        parts.append("收到请回复，谢谢！")
        return " | ".join(parts)
