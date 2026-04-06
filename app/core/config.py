from __future__ import annotations

from dataclasses import dataclass
import os


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(slots=True)
class Settings:
    app_name: str = "Finance Data Processing Backend"
    app_description: str = (
        "Backend assignment implementation for finance data processing, "
        "role-based access control, and dashboard analytics."
    )
    api_version: str = "1.0.0"
    database_url: str = "sqlite:///./finance_dashboard.db"
    seed_demo_data: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.getenv("APP_DATABASE_URL", "sqlite:///./finance_dashboard.db"),
            seed_demo_data=_as_bool(os.getenv("APP_SEED_DEMO_DATA"), True),
        )

