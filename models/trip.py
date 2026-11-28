from dataclasses import dataclass, field, asdict

@dataclass
class TripPlan:
    budget: float
    travellers: int
    destination: str
    departure_city: str
    days: int
    nights: int
    travel_category: str = 'Standard'
    transport_preference: str = 'Any'
    accommodation_preference: str = 'Standard'
    confirmed: bool = False
    costs: dict = field(default_factory=dict)
    itinerary: list = field(default_factory=list)
    feasibility: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)
