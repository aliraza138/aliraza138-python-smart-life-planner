from flask import Blueprint, request, jsonify, session, current_app, redirect, url_for, render_template
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import connect
bp=Blueprint("auth",__name__)
@bp.get("/login")
def login_page(): return render_template("login.html",mode="login")
@bp.get("/register")
def register_page(): return render_template("login.html",mode="register")
@bp.post("/auth/register")
def register():
    name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower(); password=request.form.get("password","")
    if not name or len(name)>100 or "@" not in email or len(password)<8: return render_template("login.html",mode="register",error="Enter your name, a valid email, and a password of at least 8 characters."),400
    try:
        with connect(current_app.config["DB_PATH"]) as conn: conn.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",(name,email,generate_password_hash(password)))
    except Exception: return render_template("login.html",mode="register",error="That email is already registered or could not be saved."),400
    return redirect(url_for("auth.login_page"))
@bp.post("/auth/login")
def login():
    email=request.form.get("email","").strip().lower(); password=request.form.get("password","")
    with connect(current_app.config["DB_PATH"]) as conn: user=conn.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
    if not user or not check_password_hash(user["password_hash"],password): return render_template("login.html",mode="login",error="Email or password is incorrect."),401
    session.clear(); session["user_id"]=user["id"]; session["user_name"]=user["name"]
    return redirect(url_for("budget.dashboard"))
@bp.post("/auth/logout")
def logout(): session.clear(); return redirect(url_for("main.home"))
