from services.web_trip_service import calculate_trip

def test_over_budget_only_affordable_alternatives_returned():
 data={"budget":50000,"travellers":3,"destination":"Hunza","days":4,"nights":3,"travel_category":"Premium","accommodation_category":"Premium"}
 r=calculate_trip(data)
 assert r["status"]=="Over Budget"
 for option in r["alternatives"]:
  if option["kind"]!="Budget": assert option["total_cost"]<=data["budget"]
 assert r["additional_budget_needed"]==r["total_cost"]-data["budget"]

def test_destination_type_constraint_is_honored():
 data={"budget":1000000,"travellers":1,"destination":"Murree","destination_type":"Mountains","days":2,"nights":1,"travel_category":"Budget","accommodation_category":"Budget"}
 r=calculate_trip(data)
 assert all(o["destination"] in {"Murree","Nathiagali","Swat","Kalam","Hunza","Skardu"} for o in r["alternatives"] if o["kind"]=="Destination")

def test_reduced_duration_option_affordable():
 data={"budget":50000,"travellers":2,"destination":"Naran","days":5,"nights":4,"travel_category":"Standard","accommodation_category":"Standard"}
 r=calculate_trip(data)
 if r["status"]=="Over Budget":
  assert all(o["total_cost"]<=data["budget"] for o in r["alternatives"] if o["kind"]!="Budget")
