from __future__ import annotations
from datetime import date, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.task import Task
from app.models.schedule import Schedule
from app.models.user_config import UserConfig
from app.utils.time_utils import (
    get_working_hours,
    get_break_minutes,
    get_working_days,
    get_free_slots,
    find_first_slot_that_fits,
    iter_working_days,
    apply_elastic_time,
)
from app.utils.defaults import DEFAULT_CONFIG, SCHEDULE_LOOKAHEAD_DAYS


class ScheduleService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_config(self) -> dict[str, str]:
        result = await self.db.execute(select(UserConfig))
        configs = {c.key: c.value for c in result.scalars().all()}
        return configs or DEFAULT_CONFIG

    async def _get_existing_schedules(self, start: date, end: date) -> list[Schedule]:
        query = select(Schedule).where(
            Schedule.scheduled_start >= start.isoformat(),
            Schedule.scheduled_start < end.isoformat(),
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_schedules(self, start_date: date, end_date: date) -> list[Schedule]:
        """Get all schedules in a date range."""
        return await self._get_existing_schedules(start_date, end_date)

    async def find_free_time(
        self,
        target_date: date,
        duration_minutes: int,
    ) -> tuple[datetime, datetime] | None:
        """Find the next available free slot of given duration on a date."""
        config = await self._get_config()
        work_start, work_end = get_working_hours(config)
        break_min = get_break_minutes(config)

        existing = await self._get_existing_schedules(target_date, target_date + timedelta(days=1))
        free_slots = get_free_slots(target_date, work_start, work_end, break_min, existing)
        return find_first_slot_that_fits(free_slots, duration_minutes)

    async def greedy_schedule(
        self,
        tasks: list[Task],
        start_date: date | None = None,
    ) -> list[Schedule]:
        """Greedy scheduling: highest priority task fills the nearest free slot."""
        if start_date is None:
            start_date = date.today()

        config = await self._get_config()
        work_start, work_end = get_working_hours(config)
        break_min = get_break_minutes(config)
        working_days = get_working_days(config)
        elastic_ratio = float(config.get("elastic_time_ratio", "0.15").strip('"'))

        # Sort tasks by priority_score descending
        sorted_tasks = sorted(tasks, key=lambda t: t.priority_score, reverse=True)

        work_dates = iter_working_days(start_date, SCHEDULE_LOOKAHEAD_DAYS, working_days)
        existing = await self._get_existing_schedules(start_date, work_dates[-1] + timedelta(days=1))

        new_schedules: list[Schedule] = []
        scheduled_ids: set[int] = set()

        for work_date in work_dates:
            free_slots = get_free_slots(work_date, work_start, work_end, break_min, existing)
            # Apply elastic time buffer
            free_slots = apply_elastic_time(free_slots, elastic_ratio)

            for task in sorted_tasks:
                if task.id in scheduled_ids:
                    continue

                slot = find_first_slot_that_fits(free_slots, task.estimated_duration)
                if slot is None:
                    continue

                schedule = Schedule(
                    task_id=task.id,
                    scheduled_start=slot[0].isoformat(),
                    scheduled_end=slot[1].isoformat(),
                )
                new_schedules.append(schedule)
                existing.append(schedule)
                scheduled_ids.add(task.id)

                # Recalculate free_slots after occupation
                free_slots = get_free_slots(work_date, work_start, work_end, break_min, existing)
                free_slots = apply_elastic_time(free_slots, elastic_ratio)

        return new_schedules

    async def save_schedules(self, schedules: list[Schedule]) -> None:
        for sched in schedules:
            self.db.add(sched)
        await self.db.commit()

    async def reschedule_after_change(self, task_id: int) -> list[Schedule]:
        """Re-run greedy scheduling for pending tasks after a change."""
        # Delete existing schedules for pending tasks
        pending_query = (
            select(Schedule)
            .join(Task)
            .where(
                Task.status.in_(["pending", "in_progress"]),
                Schedule.is_completed == 0,
            )
        )
        result = await self.db.execute(pending_query)
        old_schedules = result.scalars().all()
        for s in old_schedules:
            await self.db.delete(s)
        await self.db.commit()

        # Re-fetch pending tasks
        task_query = (
            select(Task)
            .where(
                Task.confirmed_at.isnot(None),
                Task.status.in_(["pending", "in_progress"]),
            )
            .order_by(Task.priority_score.desc())
        )
        result = await self.db.execute(task_query)
        tasks = list(result.scalars().all())

        # Re-schedule
        new_schedules = await self.greedy_schedule(tasks)
        await self.save_schedules(new_schedules)
        return new_schedules
