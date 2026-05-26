from __future__ import annotations
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.task import Task
from app.models.subtask import Subtask
from app.schemas.task import TaskCreate, TaskUpdate
from app.utils.defaults import DECOMPOSITION_THRESHOLD_MINUTES


class TaskService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_tasks(
        self,
        status: str | None = None,
        priority_min: int | None = None,
        label: str | None = None,
        search: str | None = None,
        sort_by: str = "priority_score",
        order: str = "desc",
    ) -> list[Task]:
        query = select(Task).where(Task.confirmed_at.isnot(None))

        if status and status != "all":
            query = query.where(Task.status == status)
        if priority_min:
            query = query.where(Task.priority >= priority_min)
        if search:
            query = query.where(Task.name.ilike(f"%{search}%"))

        sort_col = getattr(Task, sort_by, Task.priority_score)
        if order == "asc":
            query = query.order_by(sort_col.asc())
        else:
            query = query.order_by(sort_col.desc())

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_task(self, task_id: int) -> Task | None:
        query = select(Task).where(Task.id == task_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_task_with_relations(self, task_id: int) -> Task | None:
        """Get task with subtasks and schedules eager-loaded."""
        from sqlalchemy.orm import selectinload

        query = (
            select(Task)
            .where(Task.id == task_id)
            .options(
                selectinload(Task.subtasks),
                selectinload(Task.schedules),
                selectinload(Task.reminders),
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create_task(self, data: TaskCreate) -> Task:
        task = Task(
            name=data.name,
            description=data.description,
            priority=data.priority,
            estimated_duration=data.estimated_duration,
            deadline=data.deadline,
        )
        task.set_labels(data.labels)
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def update_task(self, task_id: int, data: TaskUpdate) -> Task | None:
        task = await self.get_task(task_id)
        if not task:
            return None

        update_data = data.model_dump(exclude_unset=True)
        if "labels" in update_data:
            labels = update_data.pop("labels")
            task.set_labels(labels)

        for field, value in update_data.items():
            setattr(task, field, value)

        task.updated_at = datetime.now().isoformat()
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete_task(self, task_id: int) -> bool:
        task = await self.get_task(task_id)
        if not task:
            return False
        await self.db.delete(task)
        await self.db.commit()
        return True

    async def confirm_task(self, data: dict) -> Task:
        """Confirm an AI-parsed task and write to DB."""
        task = Task(
            name=data["name"],
            description=data.get("description", ""),
            priority=data.get("priority", 3),
            estimated_duration=data.get("estimated_duration", 60),
            deadline=data.get("deadline"),
            confirmed_at=datetime.now().isoformat(),
        )
        task.set_labels(data.get("labels", []))
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def needs_decomposition(self, task: Task) -> bool:
        return task.estimated_duration > DECOMPOSITION_THRESHOLD_MINUTES

    async def update_progress(self, task_id: int, progress_note: str) -> Task | None:
        task = await self.get_task(task_id)
        if not task:
            return None
        task.progress_note = progress_note
        task.updated_at = datetime.now().isoformat()
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def complete_task(self, task_id: int) -> Task | None:
        task = await self.get_task(task_id)
        if not task:
            return None
        task.status = "completed"
        task.updated_at = datetime.now().isoformat()
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def get_pending_tasks_ordered(self) -> list[Task]:
        query = (
            select(Task)
            .where(
                Task.confirmed_at.isnot(None),
                Task.status.in_(["pending", "in_progress"]),
            )
            .order_by(Task.priority_score.desc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_tasks_due_on(self, target_date: str) -> list[Task]:
        query = (
            select(Task)
            .where(
                Task.confirmed_at.isnot(None),
                Task.deadline.like(f"{target_date}%"),
            )
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def count_by_status(self, date_str: str | None = None) -> dict[str, int]:
        query = select(Task.status, func.count(Task.id)).where(Task.confirmed_at.isnot(None))
        if date_str:
            query = query.where(Task.deadline.like(f"{date_str}%"))
        query = query.group_by(Task.status)
        result = await self.db.execute(query)
        rows = result.all()
        counts = {"pending": 0, "in_progress": 0, "completed": 0, "cancelled": 0}
        for status, cnt in rows:
            counts[status] = cnt
        return counts

    async def add_subtasks(self, task_id: int, subtasks: list[dict]) -> list[Subtask]:
        created = []
        for i, sub_data in enumerate(subtasks):
            sub = Subtask(
                task_id=task_id,
                name=sub_data["name"],
                description=sub_data.get("description", ""),
                estimated_duration=sub_data.get("estimated_duration", 60),
                dependency_id=sub_data.get("dependency_id"),
                sort_order=i,
            )
            self.db.add(sub)
            created.append(sub)
        await self.db.commit()
        for s in created:
            await self.db.refresh(s)
        return created
