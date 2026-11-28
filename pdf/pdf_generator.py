"""Confirmed report generation with page footer and unique filenames."""
from pathlib import Path
from datetime import datetime
import json, uuid
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER

BASE=Path(__file__).resolve().parents[1]
try:
    DEV=json.loads((BASE/"config"/"developer.json").read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    DEV={"developer_name":"Smart Life Planner Developer","contact":"Contact unavailable"}

def pkr(v): return f"PKR {float(v):,.0f}"
def _footer(canvas, doc):
    canvas.saveState(); canvas.setFont("Helvetica",8); canvas.setFillColor(colors.grey)
    canvas.drawString(15*mm, 10*mm, f"Developer: {DEV['developer_name']} | {DEV['contact']}")
    canvas.drawRightString(A4[0]-15*mm,10*mm,f"Page {doc.page}")
    canvas.restoreState()

def generate_trip_pdf(report, output_dir=None, confirmed=False):
    if not confirmed: raise ValueError("PDF generation requires explicit confirmation.")
    out=Path(output_dir or BASE/"reports"); out.mkdir(parents=True,exist_ok=True)
    rid=uuid.uuid4().hex[:10].upper(); path=out/f"trip-report-{rid}.pdf"
    styles=getSampleStyleSheet(); story=[]
    story += [Paragraph("Smart Life Planner",styles["Title"]),Paragraph("Pakistan Trip Plan",styles["Heading1"]),Paragraph(f"Generated: {datetime.now():%Y-%m-%d %H:%M} | Report ID: {rid}",styles["Normal"]),Spacer(1,6)]
    detail=[("Destination",report.get("destination")),("Departure city",report.get("departure_city") or "Not specified"),("Travellers",report.get("travellers")),("Days / Nights",f"{report.get('days')} / {report.get('nights')}"),("Transport preference",report.get("transport_preference")),("Accommodation preference",report.get("accommodation_preference")),("Travel category",report.get("travel_category")),("Accommodation category",report.get("accommodation_category"))]
    story.append(Table([[k,v] for k,v in detail],colWidths=[45*mm,120*mm],style=TableStyle([("GRID",(0,0),(-1,-1),.3,colors.grey),("BACKGROUND",(0,0),(0,-1),colors.whitesmoke),("VALIGN",(0,0),(-1,-1),"TOP")])))
    story.append(Spacer(1,8)); story.append(Paragraph("Cost Breakdown",styles["Heading2"]))
    breakdown=[("Transportation",report.get("transport_cost",0)),("Accommodation",report.get("accommodation_cost",0)),("Food",report.get("food_cost",0)),("Activities & miscellaneous",report.get("activities_misc",0)),("Subtotal",report.get("subtotal",0)),("Emergency allowance",report.get("emergency_allowance",0)),("Total estimated cost",report.get("total_cost",0)),("Cost per person",report.get("cost_per_person",0)),("Available budget",report.get("budget",0)),("Remaining / shortage",report.get("budget_difference",0)),("Status",report.get("status"))]
    story.append(Table([[k,pkr(v) if isinstance(v,(int,float)) else str(v)] for k,v in breakdown],colWidths=[75*mm,90*mm],style=TableStyle([("GRID",(0,0),(-1,-1),.3,colors.grey),("BACKGROUND",(0,0),(0,-1),colors.whitesmoke),("VALIGN",(0,0),(-1,-1),"TOP")])))
    story.append(Spacer(1,8)); story.append(Paragraph("Day-wise Itinerary",styles["Heading2"]))
    for day in report.get("itinerary",[]):
        story.append(Paragraph(day.get("title",f"Day {day.get('day')}"),styles["Heading3"]))
        story.append(Paragraph(" • ".join(day.get("items",[])),styles["BodyText"]))
        story.append(Spacer(1,4))
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=15*mm,bottomMargin=18*mm,title="Pakistan Trip Plan").build(story,onFirstPage=_footer,onLaterPages=_footer)
    return path

def generate_budget_pdf(summary, output_dir=None, confirmed=False):
    if not confirmed: raise ValueError("PDF generation requires explicit confirmation.")
    out=Path(output_dir or BASE/"reports"); out.mkdir(parents=True,exist_ok=True)
    rid=uuid.uuid4().hex[:10].upper(); path=out/f"budget-report-{rid}.pdf"
    styles=getSampleStyleSheet(); story=[Paragraph("Smart Life Planner",styles["Title"]),Paragraph("Monthly Financial Report",styles["Heading1"]),Paragraph(f"Month: {summary['budget']['month']} | Report ID: {rid} | Generated: {datetime.now():%Y-%m-%d}",styles["Normal"]),Paragraph(f"Budget type: {summary['budget']['budget_type']} | Available: {pkr(summary['budget']['total_available'])}",styles["Normal"]),Spacer(1,8)]
    rows=[["Category","Planned","Actual","Difference"]]
    for c in summary["categories"]: rows.append([c["name"],pkr(c["planned_amount"]),pkr(c["actual"]),pkr(c["planned_amount"]-c["actual"])])
    story.append(Table(rows,repeatRows=1,colWidths=[60*mm,35*mm,35*mm,35*mm],style=TableStyle([("GRID",(0,0),(-1,-1),.3,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce9e3")),("VALIGN",(0,0),(-1,-1),"TOP")])))
    story.append(Spacer(1,10)); rows=[["Total planned",pkr(summary["planned_total"])],["Total actual",pkr(summary["actual_total"])],["Remaining balance",pkr(summary["remaining"])],["Savings",pkr(summary["savings"])],["Savings percentage",f"{summary['savings_percent']:.1f}%"],["Unallocated",pkr(summary["unallocated"])],["Overspending categories",", ".join(c["name"] for c in summary["overspending_categories"]) or "None"]]
    story.append(Table(rows,colWidths=[65*mm,100*mm],style=TableStyle([("GRID",(0,0),(-1,-1),.3,colors.grey),("BACKGROUND",(0,0),(0,-1),colors.whitesmoke)])))
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=15*mm,bottomMargin=18*mm,title="Monthly Financial Report").build(story,onFirstPage=_footer,onLaterPages=_footer)
    return path
