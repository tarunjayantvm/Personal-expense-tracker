import sqlite3
from datetime import datetime

DB_NAME = "expenses.db"
VALID_CATEGORIES = {"Food", "Travel", "Bills", "Entertainment"}
MONTHLY_BUDGET = 4000

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_table():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL CHECK(category IN ('Food', 'Travel', 'Bills', 'Entertainment')),
                amount REAL NOT NULL CHECK(amount > 0),
                expense_date TEXT NOT NULL
            )
        """)
        conn.commit()

def add_expense(title, category, amount, expense_date):
    # 1. Validate amount
    if amount <= 0:
        print("Amount must be greater than 0")
        return

    # 2. Validate category (case-sensitive)
    if category not in VALID_CATEGORIES:
        print("Invalid category")
        return

    # 3. Validate date format (strictly YYYY-MM-DD)
    try:
        datetime.strptime(expense_date, "%Y-%m-%d")
        if len(expense_date) != 10:
            raise ValueError
    except ValueError:
        print("Date must be in YYYY-MM-DD format")
        return

    # 4. Insert into database
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO expenses (title, category, amount, expense_date)
            VALUES (?, ?, ?, ?)
            """,
            (title, category, amount, expense_date)
        )

        # 5. Bonus: Check monthly budget (₹4000)
        year_month = expense_date[:7]
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE expense_date LIKE ?",
            (f"{year_month}%",)
        )
        month_total = cursor.fetchone()[0]

        if month_total > MONTHLY_BUDGET:
            exceeded_by = month_total - MONTHLY_BUDGET
            formatted_excess = int(exceeded_by) if exceeded_by.is_integer() else exceeded_by
            print(f"Warning: Budget exceeded by ₹{formatted_excess} for {year_month}")

        conn.commit()

def view_expenses():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, expense_date, title, category, amount
            FROM expenses
            ORDER BY expense_date ASC, id ASC
        """)
        rows = cursor.fetchall()

    if not rows:
        print("No expenses found.")
        return

    print(f"{'ID':<4} {'Date':<12} {'Title':<18} {'Category':<15} {'Amount'}")
    for row in rows:
        expense_id, expense_date, title, category, amount = row
        formatted_amt = int(amount) if amount.is_integer() else amount
        print(f"{expense_id:<4} {expense_date:<12} {title:<18} {category:<15} ₹{formatted_amt}")

def expenses_by_category(category):
    if category not in VALID_CATEGORIES:
        print("Invalid category")
        return

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, expense_date, title, amount
            FROM expenses
            WHERE category = ?
            ORDER BY expense_date ASC, id ASC
            """,
            (category,)
        )
        rows = cursor.fetchall()

    if not rows:
        print(f"No expenses found in category: {category}")
        return

    for row in rows:
        expense_id, expense_date, title, amount = row
        formatted_amt = int(amount) if amount.is_integer() else amount
        print(f"{expense_id:<4} {expense_date:<12} {title:<18} ₹{formatted_amt}")

