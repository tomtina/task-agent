from __future__ import annotations
from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.schedule import ScheduleResponse, ScheduleUpdate
from app.services.schedule_service import ScheduleService

router = APIRouter(prefix="/api/schedules", tags=["schedules"])


@router.get("", response_model=list[ScheduleResponse])
async def list_schedules(
    start_date: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    end_date: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    if start_date is None:
        start_date = date.today().isoformat()
    if end_date is None:
        end_date = (date.today() + timedelta(days=7)).isoformat()

    svc = ScheduleService(db)
    schedules = await svc.get_schedules(
        date.fromisoformat(start_date),
        date.fromisoformat(end_date),
    )
    return [ScheduleResponse.model_validate(s.to_dict()) for s in schedules]


@router.get("/today", response_model=list[ScheduleResponse])
async def get_today(db: AsyncSession = Depends(get_db)):
    today = date.today()
    svc = ScheduleService(db)
    schedules = await svc.get_schedules(today, today + timedelta(days=1))
    return [ScheduleResponse.model_validate(s.to_dict()) for s in schedules]


@router.get("/free-time")
async def find_free_time(
    duration_minutes: int = Query(default=60, ge=5),
    target_date: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    d = date.fromisoformat(target_date) if target_date else date.today()
    svc = ScheduleService(db)
    slot = await svc.find_free_time(d, duration_minutes)
    if slot is None:
        return {"available": False, "message": f"No free {duration_minutes}min slot on {d.isoformat()}"}
    return {
        "available": True,
        "start": slot[0].isoformat(),
        "end": slot[1].isoformat(),
    }


@router.post("/reschedule")
async def reschedule(db: AsyncSession = Depends(get_db)):
    svc = ScheduleService(db)
    new_schedules = await svc.reschedule_after_change(0)  # reschedules all pending
    return {"status": "ok", "count": len(new_schedules)}
