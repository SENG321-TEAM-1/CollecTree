# Software Test Plan — CollecTree

| Field | Value |
|---|---|
| Project | CollecTree |
| Version | 0.2.0 (draft for Sprint 3) |
| Owner (Accountable) | Kemal Yusuf Ateşer — Quality Assurance and Test Automation Engineer |
| Consulted | Berke Akman (Architect), Ata Eren Atlı (Implementation), Çağrı Baynal (DevOps) |

## 1. Document Purpose and Scope
This document defines the overall verification and validation strategy for the **CollecTree** diecast model cataloging and trading platform for **Sprint 2** and subsequent release milestones. It establishes test levels, environments, CI/CD quality gates, entry/exit criteria, risk mitigations, and traceability across functional user stories (`US-01` through `US-10`) and non-functional requirements (`NFR-PERF`, `NFR-REL`, `NFR-SEC`, `NFR-USA`, `NFR-MAIN`, `NFR-PORT`, `NFR-COMP`).

### 1.1 In Scope
* **Authentication & Profile Management (`US-01`, `US-06`):** Registration validation, duplicate credential rejection, password hashing, and JWT-based authentication lifecycle.
* **Collection Management (`US-02`, `US-07`, `US-10`):** Adding diecast models with private purchase metadata, updating item attributes/trade status, and removing items from a user's collection.
* **Portfolio & Market Valuation (`US-03`, `US-08`):** Portfolio summary calculations based on the daily market prices, automated market price retrieval, and TCMB exchange rate fallback behavior.
* **Social Discovery, Messaging & Offers (`US-04`, `US-05`, `US-09`):** Public collection browsing, privacy enforcement on purchase prices, direct messaging threads, and concurrent offer acceptance/cancellation rules.
* **API Contract & Quality Gates:** Compliance with `api/openapi.yaml`, unit test coverage thresholds, and containerized startup verification.

### 1.2 Out of Scope
* Third-party payment gateway settlement (CollecTree coordinates trade and cash offers without in-app financial clearing).
* Native iOS/Android mobile applications (the first release targets desktop web browsers).

### 1.3 Related documents
* [Non-functional requirements and quality measures](../requirements/non-functional-requirements.md): the `NFR-*` IDs used in this plan
* [Software Requirements Specification](../requirements/srs.md): the functional requirements and the user stories `US-01` to `US-10`
* [Domain model](../architecture/domain-model.md): the business rules `BR-01` to `BR-19` (section 3)
* [ADR-003: market price and exchange rate source](../adr/ADR-003-market-price-and-exchange-rate-source.md): the price rules
* [OpenAPI contract](../../api/openapi.yaml): the request and response schemas and the error responses
* [User flows](../design/user-flows.md): the on-screen messages that the API tests check

---

## 2. Test Levels and Strategy

| Test Level | Target Scope | Tools & Framework | Execution Trigger | Responsibility |
|---|---|---|---|---|
| **Unit Testing** | Domain services, validation rules, JWT utilities, valuation math, TCMB stale-rate fallback (`NFR-REL-02`) | `pytest`, `pytest-cov`, `unittest.mock` | Automated on every Push and Pull Request via GitHub Actions (Sprint 3) | Implementation & QA Engineers |
| **Integration Testing** | REST API endpoints, database persistence, ownership authorization (`403 Forbidden`), concurrent offer locking (`NFR-REL-03`), expired JWT handling | `pytest`, FastAPI `TestClient` / HTTPX, PostgreSQL test container | Local verification & pre-merge validation (scheduled for CI expansion in Sprint 3) | QA & Test Automation Engineer |
| **API Contract Testing** | Request/response schemas, HTTP status codes, and RFC 7807 `Problem` error payloads against `api/openapi.yaml` (`NFR-COMP-01`) | `validate-openapi`, Schemathesis / OpenAPI schema assertions | Automated in GitHub Actions CI & PR checks | QA & Backend Engineers |
| **System & E2E Testing** | End-to-end user journeys from login to portfolio visualization (`NFR-USA-01`, max 8 clicks) and multi-user offer flows | Manual test scripts, browser DevTools (`NFR-PERF-03`) | Pre-demo and Sprint review staging checks | QA Engineer & Product Owner |
| **Non-Functional & Portability Testing** | Cold/warm Docker startup time (`NFR-PORT-01`), container restart persistence (`NFR-REL-04`), read latency under 1,000 items (`NFR-PERF-01`), cross-browser compatibility (`NFR-COMP-02`) | `docker compose`, load script, Chrome / Firefox / Safari | Before the final demo | DevOps & QA Engineers |

