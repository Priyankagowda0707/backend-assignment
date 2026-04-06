from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


class FinanceBackendApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = Path(self.temp_dir.name) / "test.db"
        settings = Settings(
            database_url=f"sqlite:///{database_path.as_posix()}",
            seed_demo_data=True,
        )
        self.app = create_app(settings)
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.client.close()
        self.app.state.db_manager.engine.dispose()
        self.temp_dir.cleanup()

    def login(self, email: str, password: str) -> dict[str, str]:
        response = self.client.post(
            "/auth/login",
            json={"email": email, "password": password},
        )
        self.assertEqual(response.status_code, 200, response.text)
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_admin_can_create_user_and_manage_record(self) -> None:
        admin_headers = self.login("admin@finance.local", "Admin1234")

        user_response = self.client.post(
            "/users",
            headers=admin_headers,
            json={
                "name": "Operations Manager",
                "email": "ops@finance.local",
                "password": "OpsPass123",
                "role": "viewer",
                "status": "active",
            },
        )
        self.assertEqual(user_response.status_code, 201, user_response.text)
        self.assertEqual(user_response.json()["email"], "ops@finance.local")

        record_response = self.client.post(
            "/records",
            headers=admin_headers,
            json={
                "amount": 2500.00,
                "type": "income",
                "category": "Consulting",
                "record_date": "2026-04-01",
                "notes": "Quarterly consulting income",
            },
        )
        self.assertEqual(record_response.status_code, 201, record_response.text)
        record_id = record_response.json()["id"]

        summary_response = self.client.get("/dashboard/overview", headers=admin_headers)
        self.assertEqual(summary_response.status_code, 200, summary_response.text)
        summary_payload = summary_response.json()
        self.assertEqual(summary_payload["total_income"], 14300.0)
        self.assertEqual(summary_payload["total_expenses"], 2740.0)
        self.assertEqual(summary_payload["net_balance"], 11560.0)

        update_response = self.client.patch(
            f"/records/{record_id}",
            headers=admin_headers,
            json={"amount": 2750.00, "notes": "Updated consulting invoice"},
        )
        self.assertEqual(update_response.status_code, 200, update_response.text)
        self.assertEqual(update_response.json()["amount"], 2750.0)

        delete_response = self.client.delete(f"/records/{record_id}", headers=admin_headers)
        self.assertEqual(delete_response.status_code, 204, delete_response.text)

        missing_response = self.client.get(f"/records/{record_id}", headers=admin_headers)
        self.assertEqual(missing_response.status_code, 404, missing_response.text)

    def test_viewer_cannot_create_records(self) -> None:
        viewer_headers = self.login("viewer@finance.local", "Viewer1234")
        response = self.client.post(
            "/records",
            headers=viewer_headers,
            json={
                "amount": 500.00,
                "type": "expense",
                "category": "Office",
                "record_date": "2026-04-01",
                "notes": "Office expense",
            },
        )
        self.assertEqual(response.status_code, 403, response.text)

    def test_analyst_can_read_records_and_dashboard(self) -> None:
        analyst_headers = self.login("analyst@finance.local", "Analyst1234")

        records_response = self.client.get(
            "/records",
            headers=analyst_headers,
            params={"type": "income", "page": 1, "page_size": 5},
        )
        self.assertEqual(records_response.status_code, 200, records_response.text)
        self.assertGreaterEqual(records_response.json()["total"], 1)

        trends_response = self.client.get(
            "/dashboard/trends",
            headers=analyst_headers,
            params={"interval": "month"},
        )
        self.assertEqual(trends_response.status_code, 200, trends_response.text)
        self.assertEqual(len(trends_response.json()["items"]), 3)

    def test_inactive_user_cannot_log_in(self) -> None:
        admin_headers = self.login("admin@finance.local", "Admin1234")

        create_response = self.client.post(
            "/users",
            headers=admin_headers,
            json={
                "name": "Disabled User",
                "email": "disabled@finance.local",
                "password": "Disabled123",
                "role": "viewer",
                "status": "inactive",
            },
        )
        self.assertEqual(create_response.status_code, 201, create_response.text)

        login_response = self.client.post(
            "/auth/login",
            json={"email": "disabled@finance.local", "password": "Disabled123"},
        )
        self.assertEqual(login_response.status_code, 403, login_response.text)

    def test_validation_error_structure(self) -> None:
        admin_headers = self.login("admin@finance.local", "Admin1234")
        response = self.client.post(
            "/records",
            headers=admin_headers,
            json={
                "amount": -10,
                "type": "expense",
                "category": "x",
                "record_date": "2026-04-01",
            },
        )
        self.assertEqual(response.status_code, 422, response.text)
        payload = response.json()
        self.assertEqual(payload["error"]["code"], "VALIDATION_ERROR")


if __name__ == "__main__":
    unittest.main()
