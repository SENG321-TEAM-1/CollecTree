# Sprint 3 Process Records

| Field | Value |
|---|---|
| Sprint | 3 — MVP, CI pipeline, and unit tests |
| Dates | 2026-11-30 to 2026-12-14 |
| Owner (Accountable) | Feyza Sayar — Scrum Master and Agile Process Coach |

## 1 Sprint 2 Retrospective Actions

The actions agreed in the Sprint 2 retrospective ([sprint-2.md](sprint-2.md), section 5) and their status in Sprint 3.

| Action | Owner | Status |
|---|---|---|
| Post the stand-up in the team chat before 21:00; Feyza reminds the members who have not posted by 20:00 | Feyza, everyone | In progress |
| Review the pull requests that need your code owner approval within one day; tell the team when you cannot | Elif, Berke | In progress |
| Check a pull request against its issue and the review checklist before asking for a review | Everyone | In progress |
| Split the implementation into small pull requests per user story, so that reviews stay short | Ata, Berke | In progress: the backend skeleton (#148) and the database schema (#149) are separate pull requests |

## 2 Sprint 3 Planning

**Sprint goal:** Deliver a working MVP of the main collector journey (register → log in → add a model → see the collection with market prices → see the portfolio value), started with one `docker compose up` command, with a GitHub Actions CI pipeline and at least 50% unit-test coverage.

### 2.1 Scope

Approved by the Product Owner (Elif) on 2026-12-01.

| Scope | User stories | Story points |
|---|---|---|
| MVP (must) | US-01 Registration (#4), US-06 Login (#21), US-02 Add item (#5), US-07 Remove item (#22), US-10 Edit item (#107), US-08 Market price tracking (#23), US-03 Portfolio (#6) | 27 |
| If time allows | US-04 Social discovery (#7) | 5 |
| Final release | US-05 Direct messaging (#8), US-09 Offers (#24) | 16 |

### 2.2 Timeline

| Phase | Dates | Work |
|---|---|---|
| Phase 0: shared skeleton | 30 Nov – 2 Dec | Backend and frontend skeletons, database schema, Docker Compose, CI pipeline, test infrastructure |
| Wave 1 | 3 – 6 Dec | Registration, login, add item, price provider |
| Wave 2 | 6 – 10 Dec | Remove item, edit item, daily price job, portfolio |
| Feature freeze | 12 Dec 23:59 | After this, only bug fixes |
| Release | 13 Dec | `v0.3.0-sprint3`, merged into `main` with a merge commit |
| Submission | 14 Dec | Submission document and upload |

### 2.3 Tasks

| Task | Owner | Issue / PR |
|---|---|---|
| Backend skeleton and the `core` module | Berke | #141/#148 |
| Database schema migration and catalogue seed | Berke | #142/#149 |
| Frontend skeleton | Ata | #143 |
| Docker Compose and Dockerfiles | Çağrı | #144 |
| CI pipeline (tests, coverage, frontend build, Docker smoke test) | Çağrı | #145 |
| Backend test infrastructure | Kemal | #146 |
| Sprint 3 process records | Feyza | #147 (this document) |
| US-01 Registration: endpoint, page | Berke | #52, #53 |
| US-06 Login: endpoints, page | Çağrı | #57, #59 |
| US-02 Add item: endpoints, form | Ata | #74, #75 |
| US-07 Remove item: endpoint, remove action | Feyza | #60, #67 |
| US-10 Edit item: endpoint, edit screen | Berke | #150, #151 |
| US-08 Market prices: price provider, daily price job and price history | Berke | #54, #55 |
| US-03 Portfolio: endpoints, dashboard | Elif | #70, #71 |
| API tests for the acceptance criteria of US-01, US-06, US-02, US-07, US-08, US-03, US-10 | Kemal | #77, #79, #80, #81, #82, #83, #152 |
| MVP scope and Product Owner acceptance | Elif | – |
| Individual contributions and Sprint 3 submission | Berke | – |

### 2.4 Decisions taken during planning

- The MVP covers the stories of priority 1 to 3; US-04 is added only if Wave 2 finishes on time, and US-05 and US-09 move to the final release.
- The rules that need pending offers (BR-05, BR-18) are still checked in the code and tested; until offers exist, the check always finds no pending offer.
- The CI pipeline fails when the test coverage of the backend is below 50%, from the first day of the sprint.
- The release pull request (`develop` → `main`) is merged only with **Create a merge commit**; the ruleset of `main` allows only merge commits.
- Feature work stops on 12 December at 23:59, so that the last two days are only for bug fixes, the release, and the submission.
- The implementation of US-10 moved from Elif to Berke; Elif keeps the portfolio and the Product Owner acceptance.

## 3 Stand-up Log

Every member posts a written stand-up in the team chat by 21:00. The Scrum Master copies them here. When a member did not post one, the row is completed from that member's GitHub activity on that day (issues, pull requests, reviews, and commits).

| Date | Member | Done | Next | Blockers |
|---|---|---|---|---|
| 2026-11-30 | Berke | Created the Sprint 3 milestone and the Phase 0 issues #141–#147; opened the backend skeleton pull request #148 and the database schema pull request #149 | Start the registration endpoint (#52) after the review of #148 | Waiting for the code owner review of #148 and #149 |
| 2026-12-01 | Berke | Added the 24 MVP issues to the Sprint 3 milestone and moved them to To Do on the board | Rebase #149 onto `develop` after #148 is merged; start the registration endpoint (#52) | Waiting for the code owner review of #148 and #149 |
| 2026-12-01 | Elif | Approved the Sprint 3 MVP scope; opened the US-10 tasks #150, #151, and #152 | Check the story pull requests against the acceptance criteria; start the portfolio endpoints (#70) | None |
| 2026-12-01 | Feyza | Created the Sprint 3 process records | Add the stand-ups every evening | None |

## 4 Impediment Log

| ID | Date | Impediment | Owner | Action | Status |
|---|---|---|---|---|---|
| – | – | No impediments recorded yet | – | – | – |
