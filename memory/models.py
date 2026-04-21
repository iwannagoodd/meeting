"""Memory data models"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class MemoryRecord(BaseModel):
    """Memory record for persistence"""
    id: str = Field(default_factory=lambda: f"mem_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    meeting_id: str
    memory_type: str  # summary, preference, action_item, knowledge
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
