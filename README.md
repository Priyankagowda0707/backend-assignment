# Finance Data Processing and Access Control Backend

This project is a complete backend submission for the assignment. It focuses on clear backend structure, role-based access control, data validation, SQLite persistence, dashboard aggregations, and documentation that makes the system easy to review.

## Stack

- Python 3.12
- FastAPI
- SQLAlchemy 2.0
- SQLite
- Built-in token authentication using bearer tokens
- `unittest` + FastAPI `TestClient` for automated API tests

## What This Covers

The implementation maps directly to the assignment requirements:

- User management with roles and active/inactive status
- Role-based access control enforced at the API layer
- Financial record CRUD operations
- Record filtering by type, category, date, and amount range
- Dashboard summary endpoints for totals, category breakdown, trends, and recent activity
- Input validation and consistent error responses
- Persistent storage using SQLite
- Seeded demo users and records for fast review
- Automated tests

## Roles

- `viewer`: Can view records and dashboard endpoints
- `analyst`: Can view records and dashboard endpoints
- `admin`: Full access to users and records

## Authentication

The project includes a simple but realistic bearer-token flow:

1. `POST /auth/login` with email and password
2. Receive an access token
3. Send `Authorization: Bearer <token>` on protected routes
4. `POST /auth/logout` revokes the token

## Seeded Demo Users

If `APP_SEED_DEMO_DATA=true`, the app creates these users automatically on first run:

- `admin@finance.local` / `Admin1234`
- `analyst@finance.local` / `Analyst1234`
- `viewer@finance.local` / `Viewer1234`

## Main API Surface

### Health

- `GET /health`

### Auth

- `POST /auth/login`
- `POST /auth/logout`
- `GET /auth/me`

### Users

- `POST /users`
- `GET /users`
- `GET /users/{user_id}`
- `PATCH /users/{user_id}`

### Financial Records

- `POST /records`
- `GET /records`
- `GET /records/{record_id}`
- `PATCH /records/{record_id}`
- `DELETE /records/{record_id}`

Supported record filters:

- `type`
- `category`
- `start_date`
- `end_date`
- `min_amount`
- `max_amount`
- `page`
- `page_size`

### Dashboard

- `GET /dashboard/overview`
- `GET /dashboard/category-breakdown`
- `GET /dashboard/trends`
- `GET /dashboard/recent-activity`

## Running Locally

### 1. Create a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
py -m pip install -r requirements.txt
```

### 3. Start the API

```powershell
py -m uvicorn app.main:app --reload
```

### 4. Open docs

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Running Tests

```powershell
py -m unittest discover -s tests -v
```

## Example Login Request

```http
POST /auth/login
Content-Type: application/json

{
  "email": "admin@finance.local",
  "password": "Admin1234"
}
```

## Example Create Record Request

```http
POST /records
Authorization: Bearer <token>
Content-Type: application/json

{
  "amount": 2500.00,
  "type": "income",
  "category": "Consulting",
  "record_date": "2026-04-01",
  "notes": "Quarterly consulting income"
}
```

## Project Structure

```text
app/
  api/
    routes/
  core/
  services/
  database.py
  exceptions.py
  main.py
  models.py
  schemas.py
  seed.py
tests/
  test_api.py
```

## Assumptions and Tradeoffs

- Authentication is intentionally lightweight and uses persisted opaque bearer tokens instead of JWTs.
- A single SQLite database is used to keep setup simple for reviewers.
- RBAC is intentionally strict:
  - viewers and analysts are read-only
  - admins manage users and records
- Database migrations were skipped to keep the submission compact; schema creation is automatic.
- Pagination is implemented for record listing because that is a practical backend concern.

## Notes for Reviewers

- The app is designed to be easy to inspect through Swagger UI.
- Business logic is separated into service modules to keep routes thin.
- Validation errors and domain errors return structured JSON responses.

py -3.12 -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
