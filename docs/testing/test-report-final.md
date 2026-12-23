# Final Integration & End-to-End Test Report

- **Project:** CollecTree (`SENG321-TEAM-1/CollecTree`)
- **Release Branch / Commit:** `develop` @ `77af252`
- **CI Run:** [CI #154 — actions/runs/51362147609](https://github.com/SENG321-TEAM-1/CollecTree/actions/runs/51362147609)
- **Date:** 2026-12-23
- **Status:** All 5 CI jobs passed (`backend-tests`, `frontend-build`, `docker-smoke`, `e2e`, `sonarqube`)

---

## 1. Summary

| Suite | Environment | Total | Passed | Flaky | Failed | Duration |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Backend (Unit + DB + API) | Python 3.12.16, pytest 9.2.0, PostgreSQL 16 | 277 | 277 | 0 | 0 | 31.91s |
| End-to-End (Playwright) | Chromium, Docker Compose stack | 4 | 3 | 1 | 0 | 19.6s |

---

## 2. Backend Integration & API Tests (`backend/tests/api`)

Executed against PostgreSQL 16 inside the `backend-tests` CI job (1 warning: `StarletteDeprecationWarning` from `fastapi/testclient.py`).

### API Test Modules (17 modules)
- `tests/api/test_acceptance.py`
- `tests/api/test_auth_fixtures.py`
- `tests/api/test_catalog.py`
- `tests/api/test_collection.py`
- `tests/api/test_collection_list.py`
- `tests/api/test_errors.py`
- `tests/api/test_health.py`
- `tests/api/test_lifespan.py`
- `tests/api/test_login.py`
- `tests/api/test_messaging.py`
- `tests/api/test_offers.py`
- `tests/api/test_portfolio.py`
- `tests/api/test_price_history.py`
- `tests/api/test_register.py`
- `tests/api/test_remove_item.py`
- `tests/api/test_update_item.py`
- `tests/api/test_users.py`

### Database & Unit Test Suites
- **DB tests (`backend/tests/db`):** `test_constraints.py`, `test_migrations.py`, `test_seed.py`
- **Unit tests (`backend/tests/unit`):** `test_auth_service.py`, `test_catalog_service.py`, `test_collection_service.py`, `test_config.py`, `test_db.py`, `test_messaging_service.py`, `test_offers_service.py`, `test_price_job.py`, `test_price_matching.py`, `test_price_provider_fixture.py`, `test_price_providers.py`, `test_pricing_service.py`, `test_security.py`, `test_seed.py`, `test_users_service.py`

All **277** collected tests passed (`277 passed, 1 warning in 31.91s`).

---

## 3. Code Coverage

Required CI threshold: **50%**. Achieved total coverage: **98.81%** (1,373 statements, 11 missed, 220 branches, 8 partial).

Modules below 100% coverage:
| Module | Stmts | Miss | Branch | BrPart | Cover | Missing Lines |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `app/auth/dependencies.py` | 23 | 1 | 8 | 1 | 94% | 29 |
| `app/collection/service.py` | 69 | 2 | 24 | 2 | 96% | 150, 162 |
| `app/messaging/service.py` | 66 | 3 | 14 | 0 | 96% | 62–65 |
| `app/offers/service.py` | 83 | 1 | 32 | 1 | 98% | 91 |
| `app/pricing/job.py` | 47 | 3 | 6 | 1 | 92% | 80–82 |
| `app/pricing/portfolio.py` | 69 | 0 | 16 | 2 | 98% | 46->48, 75->84 |
| `app/seed.py` | 44 | 1 | 8 | 1 | 96% | 93 |

All other backend modules (auth, catalog, collection router/schemas/models, core, messaging router/schemas/models, offers router/schemas/models, pricing providers/router/scheduler/schemas/service, system, users) reached **100%** statement and branch coverage.

*(Note: Unit-test-only coverage is measured separately in the `Measure unit-test coverage` CI step of the same run.)*

---

## 4. End-to-End Tests (Playwright)

- **Artifact:** Playwright HTML report & JUnit report uploaded in [CI #154 (`e2e` job)](https://github.com/SENG321-TEAM-1/CollecTree/actions/runs/51362147609/job/158684941625)

| Spec File | Journey | Result | Duration |
| :--- | :--- | :--- | :--- |
| `tests/messaging-flow.spec.js` | Messaging flow: empty inbox, send message, receive and reply | Passed | 2.3s |
| `tests/mvp-journey.spec.js` | MVP journey: register, log in, add a model, see market price, edit, open portfolio | Passed | 1.6s |
| `tests/offer-flow.spec.js` | Accepting one offer cancels the competing offer on the same item | Passed | 2.5s |
| `tests/profile-flow.spec.js` | Public profile flow: view profile and Send message visibility | Flaky (Passed on retry #1) | 10.6s / 1.6s |

---

## 5. Traceability (US-01 – US-10)

| Story | Primary Test Modules |
| :--- | :--- |
| US-01 / US-02 (Auth: Register & Login) | `tests/api/test_register.py`, `tests/api/test_login.py`, `tests/unit/test_auth_service.py`, `tests/unit/test_security.py`, `e2e/tests/mvp-journey.spec.js` |
| US-03 (Catalog & Collection) | `tests/api/test_catalog.py`, `tests/api/test_collection.py`, `tests/api/test_collection_list.py`, `tests/api/test_update_item.py`, `tests/api/test_remove_item.py`, `e2e/tests/mvp-journey.spec.js` |
| US-04 (Public Profile — #84, #190) | `tests/api/test_users.py`, `tests/unit/test_users_service.py`, `e2e/tests/profile-flow.spec.js` |
| US-05 (Pricing & Market History — #85) | `tests/api/test_price_history.py`, `tests/api/test_portfolio.py`, `tests/unit/test_pricing_service.py`, `tests/unit/test_price_job.py`, `tests/unit/test_price_providers.py`, `tests/unit/test_price_matching.py` |
| US-06 – US-08 (Offers & Messaging) | `tests/api/test_offers.py`, `tests/api/test_messaging.py`, `tests/unit/test_offers_service.py`, `tests/unit/test_messaging_service.py`, `e2e/tests/offer-flow.spec.js`, `e2e/tests/messaging-flow.spec.js` |
| US-09 (Acceptance Criteria API Tests — #86) | `tests/api/test_acceptance.py` and PR #210 additions |
| US-10 (System / Health / Errors) | `tests/api/test_health.py`, `tests/api/test_errors.py`, `tests/api/test_lifespan.py` |

---

## 6. Defects Found & Resolved During Testing

1. **Empty public profile filter bar assertion (`#190` / PR #234):** Empty public profiles do not render `#public-filter-brand`, `#public-filter-scale`, or `#public-filter-series` filter controls. Assertions were removed in `fa898c1`.
2. **Playwright strict mode violation on public profile username (`#190` / PR #234):** `getByText('@<username>')` matched both the `<h1>` page title and the filter bar label. Fixed by using `getByRole('heading', { name: '@<username>' })`.
3. **Formatting / UTF-8 BOM in `test_users.py` (`#84` / PR #233):** Cleaned encoding and formatted with `ruff` so CI passed.
4. **Flaky redirect timing in `profile-flow.spec.js` (CI #154):** On the first attempt, registration stayed on `/register` → `/login` instead of redirecting to `/collection` within the 10s timeout; passed immediately on `retry #1` (1.6s).
