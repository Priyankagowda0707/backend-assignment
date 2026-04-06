from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import case, desc, func, select
from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models import FinancialRecord, RecordType
from app.schemas import TrendInterval


ZERO = Decimal("0.00")


def _money(value: Decimal | float | int | None) -> float:
    numeric_value = value if value is not None else ZERO
    return round(float(numeric_value), 2)


def _validate_date_range(start_date: date | None, end_date: date | None) -> None:
    if start_date and end_date and start_date > end_date:
        raise AppError(400, "INVALID_DATE_RANGE", "start_date cannot be after end_date.")


def _apply_date_filters(statement, start_date: date | None, end_date: date | None):
    if start_date is not None:
        statement = statement.where(FinancialRecord.record_date >= start_date)
    if end_date is not None:
        statement = statement.where(FinancialRecord.record_date <= end_date)
    return statement


def get_overview(session: Session, *, start_date: date | None, end_date: date | None) -> dict:
    _validate_date_range(start_date, end_date)

    income_case = case((FinancialRecord.type == RecordType.income, FinancialRecord.amount), else_=0)
    expense_case = case((FinancialRecord.type == RecordType.expense, FinancialRecord.amount), else_=0)

    statement = _apply_date_filters(
        select(
            func.coalesce(func.sum(income_case), 0),
            func.coalesce(func.sum(expense_case), 0),
            func.count(FinancialRecord.id),
        ),
        start_date,
        end_date,
    )

    total_income, total_expenses, record_count = session.execute(statement).one()
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_income": _money(total_income),
        "total_expenses": _money(total_expenses),
        "net_balance": _money((total_income or ZERO) - (total_expenses or ZERO)),
        "record_count": int(record_count or 0),
    }


def get_category_breakdown(session: Session, *, start_date: date | None, end_date: date | None) -> dict:
    _validate_date_range(start_date, end_date)

    statement = _apply_date_filters(
        select(
            FinancialRecord.category,
            FinancialRecord.type,
            func.coalesce(func.sum(FinancialRecord.amount), 0),
        ).group_by(FinancialRecord.category, FinancialRecord.type),
        start_date,
        end_date,
    )

    grouped: dict[str, dict[str, float]] = {}
    for category, record_type, total in session.execute(statement).all():
        if category not in grouped:
            grouped[category] = {
                "category": category,
                "income_total": 0.0,
                "expense_total": 0.0,
            }
        key = "income_total" if record_type == RecordType.income else "expense_total"
        grouped[category][key] = _money(total)

    items = []
    for category in sorted(grouped):
        entry = grouped[category]
        entry["net_total"] = round(entry["income_total"] - entry["expense_total"], 2)
        items.append(entry)

    return {
        "start_date": start_date,
        "end_date": end_date,
        "items": items,
    }


def get_trends(
    session: Session,
    *,
    interval: TrendInterval,
    start_date: date | None,
    end_date: date | None,
) -> dict:
    _validate_date_range(start_date, end_date)

    statement = _apply_date_filters(
        select(FinancialRecord).order_by(FinancialRecord.record_date.asc(), FinancialRecord.id.asc()),
        start_date,
        end_date,
    )
    records = list(session.scalars(statement).all())

    buckets: dict[str, dict[str, Decimal]] = defaultdict(
        lambda: {
            "income": ZERO,
            "expense": ZERO,
        }
    )

    for record in records:
        if interval == TrendInterval.month:
            label = record.record_date.strftime("%Y-%m")
        else:
            start_of_week = record.record_date - timedelta(days=record.record_date.weekday())
            label = start_of_week.isoformat()

        if record.type == RecordType.income:
            buckets[label]["income"] += record.amount
        else:
            buckets[label]["expense"] += record.amount

    items = []
    for label in sorted(buckets):
        income_total = buckets[label]["income"]
        expense_total = buckets[label]["expense"]
        items.append(
            {
                "period": label,
                "total_income": _money(income_total),
                "total_expenses": _money(expense_total),
                "net_balance": _money(income_total - expense_total),
            }
        )

    return {
        "interval": interval,
        "start_date": start_date,
        "end_date": end_date,
        "items": items,
    }


def get_recent_activity(session: Session, *, limit: int) -> list[FinancialRecord]:
    statement = select(FinancialRecord).order_by(
        desc(FinancialRecord.record_date),
        desc(FinancialRecord.updated_at),
        desc(FinancialRecord.id),
    )
    return list(session.scalars(statement.limit(limit)).all())
