from __future__ import annotations
from datetime import date, timedelta, datetime
from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.schedule_service import ScheduleService
from app.services.task_service import TaskService

_db_session: AsyncSession | None = None


def set_db_session(db: AsyncSession):
    global _db_session
    _db_session = db


def _get_schedule_svc() -> ScheduleService:
    if _db_session is None:
        raise RuntimeError("Database session not initialized.")
    return ScheduleService(_db_session)


def _get_task_svc() -> TaskService:
    if _db_session is None:
        raise RuntimeError("Database session not initialized.")
    return TaskService(_db_session)


class FindFreeTimeInput(BaseModel):
    duration_minutes: int = Field(default=60, description="Duration needed in minutes")
    target_date: Optional[str] = Field(default=None, description="Date to search (YYYY-MM-DD), defaults to today")


@tool(args_schema=FindFreeTimeInput)
def find_free_time(duration_minutes: int = 60, target_date: Optional[str] = None) -> str:
    """Find the next available free time slot. Use when the user asks 'when can I schedule X', \
'do I have time for Y', or 'what's my next free slot'."""
    import asyncio
    svc = _get_schedule_svc()

    if target_date:
        d = date.fromisoformat(target_date)
    else:
        d = date.today()

    slot = asyncio.run(svc.find_free_time(d, duration_minutes))
    if slot is None:
        return f"No free slot of {duration_minutes} minutes found on {d.isoformat()}."

    return (
        f"Available slot on {d.isoformat()}: "
        f"{slot[0].strftime('%H:%M')} → {slot[1].strftime('%H:%M')}"
    )


@tool
def get_today_schedule() -> str:
    """Get today's full schedule. Use when the user asks 'what do I have today', \
'what's on my plate today', or 'show me today's plan'."""
    import asyncio
    svc = _get_schedule_svc()
    task_svc = _get_task_svc()

    today = date.today()
    schedules = asyncio.run(svc.get_schedules(today, today + timedelta(days=1)))

    if not schedules:
        return f"No scheduled tasks for today ({today.isoformat()})."

    lines = [f"Schedule for {today.isoformat()}:"]
    for s in sorted(schedules, key=lambda x: x.scheduled_start):
        task = asyncio.run(task_svc.get_task(s.task_id))
        task_name = task.name if task else f"Task #{s.task_id}"
        completed = " ✓" if s.is_completed else ""
        start_ts = s.scheduled_start.split("T")[1][:5] if "T" in s.scheduled_start else s.scheduled_start[11:16]
        end_ts = s.scheduled_end.split("T")[1][:5] if "T" in s.scheduled_end else s.scheduled_end[11:16]
        lines.append(f"  {start_ts}-{end_ts} | {task_name}{completed}")

    return "\n".join(lines)


@tool
def get_week_schedule() -> str:
    """Get the schedule for the next 7 days. Use when the user asks 'what's my week look like', \
'show me this week's plan', or wants a broader schedule view."""
    import asyncio
    svc = _get_schedule_svc()
    task_svc = _get_task_svc()

    today = date.today()
    end = today + timedelta(days=7)
    schedules = asyncio.run(svc.get_schedules(today, end))

    if not schedules:
        return f"No scheduled tasks for the upcoming week."

    by_date: dict[str, list] = {}
    for s in schedules:
        d = s.scheduled_start[:10]
        by_date.setdefault(d, []).append(s)

    lines = ["Upcoming week schedule:"]
    for d_str in sorted(by_date.keys()):
        lines.append(f"\n{d_str}:")
        for s in sorted(by_date[d_str], key=lambda x: x.scheduled_start):
            task = asyncio.run(task_svc.get_task(s.task_id))
            task_name = task.name if task else f"Task #{s.task_id}"
            start_ts = s.scheduled_start[11:16]
            end_ts = s.scheduled_end[11:16]
            completed_mark = " ✓" if s.is_completed else ""
            lines.append(f"  {start_ts}-{end_ts} | {task_name}{completed_mark}")

    return "\n".join(lines)
