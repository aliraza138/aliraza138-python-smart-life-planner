from utils.calculations import required_rooms

class TripCalculator:
    EMERGENCY_RATE = 0.10


    def calculate(self, destination, travellers, days, nights, travel_category='Standard', accommodation_category='Standard'):
        if travellers <= 0 or days <= 0 or nights < 0 or nights > days: raise ValueError('Invalid travellers/days/nights.')
        travel_factor = destination.travel_categories.get(travel_category, 1.0)
        lodging_factor = destination.accommodation_categories.get(accommodation_category, 1.0)
        transport = destination.transport_cost_per_person * travel_factor * travellers
        rooms = required_rooms(travellers, destination.room_capacity)
        lodging = 0 if nights == 0 else destination.accommodation_cost_per_room_night * lodging_factor * rooms * nights
        food = destination.food_cost_per_person_day * travellers * days
        # Activities/misc are a per-person allowance for the whole trip, not per-day.
        activities = destination.activities_misc_per_person * travellers
        subtotal = transport + lodging + food + activities
        emergency = subtotal * self.EMERGENCY_RATE
        total = subtotal + emergency
        return {'transport': transport, 'rooms': rooms, 'accommodation': lodging, 'food': food,
                'activities_misc': activities, 'subtotal': subtotal, 'emergency': emergency,
                'total': total, 'cost_per_person': total / travellers}
