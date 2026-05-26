from __future__ import annotations
from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.task_service import TaskService


# Module-level registry for service injection
_db_session: AsyncSession | None = None


def set_db_session(db: AsyncSession):
    global _db_session
    _db_session = db


def _get_service() -> TaskService:
    if _db_session is None:
        raise RuntimeError("Database session not initialized. Call set_db_session() first.")
    return TaskService(_db_session)


class QueryTasksInput(BaseModel):
    status: str = Field(default="all", description="Filter: pending, in_progress, completed, cancelled, or all")
    priority_min: int = Field(default=0, ge=0, le=5, description="Minimum priority level (0-5, 0 means no filter)")
    search: Optional[str] = Field(default=None, description="Search keyword in task name")


@tool(args_schema=QueryTasksInput)
def query_tasks(status: str = "all", priority_min: int = 0, search: Optional[str] = None) -> str:
    """Query the user's tasks. Returns a filtered, sorted list. Use this when the user asks \
'what are my tasks', 'show me pending items', 'what's due this week', etc."""
    import asyncio
    svc = _get_service()
    tasks = asyncio.run(svc.get_tasks(
        status=None if status == "all" else status,
        priority_min=priority_min if priority_min > 0 else None,
        search=search,
    ))
    if not tasks:
        return "No tasks found matching your criteria."

    lines = []
    for t in tasks:
        deadline_str = f", deadline: {t.deadline}" if t.deadline else ""
        lines.append(
            f"#{t.id} [{t.status}] P{t.priority} | {t.name} "
            f"({t.estimated_duration}min{deadline_str})"
        )
    return "\n".join(lines)


class GetTaskInput(BaseModel):
    task_id: int = Field(description="The task ID")


@tool(args_schema=GetTaskInput)
def get_task(task_id: int) -> str:
    """Get full details of a specific task by its ID. Use when the user asks about a specific \
task or mentions a task number."""
    import asyncio
    svc = _get_service()
    task = asyncio.run(svc.get_task_with_relations(task_id))
    if not task:
        return f"Task #{task_id} not found."

    subtask_lines = ""
    if task.subtasks:
        subtask_lines = "\nSubtasks:\n" + "\n".join(
            f"  - [#{s.id}] {s.name} ({s.estimated_duration}min) [{s.status}]"
            for s in sorted(task.subtasks, key=lambda s: s.sort_order)
        )

    schedule_lines = ""
    if task.schedules:
        schedule_lines = "\nSchedule:\n" + "\n".join(
            f"  - {s.scheduled_start} → {s.scheduled_end}"
            + (" (completed)" if s.is_completed else "")
            for s in task.schedules
        )

    return (
        f"Task #{task.id}: {task.name}\n"
        f"Status: {task.status} | Priority: {task.priority}/5 | "
        f"Est. duration: {task.estimated_duration}min\n"
        f"Deadline: {task.deadline or 'Not set'}\n"
        f"Labels: {', '.join(task.get_labels()) or 'None'}\n"
        f"Progress: {task.progress_note or 'No updates yet'}"
        + subtask_lines
        + schedule_lines
    )


class UpdateProgressInput(BaseModel):
    task_id: int = Field(description="The task ID to update")
    progress_note: str = Field(description="Progress description, e.g. 'Finished first draft', '50% done'")


@tool(args_schema=UpdateProgressInput)
def update_task_progress(task_id: int, progress_note: str) -> str:
    """Update the progress note of a task. Use when the user reports progress like 'I finished \
part of X' or 'I'm halfway through Y'."""
    import asyncio
    svc = _get_service()
    task = asyncio.run(svc.update_progress(task_id, progress_note))
    if not task:
        return f"Task #{task_id} not found."
    return f"Updated progress for task #{task_id}「{task.name}」: {progress_note}"


class CompleteTaskInput(BaseModel):
    task_id: int = Field(description="The task ID to mark as completed")


@tool(args_schema=CompleteTaskInput)
def complete_task(task_id: int) -> str:
    """Mark a task as completed. Use when the user says they've finished something, \
'done with X', 'completed Y', etc."""
    import asyncio
    svc = _get_service()
    task = asyncio.run(svc.complete_task(task_id))
    if not task:
        return f"Task #{task_id} not found."
    return f"Marked task #{task_id}「{task.name}」as completed."


class DeleteTaskInput(BaseModel):
    task_id: int = Field(description="The task ID to delete")


@tool(args_schema=DeleteTaskInput)
def delete_task(task_id: int) -> str:
    """Delete a task permanently. Use when the user explicitly asks to delete or remove a task."""
    import asyncio
    svc = _get_service()
    success = asyncio.run(svc.delete_task(task_id))
    if not success:
        return f"Task #{task_id} not found."
    return f"Deleted task #{task_id}."