---

## 3. Test Environment and CI/CD Pipeline

### 3.1 Local & Containerized Test Environment
* **Orchestration:** Docker & Docker Compose (`docker compose up --build`), matching `NFR-PORT-01` targets (initial clean build under 10 minutes; subsequent warm startups under 2 minutes).
* **Database Isolation:** Dedicated PostgreSQL test instance/schema reset per integration test session to prevent cross-test state pollution while verifying volume persistence separately (`NFR-REL-04`).
* **External Provider Stubbing:** eBay pricing sources and TCMB exchange rate endpoints are mocked/stubbed during automated tests to deterministically simulate timeouts, HTTP errors, and weekend/holiday gaps (`NFR-REL-01`, `NFR-REL-02`).

### 3.2 Continuous Integration (GitHub Actions)
- **Trigger:** Every `push` and `pull_request` targeting `develop` or `main`.
- **Today (Sprint 2):** The repository has no backend code yet. CI runs `validate-openapi`, which checks `api/openapi.yaml`, and `render-mermaid`, which renders every Mermaid diagram in the documentation.
- **Planned quality gate (Sprint 3, `NFR-MAIN-01`):** A `pytest` job runs the unit tests with `pytest-cov`. The job fails when coverage is below 50%, and the ruleset makes it a required check, so a pull request cannot be merged while it fails.
- **Integration tests:** They need a PostgreSQL container. They run locally before a pull request is approved, and are added to CI as a separate job during Sprint 3.

---

## 4. Entry and Exit Criteria

### 4.1 Entry Criteria
* Feature or bugfix branch is created from `develop` and linked to a tracked GitHub issue.
* API endpoints conform to `api/openapi.yaml` before test execution.
* Local environment builds cleanly with `docker compose up --build` and `.env.example` variables configured.

### 4.2 Exit Criteria (Sprint / Release Gate)
* **100%** of automated unit tests in GitHub Actions pass (`exit code 0`).
* Backend unit test coverage is **at least 50%** (`NFR-MAIN-01`).
* **Zero** open Critical or Blocker defects (including any authentication bypass, cross-user data mutation, or leak of private purchase prices).
* All critical user journeys (`US-01` through `US-10`) verified against acceptance criteria and documented in PR review checks.

---

## 5. Requirements Traceability Matrix (RTM)

| Requirement ID | Feature / Quality Area | Verification Scenario | Planned / Active Test IDs | Verification Method |
|---|---|---|---|---|
| **US-01** | User Registration | Valid registration succeeds; duplicate email/username or weak password (< 8 chars) returns validation error | `US-01.T` (`TC-AUTH-01`..`04`) | Automated API / Unit Test |
| **US-06** | User Login & Session | Valid credentials issue JWT (`JWT_EXPIRE_MINUTES`); invalid credentials return `401`; expired token rejected (`NFR-SEC-02`) | `US-06.T` (`TC-AUTH-05`..`08`) | Automated API / Integration Test |
| **US-02** | Add Collection Item | Authenticated owner adds model with purchase price/date; unauthenticated request returns `401` | `US-02.T` (`TC-COL-01`..`04`) | Automated API Test |
| **US-07** | Remove Collection Item | Owner deletes own item; attempting to delete another user's item returns `403 Forbidden` (`NFR-SEC-03`) | `US-07.T` (`TC-COL-05`..`07`) | Automated API / Integration Test |
| **US-10** | Edit Collection Item | Owner changes the purchase price, purchase date, or trade status; another user gets `403`; closing an item with pending offers returns `409` (BR-18); changing the model returns `400` (BR-19) | `US-10.T` (`TC-COL-08`..`11`) | Automated API / Integration Test |
| **US-03** | Portfolio Statistics | Total value, item count, and gain/loss metrics match stored collection and market prices; page loads < 2s (`NFR-PERF-03`) | `US-03.T` (`TC-PORT-01`..`03`) | Unit Test + Browser DevTools |
| **US-08** | Market Price Tracking | Daily price job completes < 10 min for 50 models (`NFR-PERF-02`); failed eBay lookup preserves last price (`NFR-REL-01`); holiday TCMB uses stale rate (`NFR-REL-02`) | `US-08.T` (`TC-PRC-01`..`04`) | Unit & Mocked Integration Test |
| **US-04** | Social Discovery | Public profiles/collections are viewable; purchase price and purchase date are stripped from non-owner responses (`NFR-SEC-04`) | `US-04.T` (`TC-SOC-01`..`03`) | Automated API Privacy Test |
| **US-05** | Direct Messaging | Users initiate conversations and exchange messages; unauthorized users cannot read private threads (`NFR-SEC-03`) | `US-05.T` (`TC-MSG-01`..`03`) | Automated API Test |
| **US-09** | Trade / Cash Offers | Offer creation/status updates succeed; accepting one offer concurrently cancels competing offers on the same item (`NFR-REL-03`) | `US-09.T` (`TC-OFR-01`..`04`) | Concurrent Integration Test |

