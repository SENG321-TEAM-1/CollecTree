# Final Integration & End-to-End Test Report

- **Project:** CollecTree (`SENG321-TEAM-1/CollecTree`)
- **Release Branch / Commit:** `develop` @ `77af252`
- **CI Run:** [CI #154 — actions/runs/51362147609](https://github.com/SENG321-TEAM-1/CollecTree/actions/runs/51362147609)
- **Date:** 2026-12-23
- **Status:** All required checks passed

---

## 1. Summary

| Suite | Environment | Total | Passed | Flaky | Failed | Duration |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Backend (Unit + DB + API) | Python 3.12.16, pytest 9.2.0, PostgreSQL 16 | 277 | 277 | 0 | 0 | 31.91s |
| Frontend Unit Tests | Node test runner (`npm test`) | 25 | 25 | 0 | 0 | — |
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

### Frontend Unit Tests (`frontend/src/**/*.test.js`)
Since PR #231, the `frontend-build` job runs `npm test` using the Node test runner. In CI run #154, **25/25** tests passed (**0 failed**). The test files live under `frontend/src/**/*.test.js` and verify the pure functions of forms, filters, and pages.

---

## 3. Code Coverage

Required CI threshold: **50%**.
- **Total backend coverage:** **98.81%** (1,373 statements, 11 missed, 220 branches, 8 partial).
- **Unit-test-only coverage (`Measure unit-test coverage` step):** **114 unit tests passed, 81% coverage with branches**, which is also far above the 50% threshold.

Modules below 100% total coverage:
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

See [`docs/requirements/traceability-matrix.md`](../requirements/traceability-matrix.md) for the full requirements traceability matrix.

| Story | Automated tests |
| :--- | :--- |
| US-01 Registration | `tests/api/test_register.py`, `tests/unit/test_auth_service.py`, `tests/unit/test_security.py`, `e2e/tests/mvp-journey.spec.js` |
| US-06 Login | `tests/api/test_login.py`, `tests/api/test_acceptance.py` (`test_us06_*`), `e2e/tests/mvp-journey.spec.js` |
| US-02 Add item | `tests/api/test_catalog.py`, `tests/api/test_collection.py`, `tests/api/test_collection_list.py`, `tests/api/test_acceptance.py` (`test_us02_*`), `e2e/tests/mvp-journey.spec.js` |
| US-07 Remove item | `tests/api/test_remove_item.py`, `tests/api/test_acceptance.py` (`test_us07_*`) |
| US-10 Edit item | `tests/api/test_update_item.py`, `tests/api/test_acceptance.py` (`test_us10_*`), `e2e/tests/mvp-journey.spec.js` |
| US-08 Market prices | `tests/api/test_price_history.py`, `tests/unit/test_price_job.py`, `tests/unit/test_price_providers.py`, `tests/unit/test_price_matching.py`, `tests/api/test_acceptance.py` (`test_us08_*`) |
| US-03 Portfolio | `tests/api/test_portfolio.py`, `tests/unit/test_pricing_service.py`, `tests/api/test_acceptance.py` (`test_us03_*`), `e2e/tests/mvp-journey.spec.js` |
| US-04 Social discovery | `tests/api/test_users.py`, `tests/unit/test_users_service.py`, `frontend/src/pages/publicProfileFilters.test.js`, `e2e/tests/profile-flow.spec.js` |
| US-05 Direct messaging | `tests/api/test_messaging.py`, `tests/unit/test_messaging_service.py`, `e2e/tests/messaging-flow.spec.js` |
| US-09 Trade and cash offers | `tests/api/test_offers.py`, `tests/unit/test_offers_service.py`, `frontend/src/offers/offerForm.test.js`, `e2e/tests/offer-flow.spec.js` |

---

## 6. Defects Found & Resolved During Testing

### Product Defects
1. **Concurrent offer responses (`#207`):** Two answers to the same offer at the same moment could both succeed. Fixed with a row lock and covered by `test_concurrent_status_change_after_initial_read_returns_409`.
2. **Exploratory & Docker Compose demo rehearsal defects (`#221`, `#222`, `#226`):** Explore link to a user that does not exist, price history page without a chart, and a 60-second wait while the backend is down. Fixed in `#228`, `#223`, and `#227`.

### Test Code & CI Fixes
1. **Empty public profile filter bar assertion (`#190` / PR #234):** Empty public profiles do not render `#public-filter-brand`, `#public-filter-scale`, or `#public-filter-series` filter controls. Assertions were removed in `fa898c1`.
2. **Playwright strict mode violation on public profile username (`#190` / PR #234):** `getByText('@<username>')` matched both the `<h1>` page title and the filter bar label. Fixed by using `getByRole('heading', { name: '@<username>' })`.
3. **Formatting / UTF-8 BOM in `test_users.py` (`#84` / PR #233):** Cleaned encoding and formatted with `ruff` so CI passed.
4. **Flaky redirect timing in `profile-flow.spec.js` (CI #154):** Playwright retries failed tests up to 2 times in CI (`retries: 2` in `playwright.config`). Due to a slow first registration redirect, the first attempt stayed on `/register` → `/login` instead of redirecting to `/collection` within the 10s timeout, and it passed on the first retry (`retry #1`, 1.6s).