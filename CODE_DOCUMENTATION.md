# EchoEats — Code Documentation and Maintainer Notes

**Project:** EchoEats — Dynamic Pricing Food Waste Marketplace  
**Source:** `application/` in the [EchoEats repository](https://github.com/nak414/EchoEats)  
**Review basis:** The saved full-stack source package, `EchoEats_Fully_Built_App.zip`, created November 14, 2026. Confirm exact correspondence with the final GitHub branch if the code changed afterward.

## 1. Source structure and responsibilities

| Source file | Responsibility |
| --- | --- |
| `application/run_echoeats.py` | Starts the FastAPI web server at `http://127.0.0.1:8765`. |
| `application/backend/main.py` | SQLite schema, authentication, API routes, dynamic pricing, reservations, inventory, checkout and image uploads. |
| `application/src/app.js` | Renders the consumer and vendor pages and handles interface actions, filters, vendor tasks and browser state. |
| `application/src/apiStore.js` | Sends authenticated JSON requests from the browser to `/api/...`, normalizes errors and uploads food images. |
| `application/src/pricing.js` | Client-side price helpers, listing validation, availability checks and countdown formatting. The **backend remains authoritative** for persisted listing prices. |
| `application/assets/styles.css` | Responsive presentation and interface styling. |
| `application/tests/full_workflow.py` | HTTP workflow tests using a separate local test database. |
| `application/tests/ui-server-smoke.mjs` | Frontend/server smoke checks. |

The saved source is a Python **FastAPI** application using **SQLite**, with JavaScript modules for the browser interface. It follows the separation of user interface, API handling and persistence responsibilities, but does not place every design responsibility in a separate backend module.

## 2. Documentation conventions

- Add a **Python docstring** to functions with important business rules. Explain the purpose, key inputs, returned data, errors, and database changes when applicable.
- Use **JSDoc** for JavaScript functions whose behavior or inputs are not obvious.
- Document **why** a decision exists (for example, preventing overselling), rather than commenting on every obvious statement.
- Use consistent names matching the interface: *Pending*, *Confirmed*, *Expired*, *Cancelled* and *Collected*; *15-minute hold*; *demo payment*.
- Keep examples free of real customer data, secrets and live payment credentials.
- Review documentation whenever code changes; a document describing a proposed architecture does not prove that a pattern was implemented.

## 3. Source-backed examples of important logic

| Function in `backend/main.py` | What future developers need to know |
| --- | --- |
| `connection(write=False)` | Opens transactions; write operations call `BEGIN IMMEDIATE`, helping prevent simultaneous changes from overselling the same stock. Commits or rolls back appropriately. |
| `price(food, at=None)` | Calculates time- and demand-based discounts with linear, exponential and stepped curves. The result is clamped by the vendor minimum and current/starting price. |
| `settle(db)` | Marks pending reservations expired, restores eligible stock and updates prices. |
| `validate_listing(payload)` | Checks whole-number quantities, price ordering, dates and supported pricing curves. |
| `reserve(request, payload)` | Validates an eligible listing and consumer quantity in a write transaction, deducts stock, locks the current unit price and creates a 15-minute Pending reservation. |
| `cancel_reservation(...)` | Cancels an eligible reservation, restores stock when the listing is still eligible, and records a simulated refund for confirmed orders. |
| `demo_pay(...)` | Rejects an expired/non-pending hold, marks the order Confirmed and generates a pickup code. No money is charged. |
| `collect(...)` | Checks the vendor's ownership and Confirmed status before changing the order to Collected. |

**Frontend examples:** `src/apiStore.js` defines `apiStore.reserve`, `apiStore.payReservation` and `apiStore.collectReservation`, which call the corresponding backend routes. In `src/app.js`, vendor preparation tasks are saved separately in browser `localStorage`, not in the shared SQLite database.

### Example: concurrency and stock protection

The source has an existing comment explaining why a write transaction is needed before stock is reduced:

```python
# BEGIN IMMEDIATE locks writes so two consumers cannot oversell the same stock.
```

This is an appropriate comment because it explains the reason for a database operation. The surrounding `reserve()` function should also have a docstring describing the quantity checks, stock decrement, locked price, reservation status and expiry.

### Example: pricing calculations

The `price()` function uses `pricing_curve` to choose linear, exponential or stepped progress and a demand factor based on reserved portions. Its final result honors the listing's minimum price and does not increase the previous price. A useful docstring explains these *business rules*, rather than repeating individual arithmetic statements.

## 4. Review findings and improvements

The saved Python backend has a module-level description and several useful comments, especially around write transactions and scheduled expiry. **Its important functions did not yet contain Python docstrings when reviewed.** The JavaScript helpers had limited inline explanations. Therefore, source-code documentation needed improvement beyond the maintainer guide alone.

A separate **documentation-only patch** has been prepared with docstrings for 12 important Python functions and JSDoc for the two main functions in `src/pricing.js`. It preserves the executable Python syntax tree and passes Python compilation. The patch must be compared against the current GitHub source before applying it; the saved package is dated November 14, 2026, and newer source changes must not be overwritten.

## 5. Maintaining accuracy

1. Read the current function in `application/`, not only the architecture diagrams.
2. Update comments beside the function and explain important side effects, validation rules and limitations.
3. Keep this guide and the user guide consistent with the actual interface and backend.
4. Run syntax and applicable application tests after changing documentation.
5. If a future feature changes the API, update the API reference as well.

## 6. Related documentation

- [README — project overview and setup](README.md)
- [User Guide — consumer and vendor workflows](User_Guide.md)
- [Requirements](Requirement/)
- [Architecture and UML diagrams](architecture/)
