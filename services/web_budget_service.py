"""Budget calculations and data access for authenticated users."""
from datetime import date
import sqlite3, math
from database.db import connect

DEFAULT_CATEGORIES = {
 "Home & Kitchen": ["Grocery","Electricity","Gas","Water","Internet","Rent","Kitchen Supplies","Medical Expenses","Transportation","Emergency Savings","Other Expenses"],
 "Personal Finance": ["Cosmetics and Personal Care","Fitness and Gym","Health and Medical","Shopping","Clothing","Food and Restaurants","Transportation","Education","Entertainment","Investments and Savings","Other Expenses"]
}

def create_budget(db_path, user_id, month, budget_type, amount):
    if budget_type not in DEFAULT_CATEGORIES: raise ValueError("Select a supported budget type.")
    if not month or len(month)!=7 or month[4]!="-": raise ValueError("Month must be YYYY-MM.")
    try: date.fromisoformat(month+"-01")
    except ValueError: raise ValueError("Invalid budget month.")
    amount=float(amount)
    if not math.isfinite(amount) or amount < 0: raise ValueError("Budget amount must be finite and cannot be negative.")
    with connect(db_path) as conn:
        conn.execute("INSERT INTO budgets(user_id,month,budget_type,total_available) VALUES(?,?,?,?) ON CONFLICT(user_id,month) DO UPDATE SET budget_type=excluded.budget_type,total_available=excluded.total_available", (user_id,month,budget_type,amount))
        row=conn.execute("SELECT id FROM budgets WHERE user_id=? AND month=?",(user_id,month)).fetchone()
        bid=row["id"]
        for category in DEFAULT_CATEGORIES[budget_type]:
            conn.execute("INSERT OR IGNORE INTO categories(budget_id,name,planned_amount) VALUES(?,?,0)",(bid,category))
    return bid

def get_budget(db_path, user_id, month):
    with connect(db_path) as conn:
        b=conn.execute("SELECT * FROM budgets WHERE user_id=? AND month=?",(user_id,month)).fetchone()
        if not b: return None
        categories=conn.execute("SELECT c.*,COALESCE(SUM(e.amount),0) actual FROM categories c LEFT JOIN expenses e ON e.category_id=c.id WHERE c.budget_id=? GROUP BY c.id ORDER BY c.name",(b["id"],)).fetchall()
        expenses=conn.execute("SELECT e.*,c.name category FROM expenses e JOIN categories c ON c.id=e.category_id WHERE e.budget_id=? ORDER BY e.expense_date DESC,e.created_at DESC",(b["id"],)).fetchall()
    catlist=[dict(c) for c in categories]; exp=[dict(e) for e in expenses]
    planned=sum(c["planned_amount"] for c in catlist); actual=sum(e["amount"] for e in exp)
    return {"budget":dict(b),"categories":catlist,"expenses":exp,"planned_total":planned,"actual_total":actual,"remaining":b["total_available"]-actual,"savings":b["total_available"]-actual,"savings_percent":((b["total_available"]-actual)/b["total_available"]*100 if b["total_available"] else 0),"overspending_categories":[c for c in catlist if c["actual"]>c["planned_amount"]],"unallocated":b["total_available"]-planned}

def add_category(db_path, budget_id, name, planned=0):
    name=str(name or "").strip(); planned=float(planned)
    if not name: raise ValueError("Category name is required.")
    if not math.isfinite(planned) or planned<0: raise ValueError("Planned amount must be finite and cannot be negative.")
    try:
        with connect(db_path) as conn: conn.execute("INSERT INTO categories(budget_id,name,planned_amount) VALUES(?,?,?)",(budget_id,name,planned))
    except sqlite3.IntegrityError: raise ValueError("Category name already exists in this budget.")

def update_category(db_path, category_id, name, planned):
    name=str(name or "").strip(); planned=float(planned)
    if not name or not math.isfinite(planned) or planned<0: raise ValueError("Enter a category name and a finite non-negative planned amount.")
    try:
        with connect(db_path) as conn:
            cur=conn.execute("UPDATE categories SET name=?,planned_amount=? WHERE id=?",(name,planned,category_id))
            if cur.rowcount==0: raise ValueError("Category not found.")
    except sqlite3.IntegrityError: raise ValueError("Category name already exists in this budget.")

def delete_category(db_path, category_id):
    with connect(db_path) as conn:
        used=conn.execute("SELECT COUNT(*) FROM expenses WHERE category_id=?",(category_id,)).fetchone()[0]
        if used: raise ValueError("Cannot remove a category that contains expenses. Reassign or delete those expenses first.")
        cur=conn.execute("DELETE FROM categories WHERE id=?",(category_id,))
        if cur.rowcount==0: raise ValueError("Category not found.")

def record_expense(db_path, budget_id, category_id, amount, description, expense_date, expense_id):
    amount=float(amount)
    if not math.isfinite(amount) or amount<=0: raise ValueError("Expense must be a finite amount greater than zero.")
    date.fromisoformat(expense_date)
    description=str(description or "").strip()
    if not description: raise ValueError("Expense description is required.")
    with connect(db_path) as conn:
        budget=conn.execute("SELECT month FROM budgets WHERE id=?",(budget_id,)).fetchone()
        if not budget: raise ValueError("Budget not found.")
        if expense_date[:7] != budget["month"]: raise ValueError("Expense date must be within the selected budget month.")
        category=conn.execute("SELECT budget_id FROM categories WHERE id=?",(category_id,)).fetchone()
        if not category or category["budget_id"]!=budget_id: raise ValueError("Expense category does not belong to this budget.")
        conn.execute("INSERT INTO expenses(id,budget_id,category_id,amount,description,expense_date) VALUES(?,?,?,?,?,?)",(expense_id,budget_id,category_id,amount,description,expense_date))

def update_expense(db_path, expense_id, category_id, amount, description, expense_date):
    amount=float(amount); date.fromisoformat(expense_date); description=str(description or "").strip()
    if not math.isfinite(amount) or amount<=0 or not description: raise ValueError("Amount must be positive and description required.")
    with connect(db_path) as conn:
        row=conn.execute("SELECT b.month FROM expenses e JOIN budgets b ON b.id=e.budget_id WHERE e.id=?",(expense_id,)).fetchone()
        if not row: raise ValueError("Expense not found.")
        if expense_date[:7] != row["month"]: raise ValueError("Expense date must remain within its budget month.")
        category=conn.execute("SELECT c.budget_id,e.budget_id expense_budget FROM categories c JOIN expenses e ON e.id=? WHERE c.id=?",(expense_id,category_id)).fetchone()
        if not category or category["budget_id"]!=category["expense_budget"]: raise ValueError("Expense category must belong to its budget.")
        cur=conn.execute("UPDATE expenses SET category_id=?,amount=?,description=?,expense_date=? WHERE id=?",(category_id,amount,description,expense_date,expense_id))
        if cur.rowcount==0: raise ValueError("Expense not found.")

def delete_expense(db_path, expense_id):
    with connect(db_path) as conn:
        cur=conn.execute("DELETE FROM expenses WHERE id=?",(expense_id,))
        if cur.rowcount==0: raise ValueError("Expense not found.")
