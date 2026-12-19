# UML Diagrams

| Field | Value |
|---|---|
| Project | CollecTree |
| Course | BM 321 / SENG 321 Software Engineering — Sprint 2, updated for the final release |
| Version | 1.0.0 |
| Owner (Accountable) | Berke Akman — Lead Software Architect |
| Consulted | Ata Eren Atlı (Implementation), Kemal Yusuf Ateşer (QA) |
| Informed | Elif Zahide Arat (Product Owner), Feyza Sayar (Scrum Master), Çağrı Baynal (DevOps) |
| Sources | [C4 model](c4-model.md), [domain model](domain-model.md), [`api/openapi.yaml`](../../api/openapi.yaml), [ADR-001](../adr/ADR-001-architecture-style-and-technology-stack.md) |

This document holds the UML behaviour diagrams of CollecTree. The structural UML diagrams are in the [domain model](domain-model.md): the class diagram (section 1), the database schema (section 2), and the offer state diagram (section 3.1).

| Diagram | Type | Section |
|---|---|---|
| Log in and call a protected endpoint | Sequence | 1 |
| Add an item to the collection | Sequence | 2 |
| Daily price job | Sequence | 3 |
| Accept an offer | Sequence | 4 |
| Start a conversation and send a message | Sequence | 5 |

