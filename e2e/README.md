# End-to-end tests

Playwright tests of the user journeys in a real browser (Chromium), against the system started with Docker Compose.

| Test | Journey |
|---|---|
| `tests/mvp-journey.spec.js` | Register → log in → add a model → collection with market price → edit the item → portfolio |

Every test creates its own user (`user-<timestamp>`), so the tests do not depend on each other or on existing data.

## Run the tests on your computer

You need Docker Desktop and Node.js 22.

1. Start the system from the repository root and wait until http://localhost:8080/api/v1/health answers `{"status":"ok"}`:

   ```
   cp .env.example .env
   docker compose up --build -d
   ```

2. Install the dependencies and the browser, then run the tests:

   ```
   cd e2e
   npm install
   npx playwright install chromium
   npm test
   ```

3. Open the HTML report:

   ```
   npm run report
   ```

The tests use `http://localhost:8080` by default. Set `BASE_URL` to test another address.

## In CI

The `e2e` job in `.github/workflows/ci.yml` starts the system with `docker compose up --build -d`, waits for `GET /api/v1/health`, runs the tests, and uploads the Playwright HTML report (`playwright-report`) and the JUnit file (`e2e-junit-report`) as artifacts. The result is written in the job summary.