### 5.1 Business rules and test cases

Every business rule in `docs/architecture/domain-model.md` (section 3) and the price rules of ADR-003 have at least one test.

| Rule | Test case | Level |
|---|---|---|
| BR-01 | test_register_with_a_used_username_or_email_returns_409 | Integration |
| BR-02 | test_other_users_do_not_see_purchase_price_and_date | Integration |
| BR-03 | test_changing_or_removing_another_users_item_returns_403 | Integration |
| BR-04 | test_removed_items_are_not_listed_and_cannot_be_offered | Integration |
| BR-05 | test_removing_an_item_in_a_pending_offer_returns_409 | Integration |
| BR-06 | test_offer_without_items_and_without_cash_returns_400 | Unit |
| BR-07 | test_offer_for_an_item_not_open_for_trade_returns_409_and_for_own_item_returns_403 | Integration |
| BR-08 | test_offering_an_item_of_another_user_returns_403 | Integration |
| BR-09 | test_only_receiver_accepts_or_rejects_and_only_sender_withdraws | Integration |
| BR-10 | test_accepting_an_offer_does_not_change_item_owners | Integration |
| BR-11 | test_reading_a_conversation_of_other_users_returns_403 | Integration |
| BR-12 | test_starting_a_second_conversation_with_the_same_user_returns_409 | Integration |
| BR-13 | test_ebay_provider_requests_only_new_condition_listings | Unit |
| BR-14 | test_model_without_price_uses_purchase_price_as_current_value | Unit |
| BR-15 | test_running_the_price_job_twice_on_one_day_keeps_one_price | Integration |
| BR-16 | test_accepting_an_offer_cancels_other_pending_offers_with_the_same_items | Integration |
| BR-17 | test_accepting_an_offer_closes_its_items_for_trade | Integration |
| BR-18 | test_closing_an_item_with_pending_offers_returns_409 | Integration |
| BR-19 | test_changing_the_model_of_an_item_returns_400 | Integration |
| ADR-003 | test_listing_title_must_contain_every_keyword | Unit |
| ADR-003 | test_price_is_not_saved_when_fewer_than_5_listings_remain | Unit |
| ADR-003 | test_price_is_not_saved_when_p75_p25_spread_is_above_2 | Unit |
| ADR-003 | test_listing_a_page_with_limit_above_50_returns_400 | Integration |
| BR-12 | test_starting_a_conversation_with_yourself_returns_400 | Integration |

The ADR-003 tests use saved listing titles and prices, not live eBay calls.

---


### 5.2 Sprint 3 acceptance criteria and their tests

