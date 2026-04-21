"""状态管理和数据模型定义"""
from typing import TypedDict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field


# ==================== Pydantic 数据模型 ====================

class MeetingInfo(BaseModel):
    """会议基本信息"""
    meeting_id: str = Field(default_factory=lambda: f"mtg_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    title: str = ""
    time: str = ""
    location: str = ""
    attendees: List[str] = Field(default_factory=list)  # 参会人员
    agenda: List[str] = Field(default_factory=list)  # 议程
    raw_content: str = ""  # 原始文档内容


class Document(BaseModel):
    """上传的文档"""
    id: str = Field(default_factory=lambda: f"doc_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    filename: str
    filepath: str
    content: str = ""
    summary: str = ""
    uploaded_at: datetime = Field(default_factory=datetime.now)


class KnowledgeItem(BaseModel):
    """知识库条目"""
    id: str = Field(default_factory=lambda: f"kb_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    source_doc_id: str
    content: str
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)


class NotificationMessage(BaseModel):
    """通知消息"""
    recipient: str  # 接收人
    phone: str = ""  # 手机号
    content: str  # 短信内容
    json_payload: dict = Field(default_factory=dict)  # JSON 格式 payload
    sent: bool = False


class MeetingNote(BaseModel):
    """会议笔记"""
    timestamp: datetime = Field(default_factory=datetime.now)
    speaker: str = ""
    content: str
    is_action_item: bool = False


class ActionItem(BaseModel):
    """待办事项"""
    id: str = Field(default_factory=lambda: f"ai_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    description: str
    assignee: str = ""
    due_date: str = ""
    status: str = "pending"  # pending, in_progress, completed
    source_note_id: str = ""


class Task(BaseModel):
    """会后追踪任务"""
    id: str = Field(default_factory=lambda: f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    description: str
    assignee: str
    deadline: str = ""
    status: str = "pending"
    related_action_item_id: str = ""


class Message(BaseModel):
    """对话消息"""
    role: str  # user, assistant, system
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class Memory(BaseModel):
    """长期记忆"""
    id: str = Field(default_factory=lambda: f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    type: str  # meeting_summary, user_preference, action_item
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)


# ==================== LangGraph State ====================

class MeetingState(TypedDict):
    """会议助手共享状态"""
    # 基础信息
    meeting_id: str
    meeting_info: Optional[MeetingInfo]

    # 文档与知识
    uploaded_docs: List[Document]
    knowledge_base: List[KnowledgeItem]

    # 会前输出
    agenda_summary: str
    notification_messages: List[NotificationMessage]

    # 会中状态
    meeting_phase: str  # "pre", "in", "post"
    realtime_notes: List[MeetingNote]
    action_items: List[ActionItem]

    # 会后输出
    final_summary: str
    follow_up_tasks: List[Task]

    # 对话与记忆
    conversation_history: List[Message]
    long_term_memory: List[Memory]

    # 错误处理
    errors: List[str]
