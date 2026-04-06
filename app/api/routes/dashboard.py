from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models import RoleEnum, User
from app.schemas import (
    CategoryBreakdownResponse,
    DashboardOverviewResponse,
    RecentActivityResponse,
    RecordResponse,
    TrendInterval,
    TrendResponse,
)
from app.services.dashboard import (
    get_category_breakdown,
    get_overview,
    get_recent_activity,
    get_trends,
)


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

READ_ROLES = (RoleEnum.viewer, RoleEnum.analyst, RoleEnum.admin)


@router.get("/overview", response_model=DashboardOverviewResponse, status_code=status.HTTP_200_OK)
def overview_endpoint(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(*READ_ROLES)),
) -> DashboardOverviewResponse:
    return DashboardOverviewResponse(**get_overview(db, start_date=start_date, end_date=end_date))


@router.get(
    "/category-breakdown",
    response_model=CategoryBreakdownResponse,
    status_code=status.HTTP_200_OK,
)
def category_breakdown_endpoint(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(*READ_ROLES)),
) -> CategoryBreakdownResponse:
    return CategoryBreakdownResponse(**get_category_breakdown(db, start_date=start_date, end_date=end_date))


@router.get("/trends", response_model=TrendResponse, status_code=status.HTTP_200_OK)
def trends_endpoint(
    interval: TrendInterval = Query(default=TrendInterval.month),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(*READ_ROLES)),
) -> TrendResponse:
    return TrendResponse(**get_trends(db, interval=interval, start_date=start_date, end_date=end_date))


@router.get(
    "/recent-activity",
    response_model=RecentActivityResponse,
    status_code=status.HTTP_200_OK,
)
def recent_activity_endpoint(
    limit: int = Query(default=5, ge=1, le=50),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(*READ_ROLES)),
) -> RecentActivityResponse:
    records = get_recent_activity(db, limit=limit)
    return RecentActivityResponse(
        limit=limit,
        items=[RecordResponse.model_validate(record) for record in records],
    )
