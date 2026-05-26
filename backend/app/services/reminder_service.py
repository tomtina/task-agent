from __future__ import annotations
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.task import Task
from app.models.schedule import Schedule
from app.models.reminder import Reminder


class ReminderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_reminders_for_task(self, task: Task, schedules: list[Schedule]) -> list[Reminder]:
        """Create reminder entries for a task based on its schedule and deadline."""
        reminders: list[Reminder] = []

        # 1. Task start reminder (15 min before scheduled start)
        for sched in schedules:
            if sched.task_id == task.id:
                try:
                    start_dt = datetime.fromisoformat(sched.scheduled_start)
                    reminder_time = start_dt - timedelta(minutes=15)
                    reminders.append(
                        Reminder(
                            task_id=task.id,
                            reminder_time=reminder_time.isoformat(),
                            reminder_type="task_start",
                        )
                    )
                except (ValueError, TypeError):
                    continue

        # 2. Deadline countdown (1 hour before deadline)
        if task.deadline:
            try:
                deadline_dt = datetime.fromisoformat(task.deadline)
                if deadline_dt.tzinfo is None:
                    deadline_dt = deadline_dt.replace()
                reminder_time = deadline_dt - timedelta(hours=1)
                if reminder_time > datetime.now():
                    reminders.append(
                        Reminder(
                            task_id=task.id,
                            reminder_time=reminder_time.isoformat(),
                            reminder_type="deadline_countdown",
                        )
                    )

                # 3. Overdue alert (at deadline + 1 min)
                overdue_time = deadline_dt + timedelta(minutes=1)
                reminders.append(
                    Reminder(
                        task_id=task.id,
                        reminder_time=overdue_time.isoformat(),
                        reminder_type="overdue_alert",
                    )
                )
            except (ValueError, TypeError):
                pass

        for rem in reminders:
            self.db.add(rem)
        await self.db.commit()

        for r in reminders:
            await self.db.refresh(r)
        return reminders

    async def get_pending_reminders(self) -> list[Reminder]:
        """Get unsent reminders whose time has arrived."""
        now = datetime.now().isoformat()
        query = select(Reminder).where(
            Reminder.is_sent == 0,
            Reminder.reminder_time <= now,
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def mark_sent(self, reminder_id: int) -> None:
        reminder = await self.db.get(Reminder, reminder_id)
        if reminder:
            reminder.is_sent = 1
            await self.db.commit()

    async def list_upcoming_reminders(self) -> list[Reminder]:
        """List all unsent reminders."""
        query = (
            select(Reminder)
            .where(Reminder.is_sent == 0)
            .order_by(Reminder.reminder_time.asc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_reminders_for_task(self, task_id: int) -> list[Reminder]:
        query = select(Reminder).where(Reminder.task_id == task_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())
