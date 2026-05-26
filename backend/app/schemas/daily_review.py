from pydantic import BaseModel, Field
from typing import Optional


class DailyReviewResponse(BaseModel):
    id: int
    date: str
    total_tasks: int
    completed_tasks: int
    overdue_tasks: int
    completion_rate: float
    summary: str
    created_at: str

    model_config = {"from_attributes": True}


class DailyReviewGenerateRequest(BaseModel):
    date: str = Field(..., description="日期 YYYY-MM-DD")
