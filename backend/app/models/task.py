import json
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Float, Text, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    priority: Mapped[int] = mapped_column(Integer, default=3)
    priority_score: Mapped[float] = mapped_column(Float, default=0.0)
    estimated_duration: Mapped[int] = mapped_column(Integer, default=60)  # minutes
    deadline: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)  # ISO 8601
    status: Mapped[str] = mapped_column(String(20), default="pending")
    labels: Mapped[str] = mapped_column(Text, default="[]")  # JSON array
    parent_task_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("tasks.id"), nullable=True)
    progress_note: Mapped[str] = mapped_column(Text, default="")
    confirmed_at: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    created_at: Mapped[str] = mapped_column(String(30), default=lambda: datetime.now().isoformat())
    updated_at: Mapped[str] = mapped_column(String(30), default=lambda: datetime.now().isoformat())

    subtasks: Mapped[list["Subtask"]] = relationship("Subtask", back_populates="task", cascade="all, delete-orphan")
    schedules: Mapped[list["Schedule"]] = relationship("Schedule", back_populates="task", cascade="all, delete-orphan")
    reminders: Mapped[list["Reminder"]] = relationship("Reminder", back_populates="task", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("priority BETWEEN 1 AND 5", name="ck_task_priority"),
        CheckConstraint(
            "status IN ('pending','in_progress','completed','cancelled')",
            name="ck_task_status",
        ),
    )

    def get_labels(self) -> list[str]:
        return json.loads(self.labels) if self.labels else []

    def set_labels(self, labels: list[str]):
        self.labels = json.dumps(labels, ensure_ascii=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "priority": self.priority,
            "priority_score": self.priority_score,
            "estimated_duration": self.estimated_duration,
            "deadline": self.deadline,
            "status": self.status,
            "labels": self.get_labels(),
            "parent_task_id": self.parent_task_id,
            "progress_note": self.progress_note,
            "confirmed_at": self.confirmed_at,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
