from __future__ import annotations
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskProgressUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    status: Optional[str] = Query(default=None, description="Filter by status"),
    priority_min: Optional[int] = Query(default=None, ge=1, le=5),
    label: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    sort_by: str = Query(default="priority_score"),
    order: str = Query(default="desc"),
    db: AsyncSession = Depends(get_db),
):
    svc = TaskService(db)
    tasks = await svc.get_tasks(
        status=status,
        priority_min=priority_min,
        label=label,
        search=search,
        sort_by=sort_by,
        order=order,
    )
    return [TaskResponse.model_validate(t.to_dict()) for t in tasks]


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    svc = TaskService(db)
    task = await svc.get_task_with_relations(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.model_validate(task.to_dict())


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(data: TaskCreate, db: AsyncSession = Depends(get_db)):
    svc = TaskService(db)
    task = await svc.create_task(data)
    return TaskResponse.model_validate(task.to_dict())


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, data: TaskUpdate, db: AsyncSession = Depends(get_db)):
    svc = TaskService(db)
    task = await svc.update_task(task_id, data)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.model_validate(task.to_dict())


@router.delete("/{task_id}")
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    svc = TaskService(db)
    success = await svc.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": "ok", "message": f"Task #{task_id} deleted"}


@router.post("/{task_id}/progress", response_model=TaskResponse)
async def update_progress(task_id: int, data: TaskProgressUpdate, db: AsyncSession = Depends(get_db)):
    svc = TaskService(db)
    task = await svc.update_progress(task_id, data.progress_note)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.model_validate(task.to_dict())


@router.post("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    svc = TaskService(db)
    task = await svc.complete_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse.model_validate(task.to_dict())
