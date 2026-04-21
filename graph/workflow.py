"""LangGraph 工作流定义"""
from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from graph.state import MeetingState
from config import GRAPH_CHECKPOINT_PATH, MeetingPhase


def create_meeting_graph():
    """
    创建会议助手工作流图

    流程：
    START -> KnowledgeAgent -> PreMeetingAgent -> NotificationAgent -> END

    会中模式：
    START -> InMeetingAgent (循环) -> END

    会后模式：
    START -> PostMeetingAgent -> END
    """

    # 导入 Agent
    from agents.knowledge import KnowledgeAgent
    from agents.pre_meeting import PreMeetingAgent
    from agents.notification import NotificationAgent
    from agents.in_meeting import InMeetingAgent
    from agents.post_meeting import PostMeetingAgent

    # 初始化 Agent
    knowledge_agent = KnowledgeAgent()
    pre_meeting_agent = PreMeetingAgent()
    notification_agent = NotificationAgent()
    in_meeting_agent = InMeetingAgent()
    post_meeting_agent = PostMeetingAgent()

    # 创建图
    builder = StateGraph(MeetingState)

    # 添加节点
    builder.add_node("knowledge", knowledge_agent.process)
    builder.add_node("pre_meeting", pre_meeting_agent.process)
    builder.add_node("notification", notification_agent.process)
    builder.add_node("in_meeting", in_meeting_agent.process)
    builder.add_node("post_meeting", post_meeting_agent.process)

    # 设置入口
    builder.set_entry_point("knowledge")

    # 定义边
    builder.add_edge("knowledge", "pre_meeting")
    builder.add_edge("pre_meeting", "notification")
    builder.add_edge("notification", END)

    # 会中和会后流程（通过条件边控制）
    # 实际使用时通过初始状态控制进入哪个流程

    # 编译图
    graph = builder.compile(
        checkpointer=SqliteSaver.from_conn_string(str(GRAPH_CHECKPOINT_PATH))
    )

    return graph


def create_simple_graph():
    """
    创建简化版工作流（用于 Demo）
    只包含会前流程
    """
    from agents.knowledge import KnowledgeAgent
    from agents.pre_meeting import PreMeetingAgent
    from agents.notification import NotificationAgent

    knowledge_agent = KnowledgeAgent()
    pre_meeting_agent = PreMeetingAgent()
    notification_agent = NotificationAgent()

    builder = StateGraph(MeetingState)

    builder.add_node("knowledge", knowledge_agent.process)
    builder.add_node("pre_meeting", pre_meeting_agent.process)
    builder.add_node("notification", notification_agent.process)

    builder.set_entry_point("knowledge")
    builder.add_edge("knowledge", "pre_meeting")
    builder.add_edge("pre_meeting", "notification")
    builder.add_edge("notification", END)

    return builder.compile()
