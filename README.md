# EchoEats — Dynamic Pricing Food Waste Marketplace

EchoEats is a student-developed web application designed to reduce food waste by connecting restaurants, cafés, and bakeries with consumers who want discounted surplus food. Vendors can list available portions for pickup, while consumers can browse offers and reserve food before it becomes unavailable.

**Project:** SWEN 360 — Software Design and Engineering  
**Repository:** https://github.com/nak414/EchoEats  
**Project type:** Local demonstration website  
**Payment notice:** Checkout and refunds are simulated. EchoEats does not collect real payments or process real card transactions.

## Main features

### For consumers

- Register and log in to a consumer account.
- Explore available food listings, search and filter offers, and view item details, discounted prices, quantities, and pickup information.
- Reserve available food at a locked price and quantity for **15 minutes**.
- View a reservation's status and remaining hold time; cancel a pending reservation or allow it to expire.
- Complete a **simulated checkout** and receive a pickup code when an order is confirmed.
- View reservation and order history, including confirmed, expired, cancelled, and collected statuses.

### For vendors

- Register and log in to a vendor account.
- Create and manage food listings, available quantities, pickup details, and initial/minimum prices.
- Use dynamic pricing based on remaining time and customer demand. The design supports linear, exponential, and stepped pricing, while respecting the vendor's minimum price.
- View customer orders and confirm collection by matching the customer's pickup code.
- Organize preparation tasks, including their priorities and completion status.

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
- **Python 3** installed on the computer.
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

### 5. Try the main user flows

**Consumer:** Log in → Explore food listings → Open food details → Choose available portions → Reserve for 15 minutes → Open **My reservations** → Confirm demo checkout → View the pickup code.

**Vendor:** Log in → Manage listings and prices → Open **Orders** → Compare the pickup code shown by the customer with the order → Mark the order as collected.

A reservation that is not checked out within 15 minutes expires; the checkout option is removed and eligible stock is returned to availability.

### 6. Stop the application

Return to the Terminal or command window running EchoEats and press **Control + C**. Close the browser tab when finished.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Startup script does not launch | Confirm Python 3 is installed and run the script from the extracted project, not directly from a compressed ZIP. |
| Browser does not load the website | Keep the Terminal/command window open, check it for errors, and use the exact address `http://127.0.0.1:8765`. |
| Python packages cannot be installed | Check the internet connection and review the package installation error shown in the startup window. |
| Website says the port is already in use | Close any other copy of EchoEats before starting it again. |
| Demo login fails | Use the correct account type and enter the email and password exactly as shown above. |
| A reservation cannot be checked out | Confirm that it is still Pending and that the 15-minute hold has not expired. |
| Checkout does not request card details | This is expected: payments and refunds are simulated for the student prototype. |

## Project documentation

- [Requirements and user stories](Requirement/)
- [Agile and sprint records](agile-docs/)
- [Architecture analysis and UML diagrams](architecture/)
- [Class diagram](class-diagram/)
- [UI/UX designs](wireframe/)

## Project team

- **Naeema** — Sprint 1 Scrum Master; Sprint 2 architecture analysis and UML component design.
- **Noora** — GitHub and report organization; Sprint 2 Scrum Master.
- **Jude** — Consumer requirements and UML class modeling.
- **Salman** — Vendor requirements, dynamic pricing, and inventory design.
- **Mariam** — UI/UX wireframes and user-flow design.
- **Abdulla** — System architecture, UML diagrams, and ethical design.
