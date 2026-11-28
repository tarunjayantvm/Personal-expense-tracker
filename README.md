# Personal Expense Tracker (CLI)

A command-line Personal Expense Tracker built with Python and SQLite. Features CRUD operations, input validation, SQL-aggregated category summaries, monthly spending reports, and automated budget alerts.

## Key Features
* **Database Management:** Automatically initializes an `expenses.db` SQLite database with schema-level constraints.
* **Validated Expense Logging:** Enforces strict input validation for positive amounts, case-sensitive categories (`Food`, `Travel`, `Bills`, `Entertainment`), and `YYYY-MM-DD` date formatting before insertion.
* **Query & Filtering:** View chronological expense histories or filter transactions by specific categories.
* **SQL Aggregations:** Generates category-wise spending breakdowns (sorted highest to lowest) and grand totals using native SQL `GROUP BY` queries, alongside monthly expense tracking.
* **CRUD Operations:** Supports updating existing expense amounts and deleting records by ID.
* **Budget Alerts:** Monitors monthly spending against a ₹4,000 threshold and triggers console warnings when exceeded.

## Tech Stack
* **Language:** Python 3
* **Database:** SQLite (`sqlite3`)

## Run the application
Start the application:

   ```powershell
   python expense_tracker.py
