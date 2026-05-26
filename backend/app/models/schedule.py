from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Schedule(Base):
    __tablename__ = "schedules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    subtask_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("subtasks.id", ondelete="CASCADE"), nullable=True)
    scheduled_start: Mapped[str] = mapped_column(String(30), nullable=False)
    scheduled_end: Mapped[str] = mapped_column(String(30), nullable=False)
    actual_start: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    actual_end: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    is_completed: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[str] = mapped_column(String(30), default=lambda: datetime.now().isoformat())

    task: Mapped["Task"] = relationship("Task", back_populates="schedules")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "subtask_id": self.subtask_id,
            "scheduled_start": self.scheduled_start,
            "scheduled_end": self.scheduled_end,
            "actual_start": self.actual_start,
            "actual_end": self.actual_end,
            "is_completed": bool(self.is_completed),
            "created_at": self.created_at,
        }
