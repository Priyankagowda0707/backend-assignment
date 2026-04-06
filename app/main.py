from __future__ import annotations

from fastapi import FastAPI, status

from app.api.routes import auth, dashboard, records, users
from app.core.config import Settings
from app.database import DatabaseManager
from app.exceptions import register_exception_handlers
from app.seed import seed_demo_data


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved_settings = settings or Settings.from_env()
    database_manager = DatabaseManager(resolved_settings.database_url)
    database_manager.create_schema()

    if resolved_settings.seed_demo_data:
        with database_manager.session_scope() as session:
            seed_demo_data(session)

    app = FastAPI(
        title=resolved_settings.app_name,
        description=resolved_settings.app_description,
        version=resolved_settings.api_version,
        openapi_tags=[
            {"name": "Authentication", "description": "Login, logout, and current-user endpoints."},
            {"name": "Users", "description": "Admin-only user management APIs."},
            {"name": "Financial Records", "description": "Finance entry CRUD and filtering APIs."},
            {"name": "Dashboard", "description": "Aggregated analytics for finance dashboards."},
        ],
    )

    app.state.settings = resolved_settings
    app.state.db_manager = database_manager

    register_exception_handlers(app)
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(records.router)
    app.include_router(dashboard.router)

    @app.get("/health", tags=["Health"], status_code=status.HTTP_200_OK)
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "service": "finance-backend",
            "version": resolved_settings.api_version,
        }

    return app


app = create_app()
