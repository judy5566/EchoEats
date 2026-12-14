# EchoEats — Application (Phase 3)

## Project overview

EchoEats is a food waste marketplace that allows vendors to sell surplus food at discounted prices and consumers to browse, reserve, and collect available food. This folder contains the runnable website: a Python (FastAPI) server, an SQLite database and a plain HTML/CSS/JavaScript front end. See the main README for full instructions.

## Implemented Features

- Consumer and vendor registration, login and logout
- Email verification with a 6-digit code (demo emails appear in the server window and `demo_inbox.txt`)
- Forgot password / reset password with an emailed code
- Consumer and vendor access restrictions (checked on the server)
- Food listing creation, editing, and management
- Dynamic pricing and inventory management
- Food search, filtering, and details
- 15-minute food reservations
- Simulated checkout and pickup confirmation
- Preparation task creation, deletion, completion, and prioritization
- Local storage for saved tasks and preferences

## How to Run the Application

**Requirement:** Python 3.10 or later and an internet connection the first time (to install FastAPI and Uvicorn).

1. Download or clone the repository.
2. Open the `application` folder.
3. On Mac, run `start_mac.command`. On Windows, run `start_windows.bat`.
4. Keep the Terminal window open.
5. Visit http://127.0.0.1:8765 in your browser.

## Demo Accounts

| Account | Email | Password |
|---|---|---|
| Consumer | consumer@echoeats.test | Demo12345! |
| Vendor | vendor@echoeats.test | Demo12345! |

## Testing

To run the automated backend tests from this folder:

```bash
python3 tests/full_workflow.py
python3 tests/accounts_phase3.py
```

The tests need two extra packages once: `python3 -m pip install requests httpx`.

`tests/accounts_phase3.py` also saves its results to `tests/accounts_results.json`.

**Note:** Payments and emails are simulated. EchoEats is a student prototype, not a publicly deployed platform.
