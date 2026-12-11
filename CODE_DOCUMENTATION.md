# EchoEats — Code Documentation and Maintainer Notes

**Project:** EchoEats — Dynamic Pricing Food Waste Marketplace  
**Source code:** [`application/`](application/)  
**Project repository:** https://github.com/nak414/EchoEats  
**Audience:** Team members and developers reading or maintaining the application

## 1. Purpose and scope

This guide explains the conventions to use when documenting EchoEats source code and the important business rules a maintainer must understand. It complements the project's requirements, architecture analysis, UML diagrams and [User Guide](User_Guide.md).

EchoEats is a student prototype. Its documentation describes a Python-backed website using SQLite for application data and a **simulated** checkout, not real payment processing. Assignment 2 selected a **Layered Modular Monolith** for the design. That design is a reference for understanding responsibilities; the actual source code is the authority for its implemented file structure, functions and patterns.

## 2. Code documentation standard

Apply the following conventions to the *existing* code; documentation improvements should not change application behavior.

| Area | Standard | Why it matters |
| --- | --- | --- |
| Python modules | Add a short module docstring where the module's responsibility is not obvious. | Explains where a feature is implemented. |
| Important Python functions | Use clear Python docstrings consistent with PEP 257. Describe purpose, inputs, output, and relevant errors/side effects. | Helps a maintainer use or modify a function safely. |
| Complex decisions | Add short comments explaining **why** the rule exists, especially price limits, inventory transactions and reservation expiry. | Preserves the reasoning behind business rules. |
| Names and formatting | Keep descriptive, consistent names for functions, variables and files; use consistent indentation. | Makes code easier to follow. |
| Frontend code | Where the frontend uses JavaScript, use concise comments or JSDoc for non-obvious functions; keep UI terms consistent with the User Guide. | Connects interface behavior to the underlying functions. |
| Sensitive information | Never add real passwords, keys or personal data to comments, examples or screenshots. | Keeps published documentation appropriate for a public repository. |

Do **not** add comments that merely restate an obvious line. Document important assumptions, boundaries and side effects. The docstrings and comments in the actual source files should be checked against these conventions before the final report claims full compliance.

### Recommended function documentation fields

For functions handling complex business logic, document the applicable items:

- **Purpose:** What the function does and why it exists.
- **Parameters:** Required values and constraints (for example, a positive quantity).
- **Returns:** The meaning of the result or response.
- **Validation/errors:** When the operation is rejected and why.
- **Data changes:** Whether the function creates an order, updates stock, stores a price or changes a status.
- **Timing/concurrency:** Any 15-minute hold, expiry or transaction requirement.

These are documentation guidelines, not claims that a specific final-code function or signature exists.

## 3. Functional areas and key rules

The following table is a **behavior map** based on the team's Assignment 1/2 specifications and the EchoEats user-facing flows. It is not a list of verified source filenames.

| Functional area | Important behavior for a developer to document |
| --- | --- |
| Accounts | Registration and login, consumer/vendor roles, account persistence and relevant validation. |
| Food listings and inventory | Listing availability, quantity limits, updates after reservations, and handling unavailable food. |
| Dynamic pricing | Time-based pricing methods, demand adjustments, vendor minimum price, and price update timing. |
| Reservations | Positive quantities, available-stock checks, locked price/quantity, 15-minute hold, cancellation and expiry. |
| Checkout and orders | Active-hold validation, simulated checkout, order status, pickup-code generation and confirmation. |
| Preparation tasks | Creating, prioritizing, completing and deleting vendor tasks, and any saved-state behavior. |

### Reservation and inventory lifecycle

1. A consumer selects an eligible listing and quantity; the requested amount cannot exceed availability.
2. The system creates a **15-minute hold**, locks the current price and makes the held portions unavailable to other consumers.
3. An active reservation can proceed to **simulated checkout**. After confirmation, the order receives a pickup code.
4. If an unpaid hold expires or is cancelled, eligible portions return to availability. Checkout of an expired hold is blocked.
5. The vendor checks the pickup code and marks the confirmed order as collected.

**Concurrency note:** Assignment 2 describes SQLite `BEGIN IMMEDIATE` transactions to prevent simultaneous reservations from taking the same portions. Before adding a source-code comment claiming this behavior, verify that the current reservation implementation uses the relevant transactional protection.

### Dynamic pricing decisions

Assignment 2 describes three pricing options—**linear**, **exponential** and **stepped**—with demand adjustment and a vendor-set minimum price. Its then-current implementation used factors of **0.65** (high demand), **0.90** (normal demand) and **1.10** (low demand), and prevented a price from falling below the minimum or increasing after a discount. These values are **Assignment 2 design/implementation records, not a verified audit of the latest code**.

Assignment 2 also documented a difference between the originally planned **15–30-minute price-update interval** and a then-current maintenance loop running about every **five seconds**. The latest code should be checked before describing the final update frequency in comments or in the Theory report.

## 4. How to maintain the documentation

1. Locate the real source file in [`application/`](application/) before changing documentation.
2. Compare its logic with the current user flow and the relevant requirement.
3. Add or revise the docstring/comment **next to the function** it explains, rather than relying solely on this guide.
4. Document important inputs, outputs, validation and data changes; remove inaccurate or outdated comments.
5. Check that the change is **documentation-only** and does not alter runtime behavior.
6. If behavior changes in a later update, update the source comment, this guide, the User Guide and relevant API documentation together.

## 5. Source-code evidence check for the Theory report

Before claiming that the final source code has been fully documented, verify and record **actual paths and functions** for these examples:

- [ ] Pricing function(s): describe pricing methods, demand inputs and minimum-price enforcement.
- [ ] Reservation function(s): describe hold creation, quantity/price locking and validation.
- [ ] Expiry/cancellation function(s): describe status changes and stock restoration.
- [ ] Checkout/order function(s): describe active-hold validation and pickup-code creation.
- [ ] Main startup/backend files: explain each file's responsibility and required configuration.
- [ ] Frontend handler(s), where applicable: document non-obvious interactions with the backend.

**Status:** This file supplies the code-documentation conventions and system behavior reference. Verifying the final source comments/docstrings and linking exact files remains a separate source-code review task.

## 6. Related project documentation

- [README — project overview and setup](README.md)
- [User Guide — consumer and vendor workflows](User_Guide.md)
- [Requirements and user stories](Requirement/)
- [Architecture analysis and UML diagrams](architecture/)
- [UML class diagram](class-diagram/)
