# EchoEats — Dynamic Pricing Food Waste Marketplace

EchoEats is a student-developed web application designed to reduce food waste by connecting restaurants, cafés, and bakeries with consumers who want discounted surplus food. Vendors can list available portions for pickup, while consumers can browse offers and reserve food before it becomes unavailable.

**Project:** SWEN 360 — Software Design and Engineering  
**Repository:** https://github.com/nak414/EchoEats  
**Project type:** Local demonstration website  
**Payment notice:** Checkout and refunds are simulated. EchoEats does not collect real payments or process real card transactions.

## Main features

### For consumers

- Register a consumer account, confirm the email with a 6-digit verification code, log in and log out.
- Reset a forgotten password with an emailed reset code.
- Explore available food listings, search and filter offers, and view item details, discounted prices, quantities, and pickup information.
- Reserve available food at a locked price and quantity for **15 minutes**.
- View a reservation's status and remaining hold time; cancel a pending reservation or allow it to expire.
- Complete a **simulated checkout** and receive a pickup code when an order is confirmed.
- View reservation and order history, including confirmed, expired, cancelled, and collected statuses.

### For vendors

- Register a vendor account (business name and pickup address), verify the email, log in and log out.
- Create and manage food listings, available quantities, pickup details, and initial/minimum prices.
- Use dynamic pricing based on remaining time and customer demand. The design supports linear, exponential, and stepped pricing, while respecting the vendor's minimum price.
- View customer orders and confirm collection by matching the customer's pickup code.
- Organize preparation tasks, including their priorities and completion status.

### Accounts and security

- Consumers and vendors see different menus and pages. The server also checks the account type, so a consumer cannot add listings and a vendor cannot reserve food.
- New accounts must confirm their email with a **6-digit code** before they can log in. Codes expire after **15 minutes**, stop working after 5 wrong tries, and a new code can be requested once every 60 seconds.
- **Forgot password?** sends a reset code to the account email. After a reset, the old password stops working and the user is logged out everywhere.
- Passwords need at least 8 characters with a letter and a number. They are stored as salted PBKDF2 hashes, never as plain text. Five wrong passwords lock the account for 15 minutes.
- All accounts are saved in the SQLite database file `application/echoeats.sqlite3`, so they stay after the website is closed and restarted.

> **About the emails:** EchoEats is a local demonstration and has no mail server. Verification and reset emails are shown in the Terminal/command window that runs EchoEats **and** saved to `application/demo_inbox.txt`. Open either one to read the code.

### Reservation and inventory rules

When a consumer reserves a portion, EchoEats immediately reduces the available stock and locks the displayed price for 15 minutes. This prevents the same portion being offered to another consumer during the hold. An unpaid reservation expires after the hold period, and eligible stock is released. Checkout is only available for an active reservation.

## Technologies and project organization

EchoEats uses a **Python backend** and a **SQLite database** for application data. Users access the application through a web browser. The startup scripts install the required Python packages and start the local application.

| Repository location | Purpose |
| --- | --- |
| [`application/`](application/) | Runnable EchoEats website and application code |
| [`Requirement/`](Requirement/) | Consumer, vendor, and non-functional requirements and user stories |
| [`agile-docs/`](agile-docs/) | Sprint planning, stand-ups, and Agile records |
| [`architecture/`](architecture/) | Architecture decisions and UML/system design artifacts |
| [`class-diagram/`](class-diagram/) | UML class modeling documentation |
| [`wireframe/`](wireframe/) | UI/UX wireframes and design material |

The architecture analysis in Assignment 2 compared a Layered Modular Monolith with Microservices and selected the Layered Modular Monolith for its simpler deployment and coordination of closely related features. The design records are available in the architecture folder; the final source code is the reference for implemented behavior.

## How to run EchoEats locally

### Prerequisites

