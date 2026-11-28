from flask import Blueprint, render_template, current_app
import json
from pathlib import Path
bp=Blueprint("main",__name__)
@bp.get("/")
def home(): return render_template("index.html")
@bp.get("/destinations")
def destinations():
    try:
        data=json.loads((Path(current_app.root_path)/"data"/"destinations.json").read_text(encoding="utf-8"))
        return render_template("destinations.html",destinations=data.get("destinations",[]),cost_note=data.get("cost_note","Destination costs are illustrative estimates."))
    except (OSError, json.JSONDecodeError):
        return render_template("destinations.html",destinations=[],cost_note="Destination data is temporarily unavailable. Please try again later.")
@bp.get("/about")
def about():
    dev=json.loads((Path(current_app.root_path)/"config"/"developer.json").read_text(encoding="utf-8"))
    return render_template("about.html",developer=dev)
