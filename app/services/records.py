from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models import FinancialRecord, RecordType, User
from app.schemas import RecordCreate, RecordUpdate


@dataclass(slots=True)
class RecordFilters:
    record_type: RecordType | None = None
    category: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    min_amount: Decimal | None = None
    max_amount: Decimal | None = None
    page: int = 1
    page_size: int = 20


def _validate_filters(filters: RecordFilters) -> None:
    if filters.start_date and filters.end_date and filters.start_date > filters.end_date:
        raise AppError(400, "INVALID_DATE_RANGE", "start_date cannot be after end_date.")
    if filters.min_amount and filters.max_amount and filters.min_amount > filters.max_amount:
        raise AppError(400, "INVALID_AMOUNT_RANGE", "min_amount cannot be greater than max_amount.")


def _apply_filters(statement, filters: RecordFilters):
    if filters.record_type is not None:
        statement = statement.where(FinancialRecord.type == filters.record_type)
    if filters.category:
        statement = statement.where(FinancialRecord.category.ilike(f"%{filters.category.strip()}%"))
    if filters.start_date is not None:
        statement = statement.where(FinancialRecord.record_date >= filters.start_date)
    if filters.end_date is not None:
        statement = statement.where(FinancialRecord.record_date <= filters.end_date)
    if filters.min_amount is not None:
        statement = statement.where(FinancialRecord.amount >= filters.min_amount)
    if filters.max_amount is not None:
        statement = statement.where(FinancialRecord.amount <= filters.max_amount)
    return statement


def create_record(session: Session, *, payload: RecordCreate, actor: User) -> FinancialRecord:
    record = FinancialRecord(
        amount=payload.amount,
        type=payload.type,
        category=payload.category,
        record_date=payload.record_date,
        notes=payload.notes,
        created_by_id=actor.id,
        updated_by_id=actor.id,
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def list_records(session: Session, *, filters: RecordFilters) -> tuple[list[FinancialRecord], int]:
    _validate_filters(filters)

    records_statement = _apply_filters(
        select(FinancialRecord).order_by(
            desc(FinancialRecord.record_date),
            desc(FinancialRecord.id),
        ),
        filters,
    )
    count_statement = _apply_filters(
        select(func.count()).select_from(FinancialRecord),
        filters,
    )

    offset = (filters.page - 1) * filters.page_size
    records = list(session.scalars(records_statement.offset(offset).limit(filters.page_size)).all())
    total = int(session.scalar(count_statement) or 0)
    return records, total


def get_record_or_404(session: Session, record_id: int) -> FinancialRecord:
    record = session.get(FinancialRecord, record_id)
    if record is None:
        raise AppError(404, "RECORD_NOT_FOUND", "Financial record was not found.")
    return record


def update_record(
    session: Session,
    *,
    record: FinancialRecord,
    payload: RecordUpdate,
    actor: User,
) -> FinancialRecord:
    updates = payload.model_dump(exclude_unset=True)
    if "amount" in updates:
        record.amount = updates["amount"]
    if "type" in updates:
        record.type = updates["type"]
    if "category" in updates:
        record.category = updates["category"]
    if "record_date" in updates:
        record.record_date = updates["record_date"]
    if "notes" in updates:
        record.notes = updates["notes"]

    record.updated_by_id = actor.id
    session.commit()
    session.refresh(record)
    return record


def delete_record(session: Session, *, record: FinancialRecord) -> None:
    session.delete(record)
    session.commit()