- A computer running **macOS or Windows**.
- **Python 3.10 or later** installed on the computer ([python.org/downloads](https://www.python.org/downloads/)). On Windows, tick **Add python.exe to PATH** during installation.
- A modern web browser (such as Safari or Chrome).
- An internet connection for the first setup if the startup script needs to install Python packages.

No real payment account or card details are needed.

### 1. Download the application

1. Open the [EchoEats GitHub repository](https://github.com/nak414/EchoEats).
2. Select **Code → Download ZIP**, then extract the ZIP file.
3. Open the extracted project and locate the runnable website folder containing `start_mac.command` and `start_windows.bat` (the application files are maintained in [`application/`](application/)).

You can also clone the repository if Git is installed:

```bash
git clone https://github.com/nak414/EchoEats.git
```

Then open the downloaded project and find the application startup files.

### 2. Start the website on macOS

1. Open the application folder containing `start_mac.command`.
2. Double-click **`start_mac.command`**.
3. Keep the Terminal window open while using EchoEats.
4. Open Safari or Chrome and go to **http://127.0.0.1:8765**.

### 3. Start the website on Windows

1. Open the application folder containing `start_windows.bat`.
2. Double-click **`start_windows.bat`**.
3. Keep the command window open while using EchoEats.
4. Open a browser and go to **http://127.0.0.1:8765**.

The startup scripts install the required Python packages and start the local web server. On the first launch, package installation may need to complete before the page becomes available.

### 4. Sign in using the demonstration accounts

For testing the application, use these **demo-only** accounts:

| Account type | Email | Password |
| --- | --- | --- |
| Consumer | `consumer@echoeats.test` | `Demo12345!` |
| Vendor | `vendor@echoeats.test` | `Demo12345!` |

These are demonstration credentials, **not real-user accounts**. Do not reuse the demo password for a personal account.

### 5. Create your own account (optional)

1. Click **Log in / Sign up**, then the **Sign up** tab.
2. Choose **Consumer** or **Vendor**, fill in your details, and click **Create account**.
3. The **Verify your email** screen opens. Find the 6-digit code in the Terminal/command window (or in `application/demo_inbox.txt`), type it in and click **Verify email**. You are now logged in.
4. Forgot your password? On the log-in screen click **Forgot password?**, enter your email, read the reset code the same way, and choose a new password.

### 6. Try the main user flows

**Consumer:** Log in → Explore food listings → Open food details → Choose available portions → Reserve for 15 minutes → Open **My reservations** → Confirm demo checkout → View the pickup code.

**Vendor:** Log in → Manage listings and prices → Open **Orders** → Compare the pickup code shown by the customer with the order → Mark the order as collected.

A reservation that is not checked out within 15 minutes expires; the checkout option is removed and eligible stock is returned to availability.

### 7. Stop the application

Return to the Terminal or command window running EchoEats and press **Control + C**. Close the browser tab when finished.

## Running the automated tests

From the `application` folder (with the website **not** running, or on another port):

```bash
python3 tests/full_workflow.py      # 12 end-to-end checks of the main flows
python3 tests/accounts_phase3.py    # 44 account, verification, role, reset and persistence checks
```

The tests need two extra packages once: `python3 -m pip install requests httpx`.

Each test starts its own copy of the server with a temporary database, so your real data is not changed.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Startup script does not launch | Confirm Python 3 is installed and run the script from the extracted project, not directly from a compressed ZIP. |
| Browser does not load the website | Keep the Terminal/command window open, check it for errors, and use the exact address `http://127.0.0.1:8765`. |
| Python packages cannot be installed | Check the internet connection and review the package installation error shown in the startup window. |
| Website says the port is already in use | Close any other copy of EchoEats before starting it again. |
| Demo login fails | Use the correct account type and enter the email and password exactly as shown above. |
| "Please verify your email before logging in" | Open the verification code from the Terminal window or `application/demo_inbox.txt` and enter it on the **Verify your email** screen. Use **Send a new code** if it expired. |
| "Account temporarily locked" | Five wrong passwords lock the account for 15 minutes. Wait, or use **Forgot password?**. |
| I want to start again with fresh data | Stop EchoEats, delete `application/echoeats.sqlite3`, and start it again. The demo accounts and sample food are recreated. |
| A reservation cannot be checked out | Confirm that it is still Pending and that the 15-minute hold has not expired. |
| Checkout does not request card details | This is expected: payments and refunds are simulated for the student prototype. |

## Project documentation

- [Requirements and user stories](Requirement/)
- [Agile and sprint records](agile-docs/)
- [Architecture analysis and UML diagrams](architecture/)
- [Class diagram](class-diagram/)
- [UI/UX designs](wireframe/)

## Project team

### Phase 3 responsibilities

| Member | Phase 3 responsibility |
| --- | --- |
| **Jude** | Accounts, authentication, email verification, password reset, database; GitHub, README and final code verification |
| **Abdulla** | Vendor listings, inventory and dynamic pricing; feature and validation testing |
| **Noora** | Consumer interface, search and filters; external user testing and improvements |
| **Naeema** | Reservations, checkout and pickups; complete user manual |
| **Mariam** | Preparation tasks and localStorage; sequence diagram, technical explanation and final report |

### Earlier phases

- **Naeema** — Sprint 1 Scrum Master; Sprint 2 architecture analysis and UML component design.
- **Noora** — GitHub and report organization; Sprint 2 Scrum Master.
- **Jude** — Consumer requirements and UML class modeling.
- **Salman** — Vendor requirements, dynamic pricing, and inventory design.
- **Mariam** — UI/UX wireframes and user-flow design.
- **Abdulla** — System architecture, UML diagrams, and ethical design.
