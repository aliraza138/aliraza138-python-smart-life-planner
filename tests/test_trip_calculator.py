import pytest
from services.web_trip_service import calculate_trip

@pytest.mark.parametrize("nights,expected_lodging",[(0,0),(1,8000),(2,16000)])
def test_murree_calculates_room_and_lodging(nights,expected_lodging):
    result=calculate_trip({"budget":1000000,"travellers":3,"destination":"Murree","days":3,"nights":nights,"travel_category":"Standard","accommodation_category":"Standard"})
    assert result["rooms"]==1
    assert result["accommodation_cost"]==expected_lodging
    assert result["emergency_allowance"]==round(result["subtotal"]*.1)
    assert result["total_cost"]==result["subtotal"]+result["emergency_allowance"]

def test_multiple_rooms_ceiling():
    r=calculate_trip({"budget":500000,"travellers":4,"destination":"Murree","days":2,"nights":1,"travel_category":"Standard","accommodation_category":"Standard"})
    assert r["rooms"]==2 and r["accommodation_cost"]==16000

def test_zero_night_trip_no_lodging():
    r=calculate_trip({"budget":500000,"travellers":2,"destination":"Lahore","days":1,"nights":0,"travel_category":"Budget","accommodation_category":"Budget"})
    assert r["accommodation_cost"]==0
    assert len(r["itinerary"])==1

@pytest.mark.parametrize("data",[
 {"budget":100,"travellers":0,"destination":"Murree","days":2,"nights":1},
 {"budget":100,"travellers":2,"destination":"Unknown","days":2,"nights":1},
 {"budget":100,"travellers":2,"destination":"Murree","days":2,"nights":3},
 {"budget":100,"travellers":2,"destination":"Murree","days":-1,"nights":0},
 {"budget":-1,"travellers":2,"destination":"Murree","days":2,"nights":0},
])
def test_invalid_trip_data_rejected(data):
    with pytest.raises(ValueError): calculate_trip(data)

def test_transport_and_lodging_preferences_change_costs():
    base={"budget":1000000,"travellers":2,"destination":"Murree","days":2,"nights":1,"travel_category":"Standard","accommodation_category":"Standard"}
    public=calculate_trip(dict(base,transport_preference="Public transport",accommodation_preference="Guest house"))
    premium=calculate_trip(dict(base,transport_preference="Rental",accommodation_preference="Hotel"))
    assert public["transport_cost"] < premium["transport_cost"]
    assert public["accommodation_cost"] < premium["accommodation_cost"]
