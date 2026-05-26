from datetime import datetime

from sqlalchemy import String, Integer, Text, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Reminder(Base):
    __tablename__ = "reminders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    reminder_time: Mapped[str] = mapped_column(String(30), nullable=False)
    reminder_type: Mapped[str] = mapped_column(String(30), nullable=False)
    is_sent: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[str] = mapped_column(String(30), default=lambda: datetime.now().isoformat())

    task: Mapped["Task"] = relationship("Task", back_populates="reminders")

    __table_args__ = (
        CheckConstraint(
            "reminder_type IN ('task_start','deadline_countdown','overdue_alert')",
            name="ck_reminder_type",
        ),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "reminder_time": self.reminder_time,
            "reminder_type": self.reminder_type,
            "is_sent": bool(self.is_sent),
            "created_at": self.created_at,
        }
