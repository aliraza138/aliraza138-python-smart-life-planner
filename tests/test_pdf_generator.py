from pathlib import Path
import pytest
from pdf.pdf_generator import generate_trip_pdf,generate_budget_pdf
from services.web_trip_service import calculate_trip
from services.web_budget_service import create_budget,get_budget

def test_trip_pdf_requires_confirmation_and_unique_filename(tmp_path):
 report=calculate_trip({"budget":100000,"travellers":2,"destination":"Lahore","days":2,"nights":1,"travel_category":"Budget","accommodation_category":"Budget"})
 with pytest.raises(ValueError): generate_trip_pdf(report,tmp_path,confirmed=False)
 p1=generate_trip_pdf(report,tmp_path,confirmed=True); p2=generate_trip_pdf(report,tmp_path,confirmed=True)
 assert p1.exists() and p2.exists() and p1!=p2 and p1.stat().st_size>1000

def test_budget_pdf_requires_confirmation(tmp_path,db_path,user_id):
 create_budget(db_path,user_id,"2026-07","Personal Finance",60000)
 summary=get_budget(db_path,user_id,"2026-07")
 with pytest.raises(ValueError): generate_budget_pdf(summary,tmp_path,confirmed=False)
 p=generate_budget_pdf(summary,tmp_path,confirmed=True)
 assert p.exists() and p.stat().st_size>1000
