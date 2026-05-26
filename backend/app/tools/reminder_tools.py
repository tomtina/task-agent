from __future__ import annotations
from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.reminder_service import ReminderService

_db_session: AsyncSession | None = None


def set_db_session(db: AsyncSession):
    global _db_session
    _db_session = db


def _get_service() -> ReminderService:
    if _db_session is None:
        raise RuntimeError("Database session not initialized.")
    return ReminderService(_db_session)


@tool
def list_upcoming_reminders() -> str:
    """List all pending (unsent) reminders. Use when the user asks 'what reminders do I have', \
'show me upcoming reminders', or 'what's coming up'."""
    import asyncio
    svc = _get_service()
    reminders = asyncio.run(svc.list_upcoming_reminders())

    if not reminders:
        return "No upcoming reminders."

    type_labels = {
        "task_start": "Task starting soon",
        "deadline_countdown": "Deadline approaching",
        "overdue_alert": "Overdue",
    }

    lines = ["Upcoming reminders:"]
    for r in sorted(reminders, key=lambda x: x.reminder_time):
        label = type_labels.get(r.reminder_type, r.reminder_type)
        time_str = r.reminder_time
        if "T" in time_str:
            time_str = time_str.replace("T", " ")
            if len(time_str) > 16:
                time_str = time_str[:16]
        lines.append(f"  {time_str} | [{label}] Task #{r.task_id}")

    return "\n".join(lines)