def category_summary():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT category, SUM(amount) AS total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC
        """)
        rows = cursor.fetchall()

    if not rows:
        print("No expenses found.")
        return

    grand_total = 0
    for category, total in rows:
        grand_total += total
        formatted_total = int(total) if total.is_integer() else total
        print(f"{category:<15} ₹{formatted_total}")

    formatted_grand = int(grand_total) if grand_total.is_integer() else grand_total
    print(f"{'Grand total':<15} ₹{formatted_grand}")

def monthly_total(year_month):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE expense_date LIKE ?",
            (f"{year_month}%",)
        )
        total = cursor.fetchone()[0]

    return int(total) if total == int(total) else total

def update_amount(expense_id, new_amount):
    if new_amount <= 0:
        print("Amount must be greater than 0")
        return

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE expenses SET amount = ? WHERE id = ?",
            (new_amount, expense_id)
        )
        if cursor.rowcount == 0:
            print(f"No expense found with ID {expense_id}")
        else:
            formatted_amt = int(new_amount) if float(new_amount).is_integer() else new_amount
            print(f"Expense {expense_id} updated to ₹{formatted_amt}")
        conn.commit()


def delete_expense(expense_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )
        if cursor.rowcount == 0:
            print(f"No expense found with ID {expense_id}")
        else:
            print(f"Expense {expense_id} deleted")
        conn.commit()

def main():
    create_table()

    while True:
        print("\n--- Personal Expense Tracker ---")
        print("1. Add expense")
        print("2. View all expenses")
        print("3. View by category")
        print("4. Category summary")
        print("5. Monthly total")
        print("6. Update amount")
        print("7. Delete expense")
        print("8. Exit")

        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            title = input("Enter title: ").strip()
            category = input("Enter category (Food/Travel/Bills/Entertainment): ").strip()
            try:
                amount = float(input("Enter amount: ").strip())
            except ValueError:
                print("Amount must be a valid number")
                continue
            expense_date = input("Enter date (YYYY-MM-DD): ").strip()
            add_expense(title, category, amount, expense_date)

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            category = input("Enter category (Food/Travel/Bills/Entertainment): ").strip()
            expenses_by_category(category)

        elif choice == "4":
            category_summary()

        elif choice == "5":
            year_month = input("Enter month (YYYY-MM): ").strip()
            total = monthly_total(year_month)
            print(f"Total for {year_month}: ₹{total}")

        elif choice == "6":
            try:
                expense_id = int(input("Enter expense ID: ").strip())
                new_amount = float(input("Enter new amount: ").strip())
            except ValueError:
                print("Invalid ID or amount")
                continue
            update_amount(expense_id, new_amount)

        elif choice == "7":
            try:
                expense_id = int(input("Enter expense ID: ").strip())
            except ValueError:
                print("Invalid ID")
                continue
            delete_expense(expense_id)

        elif choice == "8":
            print("Goodbye!")
            break

        else:
            # Invalid option: loop automatically displays the menu again
            print("Invalid option. Please choose between 1 and 8.")

def run_tests():
    create_table()

    # 1. Insert the 7 sample records (IDs 1 to 7)
    add_expense("Groceries", "Food", 1200, "2026-11-02")
    add_expense("Bus pass", "Travel", 800, "2026-11-03")
    add_expense("Pizza", "Food", 450, "2026-11-10")
    add_expense("Electricity bill", "Bills", 1500, "2026-11-12")
    add_expense("Movie", "Entertainment", 300, "2026-11-15")
    add_expense("Taxi", "Travel", 350, "2026-10-28")
    add_expense("Internet", "Bills", 700, "2026-10-30")

    print("--- View all expenses ---")
    view_expenses()

    print("\n--- View by category (Food) ---")
    expenses_by_category("Food")  

    print("\n--- Category summary ---")
    category_summary()

    print("\n--- Monthly totals ---")
    print("2026-11:", monthly_total("2026-11"))  
    print("2026-10:", monthly_total("2026-10"))  
    print("2026-09:", monthly_total("2026-09"))  

    print("\n--- Validation checks ---")
    add_expense("Snacks", "Food", -50, "2026-11-20")       # Amount must be greater than 0
    add_expense("Gift", "Shopping", 500, "2026-11-20")     # Invalid category
    add_expense("Tea", "Food", 30, "20-11-2026")           # Date must be in YYYY-MM-DD format

    print("\n--- Update and delete ---")
    update_amount(3, 500)   # Expense 3 updated to ₹500
    update_amount(99, 500)  # No expense found with ID 99
    delete_expense(5)       # Expense 5 deleted
    delete_expense(99)      # No expense found with ID 99

    print("\n--- Bonus budget warning ---")
    add_expense("Coffee", "Food", 100, "2026-11-20")  # Warning: Budget exceeded by ₹350 for 2026-11


if __name__ == "__main__":
    main()   # use run_tests() to run the test cases or main() to run the interactive expense tracker