Each acceptance criterion of the Sprint 3 stories has at least one test (#77, #79, #80, #81, #82, #83, #152). File names are under `backend/tests/`. Criteria about the screens are checked by hand on the release commit (manual end-to-end test, 13 December).

| Story | Acceptance criterion | Test |
|---|---|---|
| US-01 | Unique username (3–30), valid email, password of at least 8 characters; otherwise `400` | `api/test_register.py::test_invalid_or_missing_field_returns_400`, `::test_longest_allowed_values_are_accepted` |
| US-01 | Taken email or username returns `409` | `api/test_register.py::test_taken_username_or_email_returns_409`, `unit/test_auth_service.py::test_username_check_ignores_case` |
| US-01 | Successful registration returns `201`; the user is taken to the dashboard | `api/test_register.py::test_valid_registration_returns_201_and_a_token_for_the_new_user`; redirect: manual |
| US-01 | Passwords are never stored or shown in plain text | `api/test_register.py::test_password_is_stored_only_as_a_hash`, `unit/test_auth_service.py::test_register_creates_the_user_with_a_hashed_password` |
| US-06 | The user logs in with email and password (`200`) | `api/test_login.py::test_correct_credentials_return_200_and_a_token`, `::test_the_email_is_matched_ignoring_case` |
| US-06 | A wrong email or password gives the same `401` | `api/test_login.py::test_wrong_credentials_return_the_same_401` |
| US-06 | Pages that need a login return `401` without a valid token | `api/test_login.py::test_me_without_a_valid_token_returns_401`, `api/test_acceptance.py::test_us06_a_wrong_or_expired_token_returns_401` |
| US-06 | The session survives a refresh until logout; logout closes protected pages | Manual (the token is kept in the browser) |
| US-02 | Search the catalogue by name and filter by brand, scale, and series | `api/test_catalog.py::test_search_models_filters_by_query_and_brand`, `api/test_acceptance.py::test_us02_the_catalogue_is_filtered_by_scale_and_series` |
| US-02 | Price and date are required; a negative price or a future date returns `400` | `api/test_collection.py::test_add_item_rejects_negative_price_and_future_date_400`, `api/test_acceptance.py::test_us02_price_and_date_are_required_and_the_market_value_is_not_entered` |
| US-02 | An unknown model returns `404` | `api/test_collection.py::test_add_item_unknown_model_returns_404` |
| US-02 | The user does not enter a market value; the system fills it | `api/test_acceptance.py::test_us02_the_market_value_is_filled_by_the_system` |
| US-02 | The item can be marked "open for trade"; after saving (`201`) it is listed in the collection | `api/test_collection.py::test_add_item_returns_201`, `api/test_acceptance.py::test_us02_an_added_item_is_listed_in_the_collection` |
| US-02 | Only logged-in users can add items (`401`) | `api/test_collection.py::test_add_item_requires_token_401` |
| US-07 | Only the owner can remove an item (`403`); an unknown item returns `404` | `api/test_remove_item.py::test_another_users_item_returns_403`, `::test_an_unknown_item_returns_404` |
| US-07 | The system asks for confirmation | Manual (collection page, #67) |
| US-07 | An item in a pending offer cannot be removed (`409`, BR-05) | `api/test_remove_item.py::test_the_target_of_a_pending_offer_returns_409`, `::test_an_item_offered_in_a_pending_offer_returns_409` |
| US-07 | After removal (`204`) the item is not listed and the totals change | `api/test_remove_item.py::test_the_owner_removes_an_item`, `api/test_acceptance.py::test_us07_a_removed_item_leaves_the_list_and_the_totals` |
| US-07 | Only logged-in users can remove items (`401`) | `api/test_remove_item.py::test_no_token_returns_401` |
| US-07 | A removed item stays in the past points of the chart (soft delete) | `api/test_acceptance.py::test_us07_a_removed_item_stays_in_the_past_of_the_chart` |
| US-08 | A daily job gets the price of each model from the source | `unit/test_price_job.py::test_each_model_is_priced_and_failures_do_not_stop_the_job`, `::test_scheduler_runs_the_job_every_day_at_the_configured_hour` |
| US-08 | One request per model, not per item | `api/test_acceptance.py::test_us08_a_model_owned_by_many_users_is_priced_once` |
| US-08 | USD prices are converted to TRY with the daily rate | `unit/test_pricing_service.py::test_usd_price_is_converted_to_try_with_the_daily_rate` |
| US-08 | Each price keeps its date, source, and collection time | `unit/test_pricing_service.py::test_usd_price_is_converted_to_try_with_the_daily_rate`, `::test_try_price_is_stored_without_usd_and_rate` |
| US-08 | No answer or no price keeps the last price and the job goes on | `unit/test_pricing_service.py::test_last_price_is_kept_when_there_is_no_new_price`, `unit/test_price_job.py::test_unexpected_error_of_one_model_is_counted_and_the_job_goes_on` |
| US-08 | No exchange rate: the last rate is used and marked as old | `unit/test_pricing_service.py::test_unreachable_bank_reuses_the_last_stored_rate_as_stale`, `::test_weekend_reuses_the_last_published_rate_as_stale` |
| US-08 | Anyone sees the price history, oldest first (`200`); an unknown model returns `404` | `api/test_price_history.py::test_history_is_in_try_from_oldest_to_newest`, `::test_history_needs_no_token`, `::test_unknown_model_returns_404` |
| US-08 | The price is the median of at least 5 eBay listings (ADR-003) | `unit/test_price_matching.py::test_median_of_consistent_prices`, `::test_fewer_than_five_prices_give_no_price`, `unit/test_price_providers.py::test_ebay_quote_is_the_median_of_the_matching_listings` |
| US-08 | The price is labelled "International listing price (eBay), converted to TRY" | Manual (portfolio page) |
| US-03 | Item count, total cost, total value, and profit or loss (`200`) in TRY | `api/test_portfolio.py::test_the_portfolio_totals_the_items_i_have_now` |
| US-03 | A model without a price counts at its purchase price | `api/test_portfolio.py::test_the_portfolio_totals_the_items_i_have_now`, `::test_the_history_has_one_point_per_day` |
| US-03 | One chart point per day; the user chooses the dates | `api/test_portfolio.py::test_the_history_has_one_point_per_day`, `::test_the_history_ends_today_and_covers_30_days_by_default` |
| US-03 | An invalid date or an end before the start returns `400` | `api/test_portfolio.py::test_an_invalid_range_returns_400` |
| US-03 | Only the owner sees the portfolio; no login returns `401` | `api/test_portfolio.py::test_only_my_own_items_count`, `::test_no_token_returns_401`, `api/test_acceptance.py::test_us03_the_portfolio_of_another_user_is_not_shown` |
| US-03 | Totals change after an item is added or removed and after the daily price update | `api/test_acceptance.py::test_us03_adding_an_item_updates_the_totals`, `::test_us03_a_new_daily_price_updates_the_totals`, `::test_us07_a_removed_item_leaves_the_list_and_the_totals` |
| US-10 | The owner changes only the fields sent (`200`) | `api/test_update_item.py::test_the_owner_changes_only_the_fields_sent`, `::test_the_owner_changes_every_field` |
| US-10 | The model cannot be changed; invalid input returns `400` | `api/test_update_item.py::test_invalid_changes_return_400`, `::test_a_future_purchase_date_returns_400` |
| US-10 | Another user's item returns `403`; an unknown or removed item returns `404` | `api/test_update_item.py::test_another_users_item_returns_403`, `::test_an_unknown_item_returns_404`, `::test_a_removed_item_returns_404` |
| US-10 | An item with a pending offer cannot be closed for trade (`409`, BR-18) | `api/test_update_item.py::test_closing_for_trade_with_a_pending_offer_returns_409`, `::test_closing_for_trade_after_the_offer_is_answered_works` |
| US-10 | A price or date change updates the totals | `api/test_acceptance.py::test_us10_a_price_change_updates_the_totals` |
| US-10 | Only logged-in users can edit (`401`) | `api/test_update_item.py::test_no_token_returns_401` |

## 6. Risk Management and Defect Reporting

### 6.1 Testing Risks and Mitigations
* **External API Instability (eBay / TCMB):** Third-party rate limits or downtime could cause flaky tests. *Mitigation:* Use deterministic HTTP mocks in `pytest` and test stale-data fallback paths explicitly (`NFR-REL-01`, `NFR-REL-02`).
* **Integration Tests Not Yet in CI:** Regressions in database queries or concurrency locks could slip past unit-only CI checks. *Mitigation:* Require local execution of integration tests before PR approval and enforce `CODEOWNERS` review on backend/docs changes.
* **Race Conditions in Offer Acceptance:** Simultaneous `PATCH`/`POST` acceptance requests on a single item. *Mitigation:* Execute parallel async/threaded test requests verifying transactional locking (`NFR-REL-03`).

### 6.2 Defect Severity Classification
* **Critical / Blocker:** Data loss on restart, broken authentication, cross-user modification (`403` bypass), exposure of private purchase prices, or CI pipeline failure. Must be resolved before merge.
* **Major:** Incorrect portfolio calculation, failed offer state transition, or response schema mismatch against `api/openapi.yaml`.
* **Minor:** Non-blocking UI alignment issue or suboptimal error phrasing (`NFR-USA-02`).
