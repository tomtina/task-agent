from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, Literal


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ConfirmationPayload(BaseModel):
    name: str
    description: str
    deadline: Optional[str] = None
    deadline_display: Optional[str] = None
    estimated_duration: int
    priority: int
    labels: list[str] = []
    confidence_notes: list[str] = []


class AgentResponse(BaseModel):
    type: Literal["text", "task_confirmation", "error"]
    content: Optional[str] = None
    data: Optional[ConfirmationPayload] = None
    session_id: str
