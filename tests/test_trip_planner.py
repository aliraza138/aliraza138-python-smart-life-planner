from services.web_trip_service import load_destinations, make_itinerary, calculate_trip

def test_destination_catalog_has_required_entries():
 names={d["name"] for d in load_destinations()}
 assert {"Murree","Nathiagali","Swat","Kalam","Hunza","Skardu","Naran","Lahore","Islamabad"}.issubset(names)

def test_itinerary_matches_requested_days_and_nights():
 days=make_itinerary(4,2,"Swat")
 assert len(days)==4 and [x["day"] for x in days]==[1,2,3,4]
 assert sum(any("Overnight" in item for item in d["items"]) for d in days)==2

def test_trip_report_fields_present():
 r=calculate_trip({"budget":300000,"travellers":4,"destination":"Skardu","days":5,"nights":4,"travel_category":"Standard","accommodation_category":"Standard","departure_city":"Sahiwal"})
 for key in ["transport_cost","accommodation_cost","food_cost","activities_misc","emergency_allowance","total_cost","cost_per_person","budget_difference","itinerary","status"]: assert key in r


def test_missing_or_corrupt_destination_json_returns_empty_list(tmp_path):
 bad=tmp_path/"bad.json"; bad.write_text("{not-json",encoding="utf-8")
 assert load_destinations(bad)==[]
 assert load_destinations(tmp_path/"missing.json")==[]
