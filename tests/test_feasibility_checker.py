from services.web_trip_service import calculate_trip

def sample(budget):
 return calculate_trip({"budget":budget,"travellers":1,"destination":"Lahore","days":1,"nights":0,"travel_category":"Budget","accommodation_category":"Budget"})

def test_status_classification():
 r=sample(100000)
 assert r["status"]=="Within Budget"

def test_exact_budget_and_one_rupee_boundary():
 cost=sample(100000)["total_cost"]
 assert sample(cost)["status"]=="Exactly Within Budget"
 assert sample(cost-1)["status"]=="Over Budget"
 assert sample(cost+1)["status"]=="Within Budget"

def test_emergency_allowance_can_make_overbudget():
 base=sample(100000)
 r=sample(base["subtotal"])
 assert r["total_cost"]>r["budget"]
 assert r["additional_budget_needed"]>0
