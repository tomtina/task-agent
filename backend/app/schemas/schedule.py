from pydantic import BaseModel, Field
from typing import Optional


class ScheduleResponse(BaseModel):
    id: int
    task_id: int
    subtask_id: Optional[int]
    scheduled_start: str
    scheduled_end: str
    actual_start: Optional[str]
    actual_end: Optional[str]
    is_completed: bool
    created_at: str

    model_config = {"from_attributes": True}


class ScheduleUpdate(BaseModel):
    scheduled_start: Optional[str] = None
    scheduled_end: Optional[str] = None
    actual_start: Optional[str] = None
    actual_end: Optional[str] = None
    is_completed: Optional[bool] = None
