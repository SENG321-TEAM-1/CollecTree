# CollecTree backend

The REST API of CollecTree: a FastAPI modular monolith ([ADR-001](../docs/adr/ADR-001-architecture-style-and-technology-stack.md)).
The endpoints are defined in [`api/openapi.yaml`](../api/openapi.yaml) and the modules in the
[C4 model](../docs/architecture/c4-model.md), section 3.

## Run it locally

You need Python 3.12. The whole system (with PostgreSQL) starts with Docker Compose from the
repository root; see [`docs/architecture/deployment.md`](../docs/architecture/deployment.md).
To run only the backend:

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

- Health check: <http://localhost:8000/api/v1/health> (returns `503` until a database is reachable)
- Interactive API docs: <http://localhost:8000/api/v1/docs>

Settings come from environment variables or a `.env` file in the folder you start from
(see [`.env.example`](../.env.example)). To use a local PostgreSQL, set `DATABASE_URL`.

## Database

The schema is in the SQLAlchemy models of each module (`app/<module>/models.py`) and in the
Alembic migrations (`alembic/versions/`). Both follow
[`docs/architecture/domain-model.md`](../docs/architecture/domain-model.md), section 2.

```bash
alembic upgrade head    # create or update the tables in DATABASE_URL
python -m app.seed      # load data/seed/catalog.csv if the catalogue is empty
alembic downgrade base  # remove every table
```

The backend container runs the first two commands before it starts (#114). The seed file is
read from `SEED_CATALOG_PATH`; by default it is `data/seed/catalog.csv` in the repository.

**Changing the schema:** change the model, then create a new migration and check it before you
commit it. Never edit a migration that is already in `develop`. Tell Berke before a schema
change, so that two pull requests do not add conflicting migrations.

```bash
alembic revision --autogenerate -m "Add the ... column"
alembic check           # "No new upgrade operations detected" when models and migrations match
```

## Checks before a pull request

```bash
ruff check .            # lint
ruff format .           # formatting
pytest --cov            # tests with coverage (CI fails below 50%)
pytest -m unit --cov    # unit tests only
```

Tests marked `db` need PostgreSQL and are skipped unless `TEST_DATABASE_URL` points to an
empty test database, for example
`postgresql+psycopg://collectree:change-me@localhost:5432/collectree_test`.
**These tests delete every table in that database**, so never use the development database.

## Folder structure

```text
backend/
├── alembic/             # migrations (versions/0001_initial_schema.py creates every table)
├── app/
│   ├── main.py          # creates the app and registers every router under /api/v1
│   ├── models.py        # imports every model, so that Alembic sees the whole schema
│   ├── seed.py          # loads the seed catalogue
│   ├── core/            # settings, database session, Problem errors, password and JWT helpers
│   ├── system/          # /health: the example module to copy
│   ├── auth/            # one folder per module (C4 model, section 3.1)
│   ├── catalog/
│   ├── collection/
│   ├── pricing/
│   ├── users/
│   ├── messaging/
│   └── offers/
└── tests/
    ├── unit/            # no PostgreSQL or HTTP client (marker: unit)
    ├── api/             # calls through the TestClient (marker: api)
    └── db/              # needs PostgreSQL (marker: db)
```

## Adding an endpoint

Each module has the same files. Copy the pattern of `app/system/`:

| File | What goes in it |
|---|---|
| `router.py` | The HTTP layer: path, `operation_id` from `api/openapi.yaml`, request and response models. Calls the service; no business rules. |
| `service.py` | The business rules (BR-xx). Takes a `Session` and plain values, returns plain values or models, and raises `ProblemError` for errors. Does not know about HTTP. |
| `schemas.py` | Pydantic request and response models, named as in `api/openapi.yaml` (for example `RegisterRequest`). |
| `models.py` | SQLAlchemy models of the tables the module owns, based on `app.core.db.Base`. |

Rules (C4 model, section 3.2; reviewers check them):

1. A module reads and writes only its own tables. To use another module, call its service.
2. Services depend only on lower modules: `core` → `auth` → `catalog` → `collection` → `pricing` → (`offers`, `messaging`, `users`).
3. Use the `operation_id` from `api/openapi.yaml`, and update the YAML in the same pull request if the contract changes.
4. Every new service function comes with tests in the same pull request.

### Errors

Raise `ProblemError` from a service; the client receives an `application/problem+json` body
as defined by the `Problem` schema:

```python
from app.core.errors import ProblemError

raise ProblemError(409, code="EMAIL_TAKEN", detail="This email is already registered.")
```

Invalid request bodies return `400 VALIDATION_ERROR` (not FastAPI's default 422), and
unexpected errors return `500 INTERNAL_ERROR` without internal details.

### Database session

Add `db: Session = Depends(get_db)` to a router function and pass `db` to the service.
The session is committed when the request succeeds and rolled back when it fails.

### Shared test fixtures (tests/conftest.py)

| Fixture | Purpose |
|---|---|
| `db_session` | Fresh in-memory SQLite `Session` with all tables created for each test. |
| `client` | FastAPI `TestClient` wired to `db_session`. |
| `user` | Registered `User` (`collector` / `collector@example.com`, password `password123`). |
| `auth_headers` | `{"Authorization": "Bearer <token>"}` header for `user`. |
| `price_provider` | `MockPriceProvider` with no prices configured; tests add the quotes they need. |
