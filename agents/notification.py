"""通知 Agent - 生成和发送会议通知"""
from typing import List
from agents.base import BaseAgent
from graph.state import MeetingState, NotificationMessage
from skills.sms_generator import SMSGenerator, NotificationAgentInput


class NotificationAgent(BaseAgent):
    """
    通知 Agent
    职责：
    1. 根据会议信息生成通知短信
    2. 输出标准 JSON 格式
    3. （可选）调用短信服务发送
    """

    def __init__(self):
        super().__init__("NotificationAgent")
        self.sms_generator = SMSGenerator()

    def process(self, state: MeetingState) -> MeetingState:
        """生成会议通知"""
        self._log("开始生成会议通知...")

        meeting_info = state.get("meeting_info")
        if not meeting_info:
            state = self._add_error(state, "没有会议信息，无法生成通知")
            return state

        if not meeting_info.attendees:
            state = self._add_error(state, "没有参会人员列表，无法生成通知")
            return state

        # 构建输入
        input_data = NotificationAgentInput(
            meeting_title=meeting_info.title or "未命名会议",
            meeting_time=meeting_info.time or "待定",
            meeting_location=meeting_info.location or "待定",
            attendees=meeting_info.attendees,
            agenda=meeting_info.agenda,
            special_notes=""
        )

        # 生成通知
        notifications = self.sms_generator.generate(input_data)

        # 转换为 NotificationMessage 对象
        state["notification_messages"] = [
            NotificationMessage(
                recipient=notif["recipient"],
                content=notif["content"],
                json_payload=notif
            )
            for notif in notifications
        ]

        self._log(f"已生成 {len(state['notification_messages'])} 条通知")

        # 输出 JSON 格式预览
        self._log_json_preview(notifications)

        return state

    def _log_json_preview(self, notifications: List[dict]):
        """输出 JSON 格式预览"""
        import json
        json_output = {
            "meeting_title": notifications[0]["metadata"]["meeting_title"] if notifications else "",
            "notifications": notifications
        }
        self._log("JSON 输出预览:")
        self._log(json.dumps(json_output, ensure_ascii=False, indent=2)[:500] + "...")