**Participants** follow the C4 model, Level 3: the Web App container, the router (HTTP layer) and service (business rules) of each backend module, and the database. `BR-xx` refers to the business rules in the [domain model](domain-model.md#3-business-rules).

---

## 0 Conventions for every request

These rules apply to every flow below and are not repeated in each diagram.

| Topic | Rule |
|---|---|
| Transaction | Each HTTP request uses one database session, and all its changes are saved in one transaction. The service commits it, or the session dependency (`get_db`) does when the router returns successfully. Any error rolls it back. |
| Errors | Every error is returned as `application/problem+json` with the `Problem` schema from `api/openapi.yaml` (`title`, `status`, `code`, `detail`). |
| Validation errors | FastAPI returns `422` for invalid request bodies by default. The contract uses `400`. A handler in `core` converts every validation error into `400` with the code `VALIDATION_ERROR`. |
| Authentication | Protected endpoints use one FastAPI dependency, `get_current_user` in `auth`. It returns `401` before the router code runs if the token is missing, invalid, or expired. |
| Lock order | When a request locks rows, it always locks **collection items first, in ascending id order, and offers after them**. All flows that change items or offers follow this order, so two requests can never wait for each other forever (deadlock). |

---

## 1 Log in and call a protected endpoint

```mermaid
sequenceDiagram
    autonumber
    actor C as Collector
    participant W as Web App
    participant AR as auth router
    participant AS as auth service
    participant DB as Database

    C->>W: Enter email and password, press "Log in"
    W->>AR: POST /api/v1/auth/login {email, password}
    AR->>AS: authenticate(email, password)
    AS->>DB: SELECT user WHERE lower(email) = lower(:email)
    DB-->>AS: user or nothing
    alt user not found or bcrypt check fails
        AS-->>AR: InvalidCredentials
        AR-->>W: 401 Problem (INVALID_CREDENTIALS)
        W-->>C: "Email or password is incorrect."
    else credentials are correct
        AS-->>AR: user
        AR->>AR: create JWT (sub = user id, exp = now + JWT_EXPIRE_MINUTES), sign with JWT_SECRET
        AR-->>W: 200 {accessToken}
        W->>W: keep the token in local storage
        W-->>C: Open "My collection"
    end

    Note over W,AR: Every later request sends the token

    W->>AR: GET /api/v1/auth/me (Authorization: Bearer token)
    AR->>AS: get_current_user(token)
    AS->>AS: verify signature and expiry
    alt token missing, invalid, or expired
        AS-->>AR: Unauthorized
        AR-->>W: 401 Problem (UNAUTHORIZED)
        W-->>C: Go to "Log in"
    else token is valid
        AS->>DB: SELECT user WHERE id = :sub
        DB-->>AS: user
        AS-->>AR: current user
        AR-->>W: 200 User
    end
```

**Design notes**
- An unknown email and a wrong password return the **same** `401` and message, so an attacker cannot find out which emails are registered. An unknown email still checks a bcrypt hash, so the response time does not show it either.
- Passwords are compared with bcrypt; the plain password is never stored or logged (NFR-SEC-01).
- The token only carries the user id and the expiry time. No personal data is put into the token, because anyone holding it can read it.

---

## 2 Add an item to the collection

```mermaid
sequenceDiagram
    autonumber
    actor C as Collector
    participant W as Web App
    participant CR as collection router
    participant AU as auth (get_current_user)
    participant CS as collection service
    participant CA as catalog service
    participant PS as pricing service
    participant DB as Database

    C->>W: Choose a model, enter price and date, press "Add"
    W->>CR: POST /api/v1/items {modelId, purchasePrice, purchaseDate, openForTrade}
    CR->>AU: get_current_user(token)
    AU-->>CR: current user (or 401)
    CR->>CR: validate body against NewCollectionItem
    alt body is invalid (missing field, negative price, bad date)
        CR-->>W: 400 Problem (VALIDATION_ERROR)
        W-->>C: Show the error under the field
    else body is valid
        CR->>CS: add_item(user, data)
        CS->>CA: get_model(modelId)
        CA->>DB: SELECT diecast_model WHERE id = :modelId
        DB-->>CA: model or nothing
        alt model does not exist
            CA-->>CS: ModelNotFound
            CS-->>CR: ModelNotFound
            CR-->>W: 404 Problem (MODEL_NOT_FOUND)
        else model exists
            CA-->>CS: model
            CS->>DB: INSERT collection_item (owner_id, model_id, price, date, open_for_trade, added_at)
            DB-->>CS: new item id
            CS-->>CR: item
            CR->>PS: current_price(modelId)
            PS->>DB: SELECT newest price_snapshot WHERE model_id = :modelId
            DB-->>PS: price or nothing
            PS-->>CR: currentPrice or null
            CR-->>W: 201 CollectionItem (with model and currentPrice)
            W-->>C: "Item added", back to "My collection"
        end
    end
```

**Design notes**
- `collection` checks the model through the `catalog` service and never reads the `diecast_models` table itself (C4 model, dependency rule 1).
- The router, not the `collection` service, adds `currentPrice` from `pricing`. `collection` is lower than `pricing` in the dependency order, so its service may not call `pricing` (dependency rules 2 and 3).
- The response is for the owner, so it contains the purchase price and date. The same item listed for another user leaves them out (BR-02).

---

## 3 Daily price job

```mermaid
sequenceDiagram
    autonumber
    participant SCH as APScheduler
    participant JOB as PriceJob (pricing)
    participant RP as TcmbRateProvider
    participant TC as TCMB
    participant CA as catalog service
    participant PP as PriceProvider (EbayPriceProvider)
    participant EB as eBay Browse API
    participant DB as Database

    SCH->>JOB: run() every day at 16:00 Europe/Istanbul, after TCMB publishes the rate
    JOB->>RP: latest()
    RP->>TC: GET /kurlar/today.xml
    alt TCMB answers
        TC-->>RP: XML with USD ForexSelling and its date
        RP-->>JOB: rate and the day it was published
        Note over JOB: is_stale = true when the rate was not published today (weekend, holiday)
    else TCMB not reachable
        TC-->>RP: error
        RP-->>JOB: ProviderError
        JOB->>DB: SELECT newest exchange_rate before today
        DB-->>JOB: last known rate (is_stale = true)
    end
    JOB->>DB: save exchange_rate (rate_date = today, usd_to_try, is_stale)

    JOB->>CA: list_search_keywords()
    CA->>DB: SELECT id, search_keyword FROM diecast_models
    DB-->>CA: models
    CA-->>JOB: ids and keywords

    loop for each model, in its own transaction
        JOB->>PP: quote(search_keyword)
        PP->>PP: reuse the application token, or get a new one when it has expired
        PP->>EB: GET /item_summary/search?q=keyword&category_ids=...&filter=conditionIds:{1000},buyingOptions:{FIXED_PRICE}
        alt eBay answers
            EB-->>PP: item summaries
            PP->>PP: keep listings whose titles match the keyword, drop excluded words (lot, loose, custom, chase, ...)
            PP->>PP: sample_size, median, and spread = p75 / p25 of the remaining USD prices
            alt sample_size >= 5 and spread <= 2.0
                PP-->>JOB: quote (median USD, source = ebay, sample_size)
                JOB->>DB: save price_snapshot (model_id, price_date = today, price_usd, price_try = price_usd x rate, rate_date, source, sample_size)
            else fewer than 5 listings or spread > 2.0
                PP-->>JOB: no price
                JOB->>JOB: keep the last price
            end
        else timeout or error from eBay
            EB-->>PP: error
            PP-->>JOB: ProviderError
            JOB->>JOB: keep the last price, log the error, continue with the next model
        end
    end
    JOB->>JOB: log the summary (updated, kept, failed)
```

**Design notes**
- One request per **model**, not per collection item: a model owned by many users is priced once (US-08).
- The job runs at 16:00 Turkey time because TCMB publishes the rate of the day in the afternoon; a run in the morning would always use the rate of the previous day. The hour is set with `PRICE_JOB_HOUR`.
- Saving updates the row of the day when it exists, and (`model_id`, `price_date`) is unique, so running the job twice on one day does not create duplicate prices (BR-15).
- One failing model never stops the job (NFR-REL-01). A missing rate never stops the job either: the last rate is reused and marked as stale (NFR-REL-02). Only when no rate has ever been stored are USD prices skipped.
- Nothing from eBay is stored except the median and the sample size: no listing, seller, or user data ([domain model](domain-model.md), section 2.2).
- The consistency check turns a mixed result (several releases under one keyword) into a missing price, which the job already handles by keeping the last price (ADR-003, risk R-2).
- With `PRICE_PROVIDER=seed`, `SeedPriceProvider` takes the place of `EbayPriceProvider` and returns the TRY price from the seed file. Tests use seed or fixed prices and a fixed rate, so no test calls eBay or TCMB.

---

## 4 Accept an offer

The most complex flow. It must stay correct when two offers for the same item are accepted at the same moment (NFR-REL-03).

```mermaid
sequenceDiagram
    autonumber
    actor R as Receiver
    participant W as Web App
    participant OR as offers router
    participant AU as auth (get_current_user)
    participant OS as offers service
    participant CS as collection service
    participant DB as Database

    R->>W: Press "Accept" on a received offer
    W->>OR: PATCH /api/v1/offers/{offerId} {status: ACCEPTED}
    OR->>AU: get_current_user(token)
    AU-->>OR: current user (or 401)
    OR->>OS: update_offer_status(user id, offerId, ACCEPTED)

    OS->>DB: SELECT offer and its item ids (no lock yet)
    DB-->>OS: offer or nothing
    alt offer does not exist
        OS-->>OR: OfferNotFound
        OR-->>W: 404 Problem (OFFER_NOT_FOUND)
    else user is not the receiver
        OS-->>OR: Forbidden
        OR-->>W: 403 Problem (FORBIDDEN)
    else user is the receiver
        OS->>CS: lock_items(target and offered item ids)
        CS->>DB: SELECT collection_items WHERE id IN (...) ORDER BY id FOR UPDATE
        Note over CS,DB: A second request for the same items waits here until this transaction ends
        DB-->>CS: locked items
        CS-->>OS: items locked
        OS->>DB: SELECT offer WHERE id = :offerId FOR UPDATE
        DB-->>OS: offer with its current status
        alt status is no longer PENDING (for example cancelled by a parallel acceptance)
            OS-->>OR: OfferNotPending
            OR-->>W: 409 Problem (OFFER_NOT_PENDING)
            W-->>R: "This offer has already been answered."
        else status is PENDING
            OS->>DB: UPDATE offer SET status = ACCEPTED, closed_at = now()
            OS->>DB: UPDATE other PENDING offers with any locked item SET status = CANCELLED
            Note right of OS: BR-16
            OS->>CS: close_for_trade(item ids)
            CS->>DB: UPDATE collection_items SET open_for_trade = false WHERE id IN (...)
            Note right of CS: BR-17
            OS->>DB: COMMIT, which releases all row locks
            OS-->>OR: accepted offer
            OR-->>W: 200 Offer (status ACCEPTED)
            W-->>R: "Offer accepted" and the payment notice (BR-10)
        end
    end
    Note over OR,DB: Every error rolls the transaction back, which also releases the row locks
```

**Design notes**
- **Why items are locked before the offer:** if two requests locked their own offers first and then tried to cancel each other's offers, each would wait for the other forever. Locking the shared items first, in ascending id order, makes the second request wait at step 13 until the first one has finished. It then reads its own offer, finds it `CANCELLED`, and returns `409`.
- The status is read again **after** the locks are taken. The first read (step 6) is only used to find the items and to check the receiver; it can be out of date by the time the locks are granted. The second read therefore replaces the copy that SQLAlchemy keeps in the session (`populate_existing`); without it, two parallel answers both saw `PENDING` (found in the review of #207 and covered by a unit test).
- `offers` changes items only through the `collection` service (`lock_items`, `close_for_trade`), never by writing `collection_items` itself (C4 model, dependency rule 1).
- Rejecting and withdrawing use the same flow without the cancel and close steps. Removing an item (BR-05), closing it for trade (BR-18), and creating an offer lock the same item rows in the same order, so they cannot slip in between.
- Accepting moves no items and no money (BR-10). The web app shows the notice that the users complete the exchange themselves.

---

## 5 Start a conversation and send a message

Two users have at most one conversation (BR-12), also when both start it at the same moment (README risk: duplicate DMs).

```mermaid
sequenceDiagram
    autonumber
    actor C as Collector
    participant W as Web App
    participant MR as messaging router
    participant MS as messaging service
    participant AS as auth service
    participant DB as Database

    C->>W: Press "Send message" on a public profile
    W->>MR: POST /api/v1/conversations {username}
    Note over MR: get_current_user returns 401 without a valid token
    MR->>MS: start_conversation(user, username)
    MS->>AS: get_user_by_username(username)
    AS->>DB: SELECT user WHERE lower(username) = lower(:username)
    DB-->>AS: user or nothing
    AS-->>MS: other user or nothing
    alt user does not exist
        MS-->>MR: UserNotFound
        MR-->>W: 404 Problem (USER_NOT_FOUND)
    else the user's own username
        MS-->>MR: invalid conversation
        MR-->>W: 400 Problem (VALIDATION_ERROR)
    else another collector
        MS->>DB: SELECT conversation of the pair (smaller id, larger id)
        alt conversation exists, or the INSERT breaks the unique pair
            MS-->>MR: ConversationExists
            MR-->>W: 409 Problem (CONVERSATION_EXISTS)
            W->>MR: GET /api/v1/conversations
            MR-->>W: 200, the existing conversation is in the list
        else no conversation yet
            MS->>DB: INSERT conversation (user_a_id, user_b_id), COMMIT
            MS-->>MR: conversation
            MR-->>W: 201 Conversation
        end
        W-->>C: Open the conversation page
    end

    C->>W: Write a message, press "Send"
    W->>MR: POST /api/v1/conversations/{conversationId}/messages {text}
    MR->>MS: send_message(conversationId, sender, text)
    MS->>DB: SELECT conversation WHERE id = :conversationId
    DB-->>MS: conversation or nothing
    alt conversation does not exist
        MR-->>W: 404 Problem (CONVERSATION_NOT_FOUND)
    else sender is not one of the two users (BR-11)
        MR-->>W: 403 Problem (FORBIDDEN)
    else sender takes part in it
        MS->>DB: INSERT message, COMMIT
        MR-->>W: 201 Message
    end

    loop every 10 seconds while the page is open
        W->>MR: GET /api/v1/conversations/{conversationId}/messages
        MR-->>W: 200, messages from oldest to newest
    end
```

**Design notes**
- The pair is always stored with the smaller user id first, and the database keeps it unique. When two requests arrive together, both can find no conversation, but only one `INSERT` succeeds; the other returns `409` like any later request.
- `409` is not an error for the user: the web app opens the existing conversation.
- `messaging` reads usernames only through the `auth` service and never uses `offers` (C4 model, dependency rules 1 and 2).
- New messages appear with a delay of at most about 10 seconds (polling, TD-2).
