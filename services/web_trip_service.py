"""Dynamic trip estimate, feasibility and itinerary generation."""
import json, math
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "destinations.json"
EMERGENCY_RATE = 0.10
TRANSPORT_PREFERENCE_FACTORS = {"Any": 1.0, "Public transport": 0.80, "Private car": 1.25, "Rental": 1.40}
ACCOMMODATION_PREFERENCE_FACTORS = {"Any": 1.0, "Hotel": 1.0, "Guest house": 0.85, "Camping": 0.40, "No accommodation": 0.0}


def load_destinations(path=DATA_PATH):
    try:
        with open(path, encoding="utf-8") as f:
            payload=json.load(f)
        records=payload.get("destinations", [])
        return records if isinstance(records, list) else []
    except (OSError, json.JSONDecodeError, TypeError):
        return []


def calculate_trip(data, destinations=None):
    destinations = destinations or load_destinations()
    dest = next((d for d in destinations if d["name"] == data.get("destination")), None)
    if dest is None:
        raise ValueError("Please select a valid destination.")
    requested_type=str(data.get("destination_type", "Any"))
    if requested_type not in {"Any", "Mountains", "Historical Places", "Lakes & Nature"}: raise ValueError("Invalid destination type preference.")
    if requested_type != "Any" and dest["destination_type"] != requested_type: raise ValueError("Destination does not match the selected destination type.")
    budget = _positive(data.get("budget"), "Budget", allow_zero=True)
    travellers = _positive_int(data.get("travellers"), "Travellers")
    days = _positive_int(data.get("days"), "Days")
    nights = _positive_int(data.get("nights"), "Nights", allow_zero=True)
    if nights > days:
        raise ValueError("Nights cannot be greater than days.")
    travel_category = data.get("travel_category", "Standard")
    accommodation_category = data.get("accommodation_category", travel_category)
    if travel_category not in dest["travel_categories"] or accommodation_category not in dest["accommodation_categories"]:
        raise ValueError("Invalid travel or accommodation category.")
    rooms = math.ceil(travellers / int(dest["room_capacity"]))
    transport_preference = str(data.get("transport_preference", "Any"))
    accommodation_preference = str(data.get("accommodation_preference", "Any"))
    if transport_preference not in TRANSPORT_PREFERENCE_FACTORS or accommodation_preference not in ACCOMMODATION_PREFERENCE_FACTORS:
        raise ValueError("Invalid transportation or accommodation preference.")
    transport = round(float(dest["transport_cost_per_person"]) * travellers * float(dest["travel_categories"][travel_category]) * TRANSPORT_PREFERENCE_FACTORS[transport_preference])
    accommodation = round(float(dest["accommodation_cost_per_room_night"]) * rooms * nights * float(dest["accommodation_categories"][accommodation_category]) * ACCOMMODATION_PREFERENCE_FACTORS[accommodation_preference])
    food = round(float(dest["food_cost_per_person_day"]) * travellers * days)
    activities = round(float(dest["activities_misc_per_person"]) * travellers)
    subtotal = transport + accommodation + food + activities
    emergency = round(subtotal * EMERGENCY_RATE)
    total = subtotal + emergency
    difference = round(budget - total)
    status = "Within Budget" if total < budget else "Exactly Within Budget" if total == budget else "Over Budget"
    result = {"destination": dest["name"], "region": dest["region"], "destination_type": dest["destination_type"],
      "budget": budget, "travellers": travellers, "days": days, "nights": nights, "rooms": rooms,
      "travel_category": travel_category, "accommodation_category": accommodation_category,
      "transport_cost": transport, "accommodation_cost": accommodation, "food_cost": food,
      "activities_misc": activities, "subtotal": subtotal, "emergency_allowance": emergency,
      "emergency_rate": EMERGENCY_RATE, "total_cost": total, "cost_per_person": round(total / travellers),
      "budget_difference": difference, "status": status, "departure_city": str(data.get("departure_city", "")).strip(),
      "transport_preference": transport_preference,
      "accommodation_preference": accommodation_preference, "transport_preference_factor": TRANSPORT_PREFERENCE_FACTORS[transport_preference], "accommodation_preference_factor": ACCOMMODATION_PREFERENCE_FACTORS[accommodation_preference]}
    result["minimum_budget"] = total
    result["additional_budget_needed"] = max(0, total-budget)
    result["itinerary"] = make_itinerary(days, nights, dest["name"])
    result["alternatives"] = affordable_alternatives(data, result, destinations) if status == "Over Budget" and not data.get("_no_alternatives") else []
    return result


