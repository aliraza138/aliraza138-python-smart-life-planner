from collections import Counter
from services.trip_calculator import TripCalculator
from services.feasibility_checker import FeasibilityChecker

class TripOptimizer:
    def __init__(self, destinations, calculator=None):
        self.destinations = destinations
        self.calculator = calculator or TripCalculator()
        self.checker = FeasibilityChecker()

    def affordable_destinations(self, budget, travellers, days, nights, travel_category, accommodation_category, preferred_type='Any'):
        results = []
        for dest in self.destinations:
            costs = self.calculator.calculate(dest, travellers, days, nights, travel_category, accommodation_category)
            if costs['total'] <= budget:
                results.append({'destination': dest.name, 'destination_type': dest.destination_type, 'costs': costs,
                               'remaining': budget - costs['total',] if False else budget - costs['total']})
        type_counts = Counter(r['destination_type'] for r in results)
        results.sort(key=lambda r: (r['destination_type'] != preferred_type if preferred_type != 'Any' else False,
                                   r['costs']['total'], -r['remaining']))
        return {'options': results, 'affordable_type_counts': dict(type_counts)}

    def max_affordable_travellers(self, destination, budget, days, nights, travel_category, accommodation_category, cap=100):
        feasible = 0
        for count in range(1, cap + 1):
            if self.calculator.calculate(destination, count, days, nights, travel_category, accommodation_category)['total'] <= budget:
                feasible = count
            else: break
        return feasible

    def feasible_durations(self, destination, budget, travellers, travel_category, accommodation_category, max_days=30):
        options = []
        for days in range(1, max_days + 1):
            for nights in range(days + 1):
                cost = self.calculator.calculate(destination, travellers, days, nights, travel_category, accommodation_category)['total']
                if cost <= budget: options.append({'days': days, 'nights': nights, 'total': cost, 'remaining': budget-cost})
        options.sort(key=lambda o: (-o['days'], o['total'], -o['remaining']))
        return options

    def affordable_category_options(self, destination, budget, travellers, days, nights):
        results = []
        for travel in destination.travel_categories:
            for lodging in destination.accommodation_categories:
                cost = self.calculator.calculate(destination, travellers, days, nights, travel, lodging)
                if cost['total'] <= budget:
                    results.append({'travel_category': travel, 'accommodation_category': lodging, 'costs': cost, 'remaining': budget-cost['total']})
        results.sort(key=lambda x: (x['costs']['total'], -x['remaining']))
        return results
