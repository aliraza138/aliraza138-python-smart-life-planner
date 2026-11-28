from flask import Blueprint, request, jsonify, session, current_app, render_template, redirect, url_for, send_file
from services import web_budget_service as svc
from database.db import connect
from pdf.pdf_generator import generate_budget_pdf
from datetime import date
import uuid
bp=Blueprint("budget",__name__,url_prefix="/budget")
def require_user():
    return session.get("user_id")
@bp.get("/")
def dashboard():
    if not require_user(): return redirect(url_for("auth.login_page"))
    month=request.args.get("month",date.today().strftime("%Y-%m"))
    summary=svc.get_budget(current_app.config["DB_PATH"],session["user_id"],month)
    return render_template("budget_dashboard.html",summary=summary,month=month)
@bp.post("/create")
def create():
    if not require_user(): return jsonify(error="Sign in to manage your budget."),401
    d=request.get_json(force=True)
    try: bid=svc.create_budget(current_app.config["DB_PATH"],session["user_id"],d.get("month"),d.get("budget_type"),d.get("amount"))
    except (ValueError,TypeError) as e: return jsonify(error=str(e)),400
    return jsonify(budget_id=bid),201
@bp.get("/summary")
def summary():
    if not require_user(): return jsonify(error="Sign in required."),401
    month=request.args.get("month",date.today().strftime("%Y-%m")); s=svc.get_budget(current_app.config["DB_PATH"],session["user_id"],month)
    return jsonify(s) if s else (jsonify(error="Budget not found for this month."),404)
@bp.post("/category")
def category_add():
    if not require_user(): return jsonify(error="Sign in required."),401
    d=request.get_json(force=True)
    try: bid=_owned_budget(d.get("budget_id")); svc.add_category(current_app.config["DB_PATH"],bid,d.get("name"),d.get("planned",0))
    except (ValueError,TypeError) as e: return jsonify(error=str(e)),400
    return jsonify(message="Category added."),201
@bp.put("/category/<int:cid>")
def category_update(cid):
    if not require_user(): return jsonify(error="Sign in required."),401
    d=request.get_json(force=True)
    try: _owned_category(cid); svc.update_category(current_app.config["DB_PATH"],cid,d.get("name"),d.get("planned"))
    except (ValueError,TypeError) as e: return jsonify(error=str(e)),400
    return jsonify(message="Category updated.")
@bp.delete("/category/<int:cid>")
def category_delete(cid):
    if not require_user(): return jsonify(error="Sign in required."),401
    try: _owned_category(cid); svc.delete_category(current_app.config["DB_PATH"],cid)
    except ValueError as e: return jsonify(error=str(e)),400
    return jsonify(message="Category removed.")
@bp.post("/expense")
def expense_add():
    if not require_user(): return jsonify(error="Sign in required."),401
    d=request.get_json(force=True)
    try:
        bid=_owned_budget(d.get("budget_id")); _owned_category(d.get("category_id"),bid)
        svc.record_expense(current_app.config["DB_PATH"],bid,int(d["category_id"]),d["amount"],d["description"],d["date"],str(uuid.uuid4()))
    except (ValueError,TypeError,KeyError) as e: return jsonify(error=str(e)),400
    except Exception as e: return jsonify(error="Expense could not be saved. Check for duplicate records or invalid fields."),400
    return jsonify(message="Expense recorded."),201
@bp.put("/expense/<expense_id>")
def expense_update(expense_id):
    if not require_user(): return jsonify(error="Sign in required."),401
    d=request.get_json(force=True)
    try: budget_id=_owned_expense(expense_id); _owned_category(d["category_id"],budget_id); svc.update_expense(current_app.config["DB_PATH"],expense_id,d["category_id"],d["amount"],d["description"],d["date"])
    except (ValueError,TypeError,KeyError) as e: return jsonify(error=str(e)),400
    return jsonify(message="Expense updated.")
@bp.delete("/expense/<expense_id>")
def expense_delete(expense_id):
    if not require_user(): return jsonify(error="Sign in required."),401
    try: _owned_expense(expense_id); svc.delete_expense(current_app.config["DB_PATH"],expense_id)
    except ValueError as e: return jsonify(error=str(e)),400
    return jsonify(message="Expense deleted.")
@bp.post("/pdf")
def pdf():
    if not require_user(): return jsonify(error="Sign in required."),401
    d=request.get_json(force=True)
    if d.get("confirmed") is not True: return jsonify(error="Confirm PDF generation to continue."),400
    month=d.get("month")
    s=svc.get_budget(current_app.config["DB_PATH"],session["user_id"],month)
    if not s: return jsonify(error="Budget report not found."),404
    path=generate_budget_pdf(s,current_app.config["REPORTS_DIR"],confirmed=True)
    return send_file(path,as_attachment=True,download_name=path.name)
def _owned_budget(budget_id):
    if not budget_id: raise ValueError("Budget ID is required.")
    with connect(current_app.config["DB_PATH"]) as c: row=c.execute("SELECT id FROM budgets WHERE id=? AND user_id=?",(budget_id,session["user_id"])).fetchone()
    if not row: raise ValueError("Budget not found or not owned by this account.")
    return row["id"]
def _owned_category(category_id,budget_id=None):
    with connect(current_app.config["DB_PATH"]) as c: row=c.execute("SELECT c.id,c.budget_id FROM categories c JOIN budgets b ON b.id=c.budget_id WHERE c.id=? AND b.user_id=?",(category_id,session["user_id"])).fetchone()
    if not row or (budget_id is not None and row["budget_id"]!=budget_id): raise ValueError("Category not found or not owned by this account.")
    return row["budget_id"]
def _owned_expense(expense_id):
    with connect(current_app.config["DB_PATH"]) as c: row=c.execute("SELECT e.budget_id FROM expenses e JOIN budgets b ON b.id=e.budget_id WHERE e.id=? AND b.user_id=?",(expense_id,session["user_id"])).fetchone()
    if not row: raise ValueError("Expense not found or not owned by this account.")
    return row["budget_id"]
