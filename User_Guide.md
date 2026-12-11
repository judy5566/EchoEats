# EchoEats — User Guide

**Dynamic Pricing Food Waste Marketplace**  
**For:** Consumers and vendors  
**Application:** Local student demonstration website  
**Repository:** [nak414/EchoEats](https://github.com/nak414/EchoEats)

EchoEats helps restaurants, cafés, and bakeries offer surplus food at reduced prices while consumers reserve portions for pickup. This guide explains how to use the website step by step. **All checkouts and refunds are simulated; no real money or card details are required.**

> **Note:** Screenshots show the application as documented during the project's December 2026 testing. Names, prices, quantities, deadlines, and order codes are examples and will vary.

## Contents

- [1. Open EchoEats](#1-open-echoeats)
- [2. Create an account or log in](#2-create-an-account-or-log-in)
- [3. Consumer guide](#3-consumer-guide)
- [4. Vendor guide](#4-vendor-guide)
- [5. Common messages and troubleshooting](#5-common-messages-and-troubleshooting)
- [6. Reservation and order statuses](#6-reservation-and-order-statuses)

## 1. Open EchoEats

EchoEats runs locally on your computer. For the complete setup instructions and prerequisites, see the repository's [README](../README.md).

1. Download and extract the EchoEats project from GitHub.
2. Open the application folder containing the startup scripts.
3. On **macOS**, double-click `start_mac.command`. On **Windows**, double-click `start_windows.bat`.
4. Keep the Terminal or command window open. In Safari or Chrome, visit **http://127.0.0.1:8765**.
5. On the homepage, select **Explore today's deals** to browse, or **Log in / Sign up** to open an account.

![EchoEats homepage, with buttons to explore deals or log in](images/home.png)

*Figure UG-1. EchoEats homepage showing the two main starting options.*

## 2. Create an account or log in

### 2.1 Log in

1. Click **Log in / Sign up** on the homepage.
2. In the **Log in** tab, enter your account email and password.
3. Click **Log in**. EchoEats opens the consumer or vendor area according to the account type.
4. For a demonstration, the login screen also provides **Consumer demo** and **Vendor demo** options.

![Login form showing email and password fields and demonstration account options](images/login.png)

*Figure UG-2. Log in using an existing account or the demonstration options.*

### 2.2 Create an account

1. Select the **Sign up** tab.
2. Enter your name and phone number.
3. Choose **Consumer** or **Vendor** as your account type. For a vendor, also enter the business name and pickup address.
4. Enter your email and a password of at least eight characters.
5. Select **Create account** and then log in using your details.

![Sign-up form with consumer and vendor account fields](images/signup.png)

*Figure UG-3. Sign-up form; the additional business fields apply to vendor accounts.*

To leave your account, use **Log out** in the top navigation.

## 3. Consumer guide

### 3.1 Browse and filter food

1. Open **Explore**, or select **Explore today's deals** from the homepage.
2. Scroll through the food cards. Each card shows the food name, vendor, current discounted price, original price, portions left, and pickup information.
3. To narrow the list, type a food or vendor name in **Search food or vendors...**.
4. Use the available selectors for **category**, **diet**, **price**, and **pickup order**. You can combine them.
5. Select **Clear** to remove filters and start again.
6. Select the arrow on a food card to open its full details.

![Explore screen with search and food filtering controls](images/explore-search.png)

*Figure UG-4. Explore page with the search bar and food filtering controls.*

### 3.2 Check food details

Before reserving, review the food name, description, vendor, current price, available portions, and pickup deadline. A listing that is no longer eligible for pickup cannot be reserved.

![Food detail panel showing current price, available portions and reservation controls](images/food-details.png)

*Figure UG-5. Food details and quantity selection before placing a reservation.*

### 3.3 Reserve available portions

1. Open an available listing and enter the number you want in **Portions**.
2. Select **Reserve for 15 minutes**.
3. EchoEats opens **My reservations** and creates a **Pending** reservation.
4. Check the quantity, total locked price, pickup details, and the countdown timer.

The selected quantity is removed from availability while the hold is active. The reserved price remains unchanged, even if the listing price changes later.

![Pending reservation showing the countdown and checkout and cancellation controls](images/reservation-pending.png)

*Figure UG-6. A Pending reservation shows its 15-minute countdown and available actions.*

### 3.4 Complete simulated checkout

1. While your reservation is **Pending** and the timer is still active, select **Checkout** in **My reservations**.
2. Review the food name, quantity, total, and remaining time on the **Demo checkout** screen.
3. Select **Confirm demo payment**. No card details or actual payment are needed.
4. Return to **My reservations**. The order now shows **Confirmed** and has a pickup code.

![Demo checkout window showing the order summary and confirmation button](images/demo-checkout.png)

*Figure UG-7. Demo checkout displays the reserved order and confirmation button.*

![Confirmed order showing its pickup code](images/pickup-code.png)

*Figure UG-8. Confirmed order with the code the customer shows at pickup.*

### 3.5 Cancel a reservation or order

**Cancel an unpaid reservation:**

1. Open **My reservations** and find the **Pending** reservation.
2. Select **Cancel hold**, then select **OK** in the confirmation message.
3. Its status changes to **Cancelled**, and eligible held portions return to stock. Checkout is no longer available.

**If the 15 minutes expire:** The reservation changes to **Expired**, and the checkout button disappears. Eligible portions are released; you must make a new reservation if the listing remains available.

**Cancel an eligible confirmed order:**

1. Before pickup, open the **Confirmed** order in **My reservations**.
2. Select **Cancel · demo refund**, if the option is available for that order.
3. The status changes to **Cancelled**, and a demo-refund confirmation appears. No money is transferred.

![Confirmed order showing the cancel and demo refund action](images/cancel-confirmed.png)

*Figure UG-9. The demo-refund action is shown for an eligible confirmed order.*

### 3.6 Collect your food

1. In **My reservations**, find your **Confirmed** order.
2. Note its **pickup code**, vendor, and pickup deadline.
3. Present the code to the vendor when collecting the food.
4. After the vendor confirms the code and selects **Mark as collected**, the order becomes **Collected**.

The website keeps the order and its status in your history, including after a page refresh.

## 4. Vendor guide

### 4.1 Open your listings

1. Log in using a vendor account.
2. Select **My listings** in the navigation.
3. Review the food inventory table, prices, available quantities, listing status, and summary counts.
4. Use **+ Add food** for a new listing, or **Edit** to update an existing listing.

![Vendor My listings page with inventory and action controls](images/vendor-listings.png)

*Figure UG-10. Vendor dashboard with available food, quantities, and listing actions.*

### 4.2 Add a surplus food listing

1. On **My listings**, select **+ Add food**.
2. Complete the required fields: **Food name**, **Category**, **Available portions**, **Original price (BD)**, **Starting price (BD)**, **Minimum price (BD)**, **Pickup deadline**, and **Food expiration**.
3. Add the description, food emoji, and dietary tag where useful.
4. Select a **Price reduction curve**. The options are **Linear**, **Exponential**, and **Stepped**.
5. Optionally attach a food photo. The form shows accepted formats (JPG, PNG, or WebP) and a maximum size of 2 MB.
6. Check that the prices, quantity, and pickup dates are correct. The minimum price protects the lowest price you are willing to accept.
7. Scroll down and select **Add food listing** to save it.
8. Return to **My listings** and check that the new food is shown.

![Add surplus food form with listing fields](images/vendor-add-form.png)

*Figure UG-11. Required food details, prices, quantity, and deadline fields.*

![Bottom of Add surplus food form with pricing curve, photo and submit button](images/vendor-add-submit.png)

*Figure UG-12. Pricing curve, optional photo, and Add food listing button.*

### 4.3 Edit or deactivate a listing

1. Open **My listings** and find the food in **Food inventory**.
2. Select **Edit** to open the existing details.
3. Update the necessary fields and use the form's save action to apply the changes.
4. To stop offering an item, select **Deactivate** for that listing. A deactivated or unavailable listing cannot receive new reservations.

Check the updated quantity and current price in the inventory table afterward.

![Vendor Edit food listing form](images/vendor-edit.png)

*Figure UG-13. Existing listing details can be reviewed and changed in the Edit form.*

### 4.4 Understand dynamic pricing

EchoEats reduces prices as the pickup deadline approaches, while respecting the vendor's minimum price. Demand affects how quickly the price is reduced.

- **Linear:** Prices decrease steadily over the pricing period.
- **Exponential:** Reductions are smaller at first and increase closer to pickup.
- **Stepped:** Prices change in stages rather than continuously.

To configure a listing's pricing, set its **Starting price**, **Minimum price**, and **Price reduction curve** when adding or editing it. The current price can be checked in **My listings**. The application calculates the discounts; no manual calculation is required.

### 4.5 View orders and confirm pickup

1. Select **Orders** from the vendor navigation.
2. Find the relevant customer order and confirm its food item, quantity, price, and **Confirmed** status.

![Vendor Orders page with customer order cards and their statuses](images/vendor-orders.png)

*Figure UG-14. The Orders page lists customer orders with their current statuses.*

3. Open or locate the order you want to complete.
4. Compare the pickup code shown in the order with the one presented by the customer. **There is no separate field for typing a code.**
5. When the food is handed over, select **Mark as collected**.
6. Confirm that the status changes to **Collected** and the action button disappears.

![Vendor order with matching pickup code and Mark as collected button](images/vendor-collect.png)

*Figure UG-15. The vendor compares the code and confirms collection.*

![Vendor order after the status changes to Collected](images/vendor-collected.png)

*Figure UG-16. The order shows Collected after pickup confirmation.*

### 4.6 Manage preparation tasks

1. Select **Prep tasks** to open the **Preparation checklist**.
2. Type a task, such as “Pack two croissant boxes,” into the preparation-task field.
3. Select a priority: **High**, **Medium**, or **Low**.
4. Select **+ Add task**. Your task appears in the list.
5. Check the box to mark a completed task; uncheck it to reopen the task.
6. Use the task's priority selector if you need to change the priority, or select **×** to remove the task.

Preparation tasks are stored in the same browser's local storage and remain available when the page is refreshed or the browser is reopened. They may not automatically appear in a different browser or device.

![Vendor preparation checklist with a task and priority control](images/vendor-tasks.png)

*Figure UG-17. Preparation checklist: add tasks, choose priority, mark complete, or delete.*

### 4.7 Profile and logout

Select **Profile** to view your account details and available profile controls. Select **Log out** when finished using the website, particularly on a shared computer.

## 5. Common messages and troubleshooting

| Situation | What it means or what to do |
| --- | --- |
| **“Choose a valid quantity.”** | Enter a positive whole number of portions before reserving. |
| **“Not enough portions are available.”** | Reduce the requested quantity to the number currently available. |
| **Reserve is disabled** | The listing may be expired, past its pickup deadline, or otherwise unavailable. Choose another active listing. |
| **Reservation shows Expired** | The 15-minute hold ended without checkout. Start a new reservation if food is still available. |
| **Checkout button is missing** | Only active Pending reservations can be checked out. Check the order status and timer. |
| **Order says Cancelled** | It cannot be checked out or collected in its cancelled state. |
| **No card-payment screen appears** | Correct behavior: EchoEats is a demonstration application with simulated payments and refunds. |
| **Changes to preparation tasks aren't on another device** | Preparation tasks are saved in browser local storage, not automatically shared between devices. |
| **Website won't load** | Keep the startup window open and confirm the local address is `http://127.0.0.1:8765`. See the [README](../README.md) for more setup help. |

## 6. Reservation and order statuses

| Status | Meaning | What you can do |
| --- | --- | --- |
| **Pending** | Food quantity and price are held for up to 15 minutes. | Checkout or cancel the hold before expiry. |
| **Expired** | The hold ran out before checkout. | Create a new reservation if the listing is still available. |
| **Confirmed** | Simulated checkout was completed; a pickup code was generated. | Show the code at pickup, or use the eligible demo-refund option where offered. |
| **Cancelled** | An unpaid hold or eligible order was cancelled. | Review the history; the order cannot proceed. |
| **Collected** | The vendor confirmed collection. | View the completed order in history. |

---

**Questions about setup?** See the [EchoEats README](../README.md). For technical architecture and original requirements, see the repository's [architecture](../architecture/) and [requirements](../Requirement/) folders.
