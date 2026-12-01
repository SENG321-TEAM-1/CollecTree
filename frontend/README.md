# CollecTree Frontend

React 18 + Vite + React Router web application for CollecTree (ADR-001).

## Running locally

Requirements: Node.js 20+ and npm 10+.

```bash
cd frontend
npm ci
npm run dev
```

The development server starts on `http://localhost:5173`. Requests to `/api/*` are proxied to `http://localhost:8000` (see `vite.config.js`).

### Mock mode vs. live backend

Mock data (`src/api/mockData.js`) is enabled **only during `npm run dev`** (unless `VITE_USE_MOCKS=false`), so every screen can be developed and reviewed before all backend endpoints are merged. Production builds (`npm run build`) always call the live `/api/v1` backend.

To call the live backend (`http://localhost:8000/api/v1`) during local development:

```bash
VITE_USE_MOCKS=false npm run dev
```

### Build and lint

```bash
npm run lint
npm run build
```

Production static assets are written to `frontend/dist/`.

## Project layout

```text
frontend/
├── index.html
├── vite.config.js          # Dev proxy (/api -> http://localhost:8000) and dist/ output
├── eslint.config.js        # ESLint 9 flat config for React 18
└── src/
    ├── App.jsx             # Router wiring all 12 screens
    ├── main.jsx            # React 18 entrypoint
    ├── styles.css          # Base design tokens and layout styles
    ├── api/
    │   ├── client.js       # /api/v1 fetch wrapper (JWT Bearer header + operation helpers)
    │   ├── errors.js       # RFC 7807 Problem -> ApiError with user-facing messages
    │   └── mockData.js     # Sample payloads matching api/openapi.yaml
    ├── auth/
    │   ├── authContext.js  # AuthContext and useAuth() hook
    │   ├── AuthProvider.jsx# Session state, localStorage JWT persistence, login/register/logout
    │   └── ProtectedRoute.jsx # Redirects unauthenticated visitors to /login
    ├── components/
    │   ├── Layout.jsx      # Shared top navigation bar and page container
    │   └── PageShell.jsx   # Standard page header and OpenAPI operation badges
    └── pages/              # One page component per screen in docs/design/screens/
```

## Routes (12 screens)

| # | Screen | Route | Auth | OpenAPI operations |
|---|---|---|---|---|
| 1 | Login | `/login` | Public | `login` |
| 2 | Register | `/register` | Public | `register` |
| 3 | My Collection | `/collection` | Protected | `listUserItems` |
| 4 | Add Item | `/collection/new` | Protected | `searchModels`, `addItem` |
| 5 | Edit Item | `/items/:itemId/edit` | Protected | `updateItem`, `deleteItem` |
| 6 | Portfolio Dashboard | `/portfolio` | Protected | `getMyPortfolio`, `getMyPortfolioHistory` |
| 7 | Model Price History | `/models/:modelId/prices` | Public | `getPriceHistory` |
| 8 | Public Profile & Collection | `/users/:username` | Public | `getUserProfile`, `listUserItems` |
| 9 | Make Offer | `/items/:itemId/offer` | Protected | `createOffer` |
| 10 | My Offers | `/offers` | Protected | `listMyOffers`, `updateOfferStatus` |
| 11 | Conversations List | `/messages` | Protected | `listConversations`, `startConversation` |
| 12 | Conversation | `/messages/:conversationId` | Protected | `listMessages`, `sendMessage` |

## Adding a new page

1. Create `src/pages/<ScreenName>Page.jsx` and wrap its content in `<PageShell>`.
2. Add any new `/api/v1` helper to `src/api/client.js` (and matching sample data to `src/api/mockData.js` if needed).
3. Display API errors with `getErrorMessage(err)` from `src/api/errors.js`, which reads the `detail` field of RFC 7807 `Problem` responses and falls back to the shared messages in `docs/design/user-flows.md`.
4. Register the route in `src/App.jsx` inside `<Route element={<Layout />}>`. Wrap private routes in `<ProtectedRoute>`.
5. If the page should appear in the top navigation bar, add an entry to `NAV_ITEMS` in `src/components/Layout.jsx`.
6. Run `npm run lint` and `npm run build` before opening a PR.
