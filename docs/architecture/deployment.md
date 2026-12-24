# Deployment

| Field | Value |
|---|---|
| Project | CollecTree |
| Course | BM 321 / SENG 321 Software Engineering — Sprint 2, updated for the final release |
| Version | 1.0.0 |
| Owner (Accountable) | Berke Akman — Lead Software Architect |
| Responsible for the Docker setup | Çağrı Baynal — DevOps and CI/CD Infrastructure Engineer |
| Shared test server on Azure | Ata Eren Atlı (section 7) |
| Decisions | Docker Compose decisions by the DevOps engineer: [#114](https://github.com/SENG321-TEAM-1/CollecTree/issues/114) (2026-11-17) |
| Sources | [C4 model](c4-model.md), Level 2; [ADR-001](../adr/ADR-001-architecture-style-and-technology-stack.md); [`.env.example`](../../.env.example) |

> **Status:** agreed. The architect proposed the values below, and the DevOps engineer confirmed all of them in the Docker Compose decisions issue [#114](https://github.com/SENG321-TEAM-1/CollecTree/issues/114). They are implemented in `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, and `frontend/nginx.conf` since Sprint 3 (#164), and the `docker-smoke` and `e2e` CI jobs start the system with them on every pull request.

The whole system runs on **one machine with Docker** and starts with **one command** (course requirement, constraint in the [system boundary](system-boundary.md)). The same setup is used for development, for the demo, and for the jury.

---

## 1 UML deployment diagram

```mermaid
flowchart LR
    subgraph client ["«device» User's computer"]
        subgraph browser ["«execution environment» Web browser"]
            spa["«artifact»<br/>React single-page app<br/>(downloaded from frontend)"]
        end
    end

    subgraph host ["«device» Host machine (team laptop or demo machine)"]
        subgraph docker ["«execution environment» Docker Engine, Compose project collectree"]
            subgraph fe ["«container» frontend : nginx:alpine"]
                static["«artifact» SPA build (dist/)"]
                proxy["«artifact» nginx.conf<br/>/ → static files<br/>/api → backend:8000"]
            end
            subgraph be ["«container» backend : python:3.12-slim"]
                app["«artifact» FastAPI app (uvicorn)<br/>with APScheduler price job"]
                mig["«artifact» Alembic migrations<br/>and seed data"]
            end
            subgraph dbc ["«container» db : postgres:16-alpine"]
                pg["«execution environment» PostgreSQL 16"]
            end
            vol[("«volume» pgdata")]
            env["«file» .env"]
        end
    end

    ebay["«external system»<br/>eBay Browse API"]
    tcmb["«external system»<br/>TCMB"]

    spa -->|"HTTP :8080<br/>(HTTPS in a public deployment)"| proxy
    proxy -->|"HTTP :8000<br/>internal network"| app
    app -->|"TCP :5432<br/>internal network"| pg
    pg --- vol
    env -. "environment variables" .-> be
    env -. "environment variables" .-> dbc
    app -->|"HTTPS :443"| ebay
    app -->|"HTTPS :443"| tcmb
```

Only port **8080** of the `frontend` container is published to the host. The `backend` and `db` containers are reachable only inside the Compose network, so the database can never be reached from outside, and the browser talks to one address only (no CORS configuration needed).

---

## 2 Services

| Service | Image | Published port | Depends on | Health check | Responsibility |
|---|---|---|---|---|---|
| `frontend` | Built from `./frontend/Dockerfile`: stage 1 `node:22-alpine` builds the app, stage 2 `nginx:alpine` serves it | `8080:80` | `backend` | HTTP `GET /` | Serves the web app and forwards `/api` to the backend |
| `backend` | Built from `./backend/Dockerfile`, based on `python:3.12-slim` | none (`8000` internal) | `db` (healthy) | HTTP `GET /api/v1/health` | REST API, business rules, daily price job |
| `db` | `postgres:16-alpine` | none (`5432` internal) | – | `pg_isready` | Stores all data in the `pgdata` volume |

| Volume | Mounted in | Holds | Survives `docker compose down` |
|---|---|---|---|
| `pgdata` | `db` at `/var/lib/postgresql/data` | All database data | Yes. Only `docker compose down -v` deletes it |
| `./data/seed` (folder of the repository, read only) | `backend` at `/data/seed` | The seed catalogue `catalog.csv` | Yes, it is part of the repository |

**Environment variables** come from `.env`, which each developer creates from `.env.example`. The file is never committed (#94).

| Variable | Used by | Purpose |
|---|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | `db`, `backend` | Database name and credentials |
| `DATABASE_URL` | `backend` | Connection string to `db` |
| `JWT_SECRET`, `JWT_EXPIRE_MINUTES` | `backend` | Signing and lifetime of login tokens |
| `PRICE_PROVIDER` | `backend` | `seed` (default) or `ebay` ([ADR-003](../adr/ADR-003-market-price-and-exchange-rate-source.md)) |
| `PRICE_JOB_ENABLED`, `PRICE_JOB_HOUR`, `PRICE_JOB_TIMEZONE` | `backend` | Whether and when the daily price job runs (default: every day at 16:00 Europe/Istanbul) |
| `EBAY_ENVIRONMENT`, `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET` | `backend` | eBay keyset; only needed when `PRICE_PROVIDER=ebay` |
| `TCMB_RATES_URL` | `backend` | Address of the daily exchange rates |

`SEED_CATALOG_PATH` is set in `docker-compose.yml`, not in `.env`. All three services restart automatically (`restart: unless-stopped`).

---

## 3 Start-up order

1. `db` starts and becomes healthy when `pg_isready` succeeds.
2. `backend` starts only after `db` is healthy. It runs `alembic upgrade head`, loads the seed catalogue if the catalogue is empty, and then starts uvicorn. The price scheduler starts and stops with the API process.
3. `frontend` starts and serves the web app. Requests to `/api` are forwarded to `backend`.

Loading the seed data only when the catalogue is empty makes the start-up **idempotent**: restarting the system never duplicates data.

---

## 4 Operating the system

These commands are what the team shows in the demo ("deployment, data handling, and recovery").

| Task | Command | Result |
|---|---|---|
| First start | `cp .env.example .env` and then `docker compose up --build` | Builds the images, creates the database, loads the seed data, opens the app at `http://localhost:8080` |
| Stop | `docker compose down` | Containers stop; data stays in `pgdata` |
| Start again | `docker compose up` | The same data is back |
| Restart one service | `docker compose restart backend` | The API restarts; the web app and data are not affected |
| Reset to a clean demo state | `docker compose down -v` and then `docker compose up --build` | The volume is deleted; the database is created again with only the seed data |
| Back up the database | `docker compose exec db pg_dump -U collectree collectree > backup.sql` | A SQL file with all data on the host |
| Restore a backup | `docker compose exec -T db psql -U collectree collectree < backup.sql` | The data from the backup is loaded into an empty database |
| Read the logs | `docker compose logs -f backend` | API requests and the price job summary |

---

## 5 Failure and recovery

| Failure | What the user sees | Recovery |
|---|---|---|
| eBay is not reachable or production access is missing | Prices stay at their last known value | Automatic: the job keeps the last price and continues (NFR-REL-01). Long term: `PRICE_PROVIDER=seed` |
| TCMB is not reachable, or it is a weekend or holiday | Prices use the last known rate | Automatic: the last rate is reused and marked as stale (NFR-REL-02) |
| The `backend` container stops | The web app shows an error for every action | Automatic restart after a crash; after a manual stop, `docker compose up -d backend`. No data is lost |
| The `db` container stops | The API returns errors | Automatic restart after a crash; after a manual stop, `docker compose up -d db`. Data is kept in `pgdata` (NFR-REL-04) |
| The database is damaged or the demo data is wrong | Wrong or missing data | Restore the last backup, or reset to the seed data (section 4) |

---

## 6 Decisions

The DevOps engineer decided the open points of the draft in [#114](https://github.com/SENG321-TEAM-1/CollecTree/issues/114) on 2026-11-17:

| Open point | Decision | Where it is applied |
|---|---|---|
| Images and versions | Final: `postgres:16-alpine`, `python:3.12-slim`, `node:22` (build stage), `nginx:alpine` | Section 2 |
| nginx as the reverse proxy for `/api` | Agreed: nginx serves the frontend build and forwards `/api` to `backend:8000`, so no CORS configuration is needed | Section 1; the [C4 container diagram](c4-model.md) shows the forwarding |
| Health endpoint for the `backend` | Agreed: `GET /api/v1/health` returns 200 when the API and the database are reachable | Section 2; `getHealth` in `api/openapi.yaml` |
| Loading the seed data | Agreed: the backend loads it at start-up when the catalogue is empty, right after `alembic upgrade head` | Section 3 |

---

## 7 Shared test server on Azure

The graded installation is the local one: `docker compose up` on one computer, as described above. Because every local installation has its own database, team members cannot find each other's profiles or exchange messages and offers between two computers. On 22 December Ata Eren Atlı therefore set up a shared test server; it is also the backup address for the live demo.

| Field | Value |
|---|---|
| Address | https://collectree-app.polandcentral.cloudapp.azure.com |
| Host | One Ubuntu virtual machine on Azure (Azure for Students subscription of Ata Eren Atlı), region Poland Central |
| Application | The same `docker-compose.yml` and images as the local installation; no change to the code |
| HTTPS | Caddy runs in front of the `frontend` container and gets and renews a Let's Encrypt certificate for the address. Plain HTTP requests are redirected to HTTPS |
| Open ports | `22` (SSH for the administrator), `80` (redirect to HTTPS), `443` (HTTPS). The `frontend` port `8080` is published as in section 2, but the Azure network security group blocks it from outside, so it is reached only through Caddy; `backend` and `db` are not published |
| Secrets | The server has its own `.env` with random values for `POSTGRES_PASSWORD` and `JWT_SECRET` (`openssl rand -hex 32`); the values of `.env.example` are not used |
| Updates | Until the release, the server checks `develop` every 10 minutes and rebuilds the containers when it has changed; the data in `pgdata` is kept. From the release on 26 December, the server stays on the tag `v1.0.0`, and automatic updates are turned off |
| Backup | Before the live demo: `docker compose exec db pg_dump -U collectree collectree > backup.sql` (section 4) |
| Removal | The resource group is deleted after the in-class demonstration, so no cost remains |

The Caddy container, the network security group rules, and the update job are settings of this server only; `docker-compose.yml` is used unchanged, so the local installation stays one command.
