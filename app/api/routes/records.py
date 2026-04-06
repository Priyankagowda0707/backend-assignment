from __future__ import annotations

from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models import RecordType, RoleEnum, User
from app.schemas import RecordCreate, RecordListResponse, RecordResponse, RecordUpdate
from app.services.records import (
    RecordFilters,
    create_record,
    delete_record,
    get_record_or_404,
    list_records,
    update_record,
)


router = APIRouter(prefix="/records", tags=["Financial Records"])

READ_ROLES = (RoleEnum.viewer, RoleEnum.analyst, RoleEnum.admin)


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
def create_record_endpoint(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(RoleEnum.admin)),
) -> RecordResponse:
    record = create_record(db, payload=payload, actor=current_admin)
    return RecordResponse.model_validate(record)


@router.get("", response_model=RecordListResponse, status_code=status.HTTP_200_OK)
def list_records_endpoint(
    record_type: RecordType | None = Query(default=None, alias="type"),
    category: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    min_amount: Decimal | None = Query(default=None, gt=0),
    max_amount: Decimal | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(*READ_ROLES)),
) -> RecordListResponse:
    filters = RecordFilters(
        record_type=record_type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
        page=page,
        page_size=page_size,
    )
    records, total = list_records(db, filters=filters)
    return RecordListResponse(
        items=[RecordResponse.model_validate(record) for record in records],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{record_id}", response_model=RecordResponse, status_code=status.HTTP_200_OK)
def get_record_endpoint(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(*READ_ROLES)),
) -> RecordResponse:
    record = get_record_or_404(db, record_id)
    return RecordResponse.model_validate(record)


@router.patch("/{record_id}", response_model=RecordResponse, status_code=status.HTTP_200_OK)
def update_record_endpoint(
    record_id: int,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(RoleEnum.admin)),
) -> RecordResponse:
    record = get_record_or_404(db, record_id)
    updated_record = update_record(db, record=record, payload=payload, actor=current_admin)
    return RecordResponse.model_validate(updated_record)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record_endpoint(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.admin)),
) -> Response:
    record = get_record_or_404(db, record_id)
    delete_record(db, record=record)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
