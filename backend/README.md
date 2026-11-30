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

## Checks before a pull request

```bash
ruff check .            # lint
ruff format .           # formatting
pytest --cov            # tests with coverage (CI fails below 50%)
pytest -m unit --cov    # unit tests only
```

## Folder structure

```text
backend/
├── app/
│   ├── main.py          # creates the app and registers every router under /api/v1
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
    ├── unit/            # no database or HTTP client (marker: unit)
    └── api/             # calls through the TestClient (marker: api)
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
