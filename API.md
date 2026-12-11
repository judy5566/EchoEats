# EchoEats — API Reference

**Project:** EchoEats — Dynamic Pricing Food Waste Marketplace  
**Backend:** Python / FastAPI / SQLite  
**Source reviewed:** `backend/main.py` and `src/apiStore.js` in the saved `EchoEats_Fully_Built_App.zip` (14 November 2026). In the submitted repository these should be under `application/`.  
**Verification:** 12/12 isolated HTTP integration tests passed on 11 December 2026.  
**Scope:** All **16 explicitly implemented business/health API routes** in that source. The website root `/`, FastAPI documentation routes, and static assets are explained separately.

> **Version note:** This reference describes the saved application code, not a verified snapshot of GitHub's current `main` branch. If the team made backend changes after 14 November 2026, compare `application/backend/main.py` before considering this documentation final.

## 1. Access and conventions

| Item | Implementation |
|---|---|
| Local base URL | `http://127.0.0.1:8765` |
| API prefix | `/api` |
| Request and response format | JSON, except static images/pages |
| Authentication | `echoeats_session` HTTP-only cookie set by login or signup; browsers send it automatically for same-origin calls |
| Session duration | Expires after 30 minutes of inactivity |
| Roles | `consumer`, `vendor`; protected routes enforce the relevant role |
| Prices | Bahraini dinars (BD), generally stored to three decimal places |
| Times | ISO 8601 date/time strings with a timezone, such as `2026-12-20T18:00:00+03:00` |
| Payments | Demonstration only; **no real payment or refund** |

Start the local application using `start_mac.command` or `start_windows.bat` as appropriate, or install the requirements and run `python run_echoeats.py` inside the application folder. Open the site at `http://127.0.0.1:8765`.