def affordable_alternatives(data, current, destinations=None):
    """Enumerate and recalculate options; only return genuinely affordable candidates."""
    destinations = destinations or load_destinations()
    budget = float(data["budget"])
    options = []
    # Compare destinations while retaining all other constraints.
    for d in destinations:
        preferred_type=data.get("destination_type", "Any")
        if preferred_type!="Any" and d["destination_type"]!=preferred_type: continue
        candidate = dict(data, destination=d["name"])
        try:
            r = calculate_trip({**candidate, "_no_alternatives": True}, destinations)
        except (ValueError, RecursionError):
            continue
        if r["total_cost"] <= budget and d["name"] != current["destination"]:
            options.append({"kind":"Destination", "label":f"Switch to {d['name']}", "destination":d["name"], "total_cost":r["total_cost"], "days":r["days"], "nights":r["nights"], "travellers":r["travellers"], "remaining":r["budget_difference"]})
    # Reduce traveller count dynamically, testing every valid count.
    for n in range(int(data["travellers"])-1, 0, -1):
        try:
            r = calculate_trip(dict(data, travellers=n, _no_alternatives=True), destinations)
        except ValueError:
            continue
        if r["total_cost"] <= budget:
            options.append({"kind":"Travellers", "label":f"Travel with {n} traveller(s)", "destination":r["destination"], "total_cost":r["total_cost"], "days":r["days"], "nights":r["nights"], "travellers":n, "remaining":r["budget_difference"]})
            break
    # Find shorter durations with corresponding nights; zero nights is allowed.
    for day_count in range(int(data["days"])-1, 0, -1):
        for night_count in range(min(int(data["nights"]), day_count), -1, -1):
            try:
                r = calculate_trip(dict(data, days=day_count, nights=night_count, _no_alternatives=True), destinations)
            except ValueError:
                continue
            if r["total_cost"] <= budget:
                options.append({"kind":"Duration", "label":f"Reduce to {day_count} day(s), {night_count} night(s)", "destination":r["destination"], "total_cost":r["total_cost"], "days":day_count, "nights":night_count, "travellers":r["travellers"], "remaining":r["budget_difference"]})
                break
        if options and any(o["kind"] == "Duration" for o in options): break
    # Try all travel/accommodation category combinations that are more economical.
    for tc in destinations[[d["name"] for d in destinations].index(current["destination"])]["travel_categories"]:
        for ac in destinations[[d["name"] for d in destinations].index(current["destination"])]["accommodation_categories"]:
            if tc == current["travel_category"] and ac == current["accommodation_category"]: continue
            try:
                r = calculate_trip(dict(data, travel_category=tc, accommodation_category=ac, _no_alternatives=True), destinations)
            except ValueError: continue
            if r["total_cost"] <= budget:
                options.append({"kind":"Preferences", "label":f"Use {tc} transport and {ac} accommodation", "destination":r["destination"], "total_cost":r["total_cost"], "days":r["days"], "nights":r["nights"], "travellers":r["travellers"], "remaining":r["budget_difference"], "travel_category":tc, "accommodation_category":ac})
    # Explore preference multipliers too, keeping other trip inputs fixed.
    for tp, factor in TRANSPORT_PREFERENCE_FACTORS.items():
        if tp == current.get("transport_preference", "Any"): continue
        try: r=calculate_trip(dict(data,transport_preference=tp,_no_alternatives=True),destinations)
        except ValueError: continue
        if r["total_cost"]<=budget:
            options.append({"kind":"Transport preference","label":f"Choose {tp} transport", "destination":r["destination"],"total_cost":r["total_cost"],"days":r["days"],"nights":r["nights"],"travellers":r["travellers"],"remaining":r["budget_difference"],"transport_preference":tp})
    for ap, factor in ACCOMMODATION_PREFERENCE_FACTORS.items():
        if ap == current.get("accommodation_preference", "Any"): continue
        try: r=calculate_trip(dict(data,accommodation_preference=ap,_no_alternatives=True),destinations)
        except ValueError: continue
        if r["total_cost"]<=budget:
            options.append({"kind":"Accommodation preference","label":("No accommodation" if ap=="No accommodation" else f"Choose {ap} accommodation"), "destination":r["destination"],"total_cost":r["total_cost"],"days":r["days"],"nights":r["nights"],"travellers":r["travellers"],"remaining":r["budget_difference"],"accommodation_preference":ap})
    # Sort by affordability, travellers retained, days retained, then leftover amount.
    options.sort(key=lambda x: (-x["travellers"], -x["days"], -x["remaining"], x["total_cost"]))
    # Remove duplicate option labels, retaining first ranked candidate.
    seen=set(); return [o for o in options if not (o["label"] in seen or seen.add(o["label"]))][:8]


def make_itinerary(days, nights, destination):
    days=int(days); nights=int(nights)
    itinerary=[]
    for day in range(1, days+1):
        if days == 1:
            plan=["Departure from your selected city", f"Explore {destination} and nearby attractions", "Return journey"]
        elif day == 1:
            plan=["Depart from selected city", f"Travel towards {destination}", "Check-in or rest if accommodation is booked", "Local orientation / light sightseeing"]
        elif day == days:
            plan=["Breakfast and check-out", f"Morning visit in {destination} if time allows", "Return journey to departure city"]
        else:
            plan=["Breakfast", f"Explore sights and activities around {destination}", "Lunch and free time", "Return to accommodation"]
        if day <= nights and day < days: plan.append("Overnight stay (if accommodation selected)")
        itinerary.append({"day":day,"title":f"Day {day}","items":plan})
    return itinerary


def _positive(v, label, allow_zero=False):
    try: x=float(v)
    except (ValueError, TypeError): raise ValueError(f"{label} must be a number.")
    if not math.isfinite(x) or x < 0 or (x == 0 and not allow_zero): raise ValueError(f"{label} must be {'zero or greater' if allow_zero else 'greater than zero'}.")
    return x

def _positive_int(v, label, allow_zero=False):
    try: x=int(v)
    except (ValueError, TypeError): raise ValueError(f"{label} must be a whole number.")
    if str(v).strip() not in (str(x), f"{x}.0") or x < 0 or (x == 0 and not allow_zero): raise ValueError(f"{label} must be {'zero or greater' if allow_zero else 'greater than zero'}.")
    return x
