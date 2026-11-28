"""Smart Life Planner Flask web app. Local: python app.py; hosted: WSGI imports app."""
from pathlib import Path
import os, secrets, hmac
from flask import Flask
from database.db import init_db, DB_PATH
from routes.main_routes import bp as main_bp
from routes.auth_routes import bp as auth_bp
from routes.trip_routes import bp as trip_bp
from routes.budget_routes import bp as budget_bp

BASE=Path(__file__).resolve().parent

def create_app(test_config=None):
    app=Flask(__name__,instance_relative_config=True)
    app.config.update(SECRET_KEY=os.environ.get("SMART_LIFE_SECRET_KEY","change-this-development-key-before-deployment"),DB_PATH=str(DB_PATH),REPORTS_DIR=str(BASE/"reports"),MAX_CONTENT_LENGTH=2*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_COOKIE_SECURE=os.environ.get("SMART_LIFE_HTTPS","0")=="1")
    if test_config: app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True,exist_ok=True)
    Path(app.config["REPORTS_DIR"]).mkdir(parents=True,exist_ok=True)
    init_db(app.config["DB_PATH"])
    @app.before_request
    def csrf_guard():
        from flask import request, session, abort
        session.setdefault("_csrf_token", secrets.token_hex(32))
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            token=request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
            if not token or not hmac.compare_digest(token, session.get("_csrf_token", "")):
                abort(400, description="Invalid CSRF token. Refresh the page and try again.")
    app.register_blueprint(main_bp); app.register_blueprint(auth_bp); app.register_blueprint(trip_bp); app.register_blueprint(budget_bp)
    @app.context_processor
    def inject_globals():
        import json
        try:
            dev=json.loads((BASE/"config"/"developer.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            dev={"developer_name":"Smart Life Planner Developer","contact":"Contact unavailable"}
        from flask import session
        return {"developer":dev,"signed_in":bool(session.get("user_id")),"user_name":session.get("user_name"),"csrf_token":session.get("_csrf_token"),"today":__import__("datetime").date.today().isoformat()}
    return app
app=create_app()
if __name__ == "__main__":
    app.run(host="127.0.0.1",port=5000,debug=os.environ.get("FLASK_DEBUG","0")=="1")
