from datetime import date
from typing import Optional, Union

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.daily_review import DailyReviewResponse, DailyReviewGenerateRequest
from app.services.review_service import ReviewService

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


@router.get("/daily", response_model=Union[DailyReviewResponse, dict])
async def get_daily_review(
    target_date: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    d = target_date or date.today().isoformat()
    svc = ReviewService(db)
    review = await svc.generate_daily_review(d)
    if not review:
        return {"date": d, "total_tasks": 0, "completed_tasks": 0, "overdue_tasks": 0, "completion_rate": 0.0}
    return DailyReviewResponse.model_validate(review.to_dict())


@router.post("/daily/generate", response_model=DailyReviewResponse)
async def generate_review(request: DailyReviewGenerateRequest, db: AsyncSession = Depends(get_db)):
    svc = ReviewService(db)
    review = await svc.generate_daily_review(request.date)
    return DailyReviewResponse.model_validate(review.to_dict())


@router.get("/weekly")
async def get_weekly_review(
    end_date: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    svc = ReviewService(db)
    stats = await svc.get_weekly_stats(end_date)
    return stats
