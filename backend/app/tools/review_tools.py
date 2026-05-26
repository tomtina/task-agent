from __future__ import annotations
from datetime import date
from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.review_service import ReviewService

_db_session: AsyncSession | None = None


def set_db_session(db: AsyncSession):
    global _db_session
    _db_session = db


def _get_service() -> ReviewService:
    if _db_session is None:
        raise RuntimeError("Database session not initialized.")
    return ReviewService(_db_session)


class GetTodayStatsInput(BaseModel):
    target_date: Optional[str] = Field(default=None, description="Date to get stats for (YYYY-MM-DD), defaults to today")


@tool(args_schema=GetTodayStatsInput)
def get_daily_stats(target_date: Optional[str] = None) -> str:
    """Get task completion statistics for a day. Use when the user asks 'how did I do today', \
'how many tasks did I finish', or 'what's my completion rate'."""
    import asyncio
    svc = _get_service()

    d = target_date or date.today().isoformat()

    # Generate review first to get fresh stats
    review = asyncio.run(svc.generate_daily_review(d))
    if not review:
        return f"No task data for {d}."

    return (
        f"Stats for {d}:\n"
        f"  Total tasks: {review.total_tasks}\n"
        f"  Completed: {review.completed_tasks}\n"
        f"  Overdue: {review.overdue_tasks}\n"
        f"  Completion rate: {review.completion_rate:.0%}"
    )


@tool
def get_weekly_stats() -> str:
    """Get aggregated task statistics for the past 7 days. Use when the user asks \
'how was my week', 'weekly summary', or 'how productive was I this week'."""
    import asyncio
    svc = _get_service()
    stats = asyncio.run(svc.get_weekly_stats())

    return (
        f"Weekly stats ({stats['start_date']} to {stats['end_date']}):\n"
        f"  Total tasks: {stats['total_tasks']}\n"
        f"  Completed: {stats['completed_tasks']}\n"
        f"  Overdue: {stats['overdue_tasks']}\n"
        f"  Avg completion rate: {stats['avg_completion_rate']:.0%}"
    )
