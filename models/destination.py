from dataclasses import dataclass

@dataclass
class Destination:
    name: str
    region: str
    destination_type: str
    transport_cost_per_person: float
    accommodation_cost_per_room_night: float
    food_cost_per_person_day: float
    activities_misc_per_person: float
    room_capacity: int
    travel_categories: dict
    accommodation_categories: dict

    @classmethod
    def from_dict(cls, d):
        return cls(**d)
