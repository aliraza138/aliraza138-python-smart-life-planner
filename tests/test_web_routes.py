import pytest
flask=pytest.importorskip("flask")
from app import create_app

def test_public_home_and_trip_calculator(tmp_path):
 app=create_app({"TESTING":True,"SECRET_KEY":"test-key","DB_PATH":str(tmp_path/"web.sqlite"),"REPORTS_DIR":str(tmp_path/"reports")})
 client=app.test_client()
 home=client.get("/"); assert home.status_code==200 and b"Smart Life Planner" in home.data
 planner=client.get("/trips/"); assert planner.status_code==200
 with client.session_transaction() as s: token=s["_csrf_token"]
 r=client.post("/trips/calculate",json={"budget":80000,"travellers":2,"destination":"Murree","days":3,"nights":2,"travel_category":"Standard","accommodation_category":"Standard"},headers={"X-CSRF-Token":token})
 assert r.status_code==200 and r.json["total_cost"]>0

def test_csrf_protection_rejects_mutation(tmp_path):
 app=create_app({"TESTING":True,"DB_PATH":str(tmp_path/"web.sqlite"),"REPORTS_DIR":str(tmp_path/"reports")})
 c=app.test_client(); assert c.post("/trips/calculate",json={}).status_code==400
