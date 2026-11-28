from collections import deque
from models.trip import TripPlan
from services.trip_calculator import TripCalculator
from services.feasibility_checker import FeasibilityChecker
from services.trip_optimizer import TripOptimizer

class TripPlanner:
    def __init__(self, destinations, data_manager=None):
        self.destinations = destinations
        self.data_manager = data_manager
        self.calculator = TripCalculator()
        self.checker = FeasibilityChecker()
        self.optimizer = TripOptimizer(destinations, self.calculator)
        self.confirmed_plan = None

    def get_destination(self, name):
        found = next((d for d in self.destinations if d.name.lower() == name.lower()), None)
        if found is None: raise ValueError('Destination not found.')
        return found

    def create_plan(self, budget, travellers, destination, departure_city, days, nights, travel_category='Standard', transport_preference='Any', accommodation_preference='Standard'):
        dest = self.get_destination(destination) if isinstance(destination, str) else destination
        costs = self.calculator.calculate(dest, travellers, days, nights, travel_category, accommodation_preference)
        itinerary = self.build_itinerary(dest.name, departure_city, days, nights)
        plan = TripPlan(budget, travellers, dest.name, departure_city, days, nights, travel_category, transport_preference, accommodation_preference, False, costs, itinerary)
        plan.feasibility = self.checker.check(costs, budget)
        return plan

    def build_itinerary(self, destination, departure_city, days, nights):
        schedule = deque()
        if days == 1:
            schedule.append({'day': 1, 'title': 'Departure, visit and return', 'activities': [f'Leave {departure_city}', f'Travel to {destination}', 'Sightseeing and planned activities', 'Return to departure city']})
            return list(schedule)
        for day in range(1, days + 1):
            if day == 1:
                activities = [f'Depart from {departure_city}', f'Transfer to {destination}', 'Check-in if overnight stay is planned', 'Local orientation and light sightseeing']
            elif day == days:
                activities = ['Breakfast and checkout if applicable', 'Final sightseeing / rest stop', f'Return journey to {departure_city}']
            else:
                activities = ['Breakfast', 'Sightseeing and destination activities', 'Meals / free time', 'Accommodation check-in or evening return']
            schedule.append({'day': day, 'title': f'Day {day}', 'activities': activities})
        return list(schedule)

    def propose_edit(self, plan, **changes):
        data = plan.to_dict()
        data.update(changes)
        return self.create_plan(**{k: data[k] for k in ('budget','travellers','destination','departure_city','days','nights','travel_category','transport_preference','accommodation_preference')})

    def confirm(self, plan):
        plan.confirmed = True
        self.confirmed_plan = plan
        if self.data_manager:
            existing = self.data_manager.load_json('trips.json', [])
            existing.append(plan.to_dict())
            self.data_manager.save_json('trips.json', existing)
        return plan
