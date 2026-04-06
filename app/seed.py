from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import FinancialRecord, RecordType, RoleEnum, User, UserStatusEnum


def seed_demo_data(session: Session) -> None:
    existing_user = session.scalar(select(User.id).limit(1))
    if existing_user is not None:
        return

    admin_user = User(
        name="Admin User",
        email="admin@finance.local",
        password_hash=hash_password("Admin1234"),
        role=RoleEnum.admin,
        status=UserStatusEnum.active,
    )
    analyst_user = User(
        name="Analyst User",
        email="analyst@finance.local",
        password_hash=hash_password("Analyst1234"),
        role=RoleEnum.analyst,
        status=UserStatusEnum.active,
    )
    viewer_user = User(
        name="Viewer User",
        email="viewer@finance.local",
        password_hash=hash_password("Viewer1234"),
        role=RoleEnum.viewer,
        status=UserStatusEnum.active,
    )
    session.add_all([admin_user, analyst_user, viewer_user])
    session.flush()

    seeded_records = [
        FinancialRecord(
            amount=Decimal("5000.00"),
            type=RecordType.income,
            category="Salary",
            record_date=date(2026, 1, 1),
            notes="January salary",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("1500.00"),
            type=RecordType.expense,
            category="Rent",
            record_date=date(2026, 1, 3),
            notes="Office rent",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("250.00"),
            type=RecordType.expense,
            category="Groceries",
            record_date=date(2026, 1, 5),
            notes="Pantry supplies",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("5000.00"),
            type=RecordType.income,
            category="Salary",
            record_date=date(2026, 2, 1),
            notes="February salary",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("220.00"),
            type=RecordType.expense,
            category="Utilities",
            record_date=date(2026, 2, 4),
            notes="Electricity and internet",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("450.00"),
            type=RecordType.expense,
            category="Travel",
            record_date=date(2026, 2, 10),
            notes="Client meeting travel",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("1800.00"),
            type=RecordType.income,
            category="Freelance",
            record_date=date(2026, 3, 1),
            notes="Consulting revenue",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
        FinancialRecord(
            amount=Decimal("320.00"),
            type=RecordType.expense,
            category="Software",
            record_date=date(2026, 3, 6),
            notes="Tool subscriptions",
            created_by_id=admin_user.id,
            updated_by_id=admin_user.id,
        ),
    ]

    session.add_all(seeded_records)
    session.commit()
