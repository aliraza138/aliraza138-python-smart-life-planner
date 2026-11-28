from flask import Blueprint, request, jsonify, session, current_app, send_file, render_template
from services.web_trip_service import calculate_trip, load_destinations
from pdf.pdf_generator import generate_trip_pdf
from database.db import connect
import json
bp=Blueprint("trips",__name__,url_prefix="/trips")
@bp.get("/")
def planner(): return render_template("trip_planner.html",destinations=load_destinations())
@bp.post("/calculate")
def calculate():
    try: return jsonify(calculate_trip(request.get_json(force=True)))
    except (ValueError,TypeError) as e: return jsonify(error=str(e)),400
@bp.get("/saved")
def saved():
    if not session.get("user_id"): return jsonify(error="Please sign in to view saved plans."),401
    with connect(current_app.config["DB_PATH"]) as conn: rows=conn.execute("SELECT id,title,payload_json,created_at FROM saved_trips WHERE user_id=? ORDER BY created_at DESC",(session["user_id"],)).fetchall()
    return jsonify([{"id":r["id"],"title":r["title"],"created_at":r["created_at"],"payload":json.loads(r["payload_json"])} for r in rows])
@bp.post("/save")
def save():
    if not session.get("user_id"): return jsonify(error="Please sign in to save trip plans."),401
    payload=request.get_json(force=True); title=(payload.get("title") or payload.get("destination") or "Trip plan").strip()
    if not title: return jsonify(error="Please provide a trip title."),400
    with connect(current_app.config["DB_PATH"]) as conn: conn.execute("INSERT INTO saved_trips(user_id,title,payload_json) VALUES(?,?,?)",(session["user_id"],title,json.dumps(payload)))
    return jsonify(message="Trip saved."),201
@bp.post("/pdf")
def pdf():
    if request.get_json(force=True).get("confirmed") is not True: return jsonify(error="Please confirm PDF generation first."),400
    payload=request.get_json(force=True).get("report")
    if not payload: return jsonify(error="Report data missing."),400
    path=generate_trip_pdf(payload,current_app.config["REPORTS_DIR"],confirmed=True)
    return send_file(path,as_attachment=True,download_name=path.name)
