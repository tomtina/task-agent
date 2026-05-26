from __future__ import annotations
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class TaskCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=500, description="任务名称")
    description: str = Field(default="")
    priority: int = Field(default=3, ge=1, le=5)
    estimated_duration: int = Field(default=60, ge=5, le=480, description="预估耗时(分钟)")
    deadline: Optional[str] = None
    labels: list[str] = Field(default_factory=list)

    @field_validator("deadline")
    @classmethod
    def validate_deadline(cls, v: str | None) -> str | None:
        if v is not None:
            datetime.fromisoformat(v)
        return v


class TaskUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    estimated_duration: Optional[int] = Field(default=None, ge=5, le=480)
    deadline: Optional[str] = None
    status: Optional[str] = None
    labels: Optional[list[str]] = None
    progress_note: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    name: str
    description: str
    priority: int
    priority_score: float
    estimated_duration: int
    deadline: Optional[str]
    status: str
    labels: list[str]
    parent_task_id: Optional[int]
    progress_note: str
    confirmed_at: Optional[str]
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class TaskProgressUpdate(BaseModel):
    progress_note: str = Field(..., min_length=1, description="进度描述")


class TaskConfirmRequest(BaseModel):
    session_id: str
    name: str
    description: str = ""
    priority: int = Field(default=3, ge=1, le=5)
    estimated_duration: int = Field(default=60, ge=5, le=480)
    deadline: Optional[str] = None
    labels: list[str] = Field(default_factory=list)
