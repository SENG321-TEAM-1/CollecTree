# Requirements Traceability Matrix

This table traces every user story of the product backlog to the work that delivered it: acceptance criteria → task issues → pull requests → automated tests. The requirement side (functional requirements, API operations, business rules) is in section 7 of the [SRS](srs.md). Status as of the release `v1.0.0`.

| Story | Points | Status | Acceptance criteria | Tasks | Pull requests | Automated tests | Product Owner acceptance |
|---|---|---|---|---|---|---|---|
| US-01 Registration | 3 | Done (Sprint 3) | [#4](https://github.com/SENG321-TEAM-1/CollecTree/issues/4) | #52, #53, #77 | #153, #158, #181 | `tests/api/test_register.py` | Closed after the acceptance tests passed |
| US-06 Login | 3 | Done (Sprint 3) | [#21](https://github.com/SENG321-TEAM-1/CollecTree/issues/21) | #57, #59, #79 | #176, #166, #181 | `tests/api/test_login.py`, `tests/api/test_acceptance.py` (`test_us06_*`) | Closed after the acceptance tests passed |
| US-02 Add item | 5 | Done (Sprint 3) | [#5](https://github.com/SENG321-TEAM-1/CollecTree/issues/5) | #74, #75, #169, #80 | #162, #160, #173, #181 | `tests/api/test_catalog.py`, `tests/api/test_collection.py`, `tests/api/test_collection_list.py`, `tests/api/test_acceptance.py` (`test_us02_*`) | Closed after the acceptance tests passed |
| US-07 Remove item | 2 | Done (Sprint 3) | [#22](https://github.com/SENG321-TEAM-1/CollecTree/issues/22) | #60, #67, #81 | #179, #180, #181 | `tests/api/test_remove_item.py`, `tests/api/test_acceptance.py` (`test_us07_*`) | Closed after the acceptance tests passed |
| US-10 Edit item | 3 | Done (Sprint 3) | [#107](https://github.com/SENG321-TEAM-1/CollecTree/issues/107) | #150, #151, #152 | #172, #159, #181 | `tests/api/test_update_item.py`, `tests/api/test_acceptance.py` (`test_us10_*`) | Closed after the acceptance tests passed |
| US-08 Market prices | 8 | Done (Sprint 3) | [#23](https://github.com/SENG321-TEAM-1/CollecTree/issues/23) | #54, #55, #82 | #154, #155, #181 | `tests/api/test_price_history.py`, `tests/unit/test_price_job.py`, `tests/unit/test_price_providers.py`, `tests/api/test_acceptance.py` (`test_us08_*`) | Closed after the acceptance tests passed |
| US-03 Portfolio | 3 | Done (Sprint 3) | [#6](https://github.com/SENG321-TEAM-1/CollecTree/issues/6) | #70, #71, #83 | #174, #168, #181 | `tests/api/test_portfolio.py`, `tests/api/test_acceptance.py` (`test_us03_*`) | Closed after the acceptance tests passed |
| US-04 Social discovery | 5 | Done (final release) | [#7](https://github.com/SENG321-TEAM-1/CollecTree/issues/7) | #62, #63, #84 | #212, #213, #233, #234 | `tests/api/test_users.py`, `tests/unit/test_users_service.py`, `frontend/src/pages/publicProfileFilters.test.js`, `e2e/tests/profile-flow.spec.js` | Accepted on 20 December 2026 (#7) |
| US-05 Direct messaging | 8 | Done (final release) | [#8](https://github.com/SENG321-TEAM-1/CollecTree/issues/8) | #72, #73, #85 | #199, #200, #209 | `tests/api/test_messaging.py`, `tests/unit/test_messaging_service.py`, `e2e/tests/messaging-flow.spec.js` | Accepted on 20 December 2026 (#8) |
| US-09 Trade and cash offers | 8 | Done (final release) | [#24](https://github.com/SENG321-TEAM-1/CollecTree/issues/24) | #76, #78, #86 | #207, #208, #210, #218 | `tests/api/test_offers.py`, `tests/unit/test_offers_service.py`, `frontend/src/offers/offerForm.test.js`, `e2e/tests/offer-flow.spec.js` | Accepted on 20 December 2026 (#24) |

## End-to-end tests

| Journey | File | Pull request | Stories |
|---|---|---|---|
| Register, log in, add a model, see its market price, edit it, open the portfolio | `e2e/tests/mvp-journey.spec.js` | #206 | US-01, US-06, US-02, US-08, US-10, US-03 |
| Start a conversation from a profile, send a message, reply | `e2e/tests/messaging-flow.spec.js` | #219 | US-04, US-05 |
| Two offers on one item; accepting one cancels the other | `e2e/tests/offer-flow.spec.js` | #218 | US-09 |
| Open another collector's profile; "Send message" is shown to visitors and hidden on the owner's own profile | `e2e/tests/profile-flow.spec.js` | #234 | US-04 |

## Backlog items that were not delivered

None. All 10 user stories (48 story points) are delivered.