**Interactive API documentation:** The running FastAPI server provides Swagger UI at [`/api/docs`](http://127.0.0.1:8765/api/docs) and a machine-readable OpenAPI specification at [`/api/openapi.json`](http://127.0.0.1:8765/api/openapi.json). These are generated from the FastAPI declarations; this Markdown reference adds the role rules, validations, transitions, and examples not fully specified by the generic `dict` request bodies in the code.

**Authentication workflow:** Call `POST /api/auth/login` (or signup), retain the `echoeats_session` cookie, and include it in subsequent protected requests. There is no bearer-token or API-key endpoint in the reviewed source. For example:

```bash
# Sign in and save the session cookie locally.
curl -s -c echoeats-cookies.txt \
  -H 'Content-Type: application/json' \
  -d '{"email":"consumer@echoeats.test","password":"Demo12345!"}' \
  http://127.0.0.1:8765/api/auth/login

# Reuse the saved cookie to request account-specific data.
curl -s -b echoeats-cookies.txt \
  http://127.0.0.1:8765/api/snapshot
```

Use the demo accounts only in the local educational application. The server sets its cookie with `secure=False` for local HTTP, so HTTPS and a security review would be necessary before any public deployment. Do not commit real passwords or session-cookie files to GitHub.

### Errors and status codes

Successful application responses use HTTP **200** in the reviewed backend, including successful POST operations. Most application errors follow FastAPI's `HTTPException` format:

```json
{"detail": "Not enough portions are available."}
```

| Status | Meaning in EchoEats | Example |
|---|---|---|
| `400` | Invalid input or a violated business rule | Missing or invalid listing fields |
| `401` | Login required or credentials rejected | Accessing a protected route while signed out |
| `403` | Wrong account role or incorrect current password | Consumer attempting to create a listing |
| `404` | Requested resource not found or not owned by this account | Modifying someone else's reservation |
| `409` | Conflicting state or duplicate record | Insufficient stock, expired reservation, duplicate email |
| `422` | FastAPI/Pydantic request validation failed | Missing JSON body or invalid shape for a typed request |
| `429` | Temporary account lockout | Repeated failed login attempts |

The exact error text depends on the endpoint. Status `500` is possible for unexpected server problems; the code does not define a custom public 500 error schema.

## 2. Complete endpoint index

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/api/health` | Public | Confirm the local server is available |
| GET | `/api/session` | Public; optional cookie | Get the signed-in user or `null` |
| POST | `/api/auth/signup` | Public | Create consumer/vendor account and sign in |
| POST | `/api/auth/login` | Public | Authenticate and set session cookie |
| POST | `/api/auth/logout` | Any | End current session and delete cookie |
| POST | `/api/auth/change-password` | Signed-in user | Change password |
| PATCH | `/api/profile` | Signed-in user | Update profile details |
| GET | `/api/snapshot` | Public; role-aware | Return listings, vendor profiles, and own reservations |
| POST | `/api/listings` | Vendor | Create a food listing |
| PUT | `/api/listings/{listing_id}` | Owner vendor | Update an active food listing |
| DELETE | `/api/listings/{listing_id}` | Owner vendor | Deactivate a listing |
| POST | `/api/reservations` | Consumer | Hold portions at their current price for 15 minutes |
| POST | `/api/reservations/{reservation_id}/cancel` | Owner consumer | Cancel eligible pending or confirmed reservation |
| POST | `/api/reservations/{reservation_id}/pay` | Owner consumer | Confirm simulated checkout and issue pickup code |
| POST | `/api/reservations/{reservation_id}/collect` | Owner vendor | Mark a confirmed order as collected |
| POST | `/api/photos` | Vendor | Upload a food photo as a base64 data URI |

All paths above are relative to the local server, without an additional version prefix.

## 3. Health and session

### GET `/api/health`

**Purpose:** Check that the application responds and identify its local database/payment mode.  
**Authentication:** None.  
**Input:** None.  
**Success:** `200 OK`.

```json
{"ok": true, "app": "EchoEats", "database": "SQLite", "payments": "simulated"}
```

**Errors:** Unexpected server problems may produce `500`.

### GET `/api/session`

**Purpose:** Retrieve the current logged-in user's safe public profile.  
**Authentication:** Optional session cookie.  
**Input:** No body or query parameters.  
**Success:** `200 OK`. Returns a profile object when signed in or JSON `null` without a valid session.

Example signed-in response:

```json
{
  "id": "demo-consumer-1",
  "name": "Demo Consumer",
  "email": "consumer@echoeats.test",
  "phone": "+973 3000 0000",
  "role": "consumer",
  "vendor_name": "",
  "address": ""
}
```

**Errors:** No `401` for a missing or expired session; it returns `null` instead.

## 4. Accounts and profile

### POST `/api/auth/signup`

**Purpose:** Create an account and immediately establish a browser session.  
**Authentication:** Public.  
**JSON input:**

| Field | Requirement |
|---|---|
| `name` | Required; 2–90 characters |
| `email` | Required; email-like string, unique ignoring case |
| `password` | Required; at least 8 characters with at least one letter and one number |
| `role` | Required: `consumer` or `vendor` |
| `phone` | Optional, at most 40 characters |
| `vendor_name` | Required for vendors |
| `address` | Required for vendors (pickup address) |

Example vendor registration:

```json
{
  "name": "Sample Vendor",
  "email": "sample.vendor@example.test",
  "password": "Example123!",
  "role": "vendor",
  "phone": "+973 3000 0000",
  "vendor_name": "Sample Bakery",
  "address": "Manama, Bahrain"
}
```

**Success:** `200 OK`; returns `{"session": <public user object>}` and sets the `echoeats_session` cookie.  
**Errors:** `400` invalid email/password/name/role or missing vendor details; `409` email already registered; `422` invalid request body.

### POST `/api/auth/login`

**Purpose:** Authenticate an existing account.  
**Authentication:** Public.  
**JSON input:** `email` and `password` (both strings).

```json
{"email": "consumer@echoeats.test", "password": "Demo12345!"}
```

**Success:** `200 OK`; `{"session": <public user object>}` and a session cookie.  
**Errors:** `401` incorrect email/password; `429` account temporarily locked (five failed attempts cause a 15-minute lock); `422` missing/invalid typed fields.

### POST `/api/auth/logout`

**Purpose:** Delete the current session record and clear its cookie.  
**Authentication:** No active login required.  
**Input:** No meaningful body fields; the frontend sends `{}`.  
**Success:** `200 OK`, `{"ok": true}`.  
**Errors:** Unexpected server errors only.

### POST `/api/auth/change-password`

**Purpose:** Change the password of the signed-in account.  
**Authentication:** Any signed-in consumer or vendor.  
**JSON input:**

```json
{"current_password": "Demo12345!", "new_password": "NewExample123!"}
```

The new password must contain at least 8 characters, one letter, and one number.  
**Success:** `200 OK`, `{"ok": true}`.  
**Errors:** `400` new password does not meet rules; `401` missing/expired session; `403` current password incorrect; `422` missing/invalid body.

### PATCH `/api/profile`

**Purpose:** Update the signed-in user's profile.  
**Authentication:** Any signed-in consumer or vendor.  
**JSON input:** Any subset of `name`, `phone`, `vendor_name`, `address`. Unspecified fields keep their existing values. Vendors must retain nonempty business name and address.

```json
{"name": "Updated Name", "phone": "+973 3000 0000"}
```

**Success:** `200 OK`, updated public user object (`id`, `name`, `email`, `phone`, `role`, `vendor_name`, `address`).  
**Errors:** `400` required profile details missing; `401` not signed in; `422` invalid request body.

## 5. Listings, snapshots, and pricing

### GET `/api/snapshot`

**Purpose:** Fetch the page's shared data in one request. The backend also checks expired holds and updates eligible listing prices before returning data.  
**Authentication:** Optional; behavior depends on account role.  
**Input:** None.  
**Success:** `200 OK` with these three arrays:

```json
{
  "profiles": [],
  "listings": [],
  "reservations": []
}
```

The example above shows the **response structure**, not a claim that a normally initialized demo database has empty lists.

- `profiles`: vendor details (`id`, `name`, `role`, `vendor_name`, `address`).
- `listings`: active food listings for visitors/consumers; for a logged-in vendor, active listings **plus their own inactive listings**. Listing fields include `id`, `vendor_id`, `name`, `category`, `quantity`, `current_price`, `initial_price`, `min_price`, `pickup_deadline`, `pricing_curve`, `active`, and other stored details.
- `reservations`: empty for visitors; the signed-in consumer's own reservations or signed-in vendor's customer reservations. Fields include order status, quantity, locked price, timestamps, and pickup code when issued.

**Errors:** Unexpected server/database failures may produce `500`.

### Listing request fields (used by POST and PUT)

Both create and update use the **same complete listing form**. The PUT route does not support partial edits.

| Field | Requirement |
|---|---|
| `name` | Required, 1–110 characters |
| `category` | Required: `Bakery`, `Meals`, `Desserts`, `Drinks`, or `Snacks` |
| `quantity` | Required whole-number portion count, 0–9999 |
| `original_price` | Required positive BD amount, max 10000 |
| `initial_price` | Required starting amount; `original_price >= initial_price` |
| `min_price` | Required; `0 < min_price < initial_price` |
| `pickup_deadline` | Required future ISO 8601 date-time |
| `expires_at` | Required ISO 8601 date-time at or after pickup deadline |
| `pricing_curve` | Optional: `linear` (default), `exponential`, `stepped` |
| `description` | Optional, at most 1500 characters |
| `dietary` | Optional, at most 120 characters |
| `emoji` | Optional food emoji/string |
| `image_url` | Optional path to an uploaded food image |

Example complete form:

```json
{
  "name": "Surplus Pastry Box",
  "category": "Bakery",
  "description": "Assorted pastries ready for collection.",
  "dietary": "Vegetarian",
  "emoji": "🥐",
  "image_url": "",
  "quantity": 6,
  "original_price": 4.500,
  "initial_price": 3.000,
  "min_price": 1.500,
  "pickup_deadline": "2027-01-10T18:00:00+03:00",
  "expires_at": "2027-01-10T20:00:00+03:00",
  "pricing_curve": "linear"
}
```

*Dates are examples only. Use dates later than the actual execution time when making a request.*

**Pricing logic:** There is **no separate pricing API endpoint**. The backend recalculates the price from time remaining, demand count, the selected curve, and vendor-defined minimum/starting values. Changes appear in later `GET /api/snapshot` responses. The price locked at reservation time remains fixed for that reservation even if listing prices change.

### POST `/api/listings`

**Purpose:** Create a vendor food listing.  
**Authentication:** Vendor only.  
**JSON input:** Complete listing form above.  
**Success:** `200 OK`, e.g. `{"id": "<new-listing-uuid>"}`.  
**Errors:** `400` invalid price/order of dates/category/quantity/curve; `401` signed out; `403` consumer account; `422` invalid request body.

### PUT `/api/listings/{listing_id}`

**Purpose:** Replace the editable fields of an **active listing owned by this vendor**.  
**Authentication:** Owner vendor only.  
**Path parameter:** `listing_id` (string identifier).  
**JSON input:** Complete listing form above, even if only one value is changed.  
**Success:** `200 OK`, `{"ok": true}`.  
**Errors:** `400` invalid form; `401` signed out; `403` wrong role; `404` listing missing or owned by another vendor; `409` listing deactivated; `422` malformed body.

### DELETE `/api/listings/{listing_id}`

**Purpose:** Deactivate a listing; this is a **soft delete**, not removal of its record.  
**Authentication:** Owner vendor only.  
**Path parameter:** `listing_id`.  
**Input:** No body.  
**Success:** `200 OK`, `{"ok": true}`.  
**Errors:** `401` signed out; `403` wrong role; `404` listing not found or not owned by user.

## 6. Reservations, checkout, and collection

### Reservation lifecycle

`pending` → `confirmed` → `collected`, with alternative `pending` → `expired`, or eligible `pending` / `confirmed` → `cancelled` transitions. The backend enforces these changes. A reservation holds its **quantity and `locked_unit_price` for 15 minutes**. SQLite `BEGIN IMMEDIATE` write transactions prevent two simultaneous consumers from reserving the same last portion. Unpaid expiry restores stock only if its food listing is still active and within the pickup/expiration deadlines.

**Important:** `POST .../pay` **simulates payment only**; it does not collect bank-card details or transfer money. Vendor collection checks an order's server-side status; the application displays the pickup code to the vendor and consumer, but the collection endpoint **does not accept a pickup-code input field**.

### POST `/api/reservations`

**Purpose:** Reserve available food and lock its current unit price for 15 minutes.  
**Authentication:** Consumer only.  
**JSON input:**

```json
{"listing_id": "food-1", "quantity": 1}
```

**Success:** `200 OK`, returns a full reservation object. Example with illustrative values:

```json
{
  "id": "<reservation-id>",
  "listing_id": "food-1",
  "vendor_id": "demo-vendor-1",
  "consumer_id": "demo-consumer-1",
  "consumer_name": "Demo Consumer",
  "quantity": 1,
  "locked_unit_price": 3.000,
  "status": "pending",
  "created_at": "2026-12-11T18:00:00.000+00:00",
  "expires_at": "2026-12-11T18:15:00.000+00:00",
  "paid_at": null,
  "collected_at": null,
  "refunded_at": null,
  "pickup_code": null
}
```

The displayed price and timestamps depend on when the request is made.  
**Errors:** `400` missing/invalid quantity; `401` signed out; `403` vendor account; `409` inactive/expired food or insufficient stock; `422` malformed body.

### POST `/api/reservations/{reservation_id}/cancel`

**Purpose:** Cancel the consumer's pending hold or an eligible confirmed order. Pending holds release eligible stock; confirmed cancellations record a **simulated refund** and release eligible stock. A confirmed order cannot be cancelled after the pickup deadline.  
**Authentication:** Owner consumer only.  
**Path parameter:** `reservation_id`.  
**Input:** No required fields; the frontend sends `{}`.  
**Success:** `200 OK`, `{"ok": true, "demo_refund": false}` for a pending hold, or `{"ok": true, "demo_refund": true}` for an eligible confirmed order.  
**Errors:** `401` signed out; `403` wrong role; `404` reservation missing/not owned; `409` expired, collected, already cancelled, or past the confirmed-order cancellation deadline.

### POST `/api/reservations/{reservation_id}/pay`

**Purpose:** Simulate payment for a pending, unexpired reservation and generate a pickup code.  
**Authentication:** Owner consumer only.  
**Path parameter:** `reservation_id`.  
**Input:** No card/payment fields; the frontend sends `{}`.  
**Success:** `200 OK`, returns the full updated reservation record with `status: "confirmed"`, `paid_at`, and a pickup code such as `EE-12AB34CD`.  
**Errors:** `401` signed out; `403` wrong role; `404` reservation missing/not owned; `409` expired, already confirmed/paid, or otherwise no longer pending.

### POST `/api/reservations/{reservation_id}/collect`

**Purpose:** Let the listing's vendor mark a confirmed customer order as collected.  
**Authentication:** Owner vendor only.  
**Path parameter:** `reservation_id`.  
**Input:** No pickup-code field; the vendor compares the code visually in the interface.  
**Success:** `200 OK`, `{"ok": true}`; database status becomes `collected` and `collected_at` is saved.  
**Errors:** `401` signed out; `403` wrong role; `404` reservation missing/not owned; `409` order is not currently confirmed.

## 7. Photo uploads

### POST `/api/photos`

**Purpose:** Upload a food listing photo to the local server.  
**Authentication:** Vendor only.  
**Content type:** `application/json`, **not** `multipart/form-data`.  
**JSON input:** `data`, a base64-encoded **data URI**, for example a string beginning `data:image/png;base64,` followed by the encoded image bytes.

```json
{"data": "data:image/png;base64,<base64-encoded-image>"}
```

Supported formats: PNG, JPEG, WebP. The server checks the data-URI prefix, base64 decoding, the basic file signature, and a maximum decoded file size of **2 MiB**.  
**Success:** `200 OK`, e.g. `{"url": "/uploads/<generated-filename>.png"}`. The returned path can be used in a listing's `image_url`.  
**Errors:** `400` unsupported format, invalid base64, invalid file signature, or oversized photo; `401` signed out; `403` consumer account; `422` malformed body.

## 8. Non-business routes and browser-only functionality

| Path or feature | Meaning |
|---|---|
| `GET /` | Serves `index.html` (website homepage); **not a business API endpoint** |
| `GET /api/docs` | FastAPI-generated Swagger UI while the server runs |
| `GET /api/openapi.json` | FastAPI-generated OpenAPI JSON |
| `/uploads/{filename}` | Serves uploaded food images from local storage |
| `/assets/...`, `/src/...` | Serves CSS and browser JavaScript, not JSON API methods |
| Vendor preparation checklist | Saved in browser `localStorage`; **no backend `/api/tasks` route exists** in the reviewed application |
| Consumer search and filters | Primarily carried out in the browser using data from `/api/snapshot`; no separate `/api/search` route exists |
| Dynamic pricing | Calculated inside the backend; no `/api/pricing` route exists |

## 9. Developer maintenance and verification

- **Source of truth:** Check `backend/main.py` for endpoint decorators, role authorization, validation and response shapes. Check `src/apiStore.js` for the exact requests made by the frontend.
- **Input validation:** Several endpoints use generic `dict` request bodies, so OpenAPI alone does not describe every field. Update this Markdown table whenever those validators or business rules change.
- **Errors:** Keep meaningful error messages and HTTP codes consistent with the actual `fail(...)` calls.
- **Tests:** From the application directory, run `python tests/full_workflow.py`. The included tests use their own temporary SQLite database and cover authentication, creation of a food listing, concurrency, reservation timeouts, checkout, pickup, cancellation, and photos.
- **Privacy and security:** Never publish session cookies, real customer credentials, or application database files. The checked application is a local educational prototype, not a production payment service.

**Reference implementation:** `backend/main.py`, `src/apiStore.js`, `run_echoeats.py`, and `tests/full_workflow.py` (inside the submitted `application/` folder, subject to confirmation that the GitHub version matches the saved source).
