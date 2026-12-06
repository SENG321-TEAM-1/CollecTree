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
| 2026-12-01 | Ata | Opened and merged the frontend skeleton (#156); reviewed #148, #149, #153, #154, #155, #158, and #159; opened the add item form pull request (#160) | Implement the add item endpoints (#74) after the backend skeleton is merged | Waiting for the backend skeleton (#148) |
| 2026-12-01 | Kemal | Approved the backend skeleton (#148); opened the test infrastructure branch | Set up the test infrastructure (#146) | None |
| 2026-12-01 | Berke | Opened the registration endpoint (#153), the price provider (#154), and the daily price job (#155); opened and merged the registration page (#158) and the edit item screen (#159); reviewed the frontend skeleton (#156) and the process records (#157) | Merge the backend skeleton (#148) and rebase the stacked pull requests onto `develop` | Waiting for the code owner review of #148 |
| 2026-12-01 | Çağrı | No stand-up posted and no activity on GitHub | – | – |
| 2026-12-02 | Çağrı | No stand-up posted and no activity on GitHub | – | – |
| 2026-12-03 | Berke | Merged the backend skeleton (#148); rebased the database schema (#149) and the stacked pull requests onto `develop`; opened the portfolio history chart (#161); approved the add item form (#160) | Merge #149 after the code owner review; move #153, #154, and #155 onto `develop` | Waiting for the review of #149 |
| 2026-12-03 | Ata | Merged the add item form (#160); approved #149 again after the rebase and approved #161; opened the catalogue search and add item endpoints (#162) | Apply the review of #162 | #162 waits for #149 |
| 2026-12-03 | Feyza | Opened the stand-ups of 1 and 2 December (#163) | Add the stand-ups every evening | None |
| 2026-12-03 | Elif | No activity on GitHub | Build the portfolio dashboard (#71); check #162 against the acceptance criteria of US-02 | None |
| 2026-12-03 | Kemal | No activity on GitHub | Review the database tests of #149; add the test fixtures (#146) | None |
| 2026-12-03 | Çağrı | No activity on GitHub | Push the CI pipeline (#145) and the Docker Compose setup (#144) | – |
| 2026-12-04 | Berke | Rebased the portfolio history chart (#161) onto `develop`; reviewed and approved the Docker Compose setup (#164), the CI pipeline (#165), the login page (#166), and the stand-ups (#163); asked for one fix in #162 | Merge #149 after the code owner review | Waiting for the review of #149 |
| 2026-12-04 | Ata | Approved #161 again after the rebase | Fix the purchase date check of #162 | None |
| 2026-12-04 | Elif | Checked the add item endpoints (#162) against the acceptance criteria of US-02 and corrected the price rule of #5 | Build the portfolio dashboard (#71) | Waiting for #161 |
| 2026-12-04 | Feyza | Merged the stand-ups of 1 and 2 December (#163) | Add the stand-ups every evening | None |
| 2026-12-04 | Kemal | No activity on GitHub | Review the database tests of #149 | None |
| 2026-12-04 | Çağrı | Opened and merged the Docker Compose setup (#164) and the CI pipeline (#165); made the CI checks required on `develop` and `main`; opened the login page (#166) | Implement the login endpoints (#57) after #149, #153, and #162 are merged | None |
| 2026-12-05 | Kemal | Approved the database tests and the seed tests (#149) | Review the tests of #153, #154, and #167; add the test fixtures (#146) | None |
| 2026-12-05 | Berke | No activity on GitHub | Merge #149 and #161; move #153, #154, #155, and #162 onto `develop` | None |
| 2026-12-05 | Elif | No activity on GitHub | Build the portfolio dashboard (#71) | None |
| 2026-12-05 | Feyza | No activity on GitHub | Add the stand-ups of 3 to 5 December | None |
| 2026-12-05 | Ata | No activity on GitHub | Fix the purchase date check of #162 | None |
| 2026-12-05 | Çağrı | No activity on GitHub | Merge the login page (#166) | None |

## 4 Impediment Log

| ID | Date | Impediment | Owner | Action | Status |
|---|---|---|---|---|---|
| I-1 | 2026-12-03 | The Docker Compose setup (#144) and the CI pipeline (#145), planned for 2 December, have not started on GitHub; every pull request depends on the CI pipeline | Çağrı | Berke asked Çağrı to push both branches on 3 December; both were merged on 4 December (#164, #165) and the CI checks became required on `develop` and `main` | Closed |
| I-2 | 2026-12-04 | The database schema (#149) waited for the review of the backend tests from 3 December; #153, #154, #155, and #162 depended on it | Kemal | Berke asked Kemal to review #149 on 4 December; Kemal approved it on 5 December and #149 was merged on 6 December | Closed |
