from __future__ import annotations
from datetime import date, datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.task import Task
from app.models.daily_review import DailyReview


class ReviewService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_daily_review(self, target_date: str) -> DailyReview:
        """Aggregate task stats for a given date."""
        # Count tasks due on this date
        query = select(Task).where(
            Task.confirmed_at.isnot(None),
            Task.deadline.like(f"{target_date}%"),
        )
        result = await self.db.execute(query)
        tasks = list(result.scalars().all())

        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == "completed")
        overdue = sum(
            1 for t in tasks
            if t.status in ("pending", "in_progress")
            and t.deadline
            and t.deadline < f"{target_date}T23:59:59"
        )

        completion_rate = (completed / total) if total > 0 else 0.0

        # Check if review already exists
        existing = await self.db.execute(
            select(DailyReview).where(DailyReview.date == target_date)
        )
        review = existing.scalar_one_or_none()

        if review:
            review.total_tasks = total
            review.completed_tasks = completed
            review.overdue_tasks = overdue
            review.completion_rate = round(completion_rate, 2)
        else:
            review = DailyReview(
                date=target_date,
                total_tasks=total,
                completed_tasks=completed,
                overdue_tasks=overdue,
                completion_rate=round(completion_rate, 2),
            )
            self.db.add(review)

        await self.db.commit()
        await self.db.refresh(review)
        return review

    async def get_daily_review(self, target_date: str) -> DailyReview | None:
        query = select(DailyReview).where(DailyReview.date == target_date)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_daily_reviews(self, start_date: str, end_date: str) -> list[DailyReview]:
        query = (
            select(DailyReview)
            .where(DailyReview.date >= start_date, DailyReview.date <= end_date)
            .order_by(DailyReview.date.asc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def set_summary(self, review_id: int, summary: str) -> DailyReview | None:
        review = await self.db.get(DailyReview, review_id)
        if review:
            review.summary = summary
            await self.db.commit()
            await self.db.refresh(review)
        return review

    async def get_weekly_stats(self, end_date: str | None = None) -> dict:
        """Get aggregated stats for the past 7 days."""
        if end_date is None:
            end_date = date.today().isoformat()

        start_date = (date.fromisoformat(end_date) - __import__("datetime").timedelta(days=6)).isoformat()

        query = (
            select(DailyReview)
            .where(DailyReview.date >= start_date, DailyReview.date <= end_date)
        )
        result = await self.db.execute(query)
        reviews = list(result.scalars().all())

        return {
            "total_tasks": sum(r.total_tasks for r in reviews),
            "completed_tasks": sum(r.completed_tasks for r in reviews),
            "overdue_tasks": sum(r.overdue_tasks for r in reviews),
            "avg_completion_rate": (
                sum(r.completion_rate for r in reviews) / len(reviews)
                if reviews else 0.0
            ),
            "start_date": start_date,
            "end_date": end_date,
        }
