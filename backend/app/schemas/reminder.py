from pydantic import BaseModel


class ReminderResponse(BaseModel):
    id: int
    task_id: int
    reminder_time: str
    reminder_type: str
    is_sent: bool
    created_at: str

    model_config = {"from_attributes": True}
