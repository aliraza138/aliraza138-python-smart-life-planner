from datetime import date
from uuid import uuid4
from utils.calculations import pkr

class ReportGenerator:
    def trip_text(self, plan):
        f = plan.feasibility
        lines = ['SMART LIFE PLANNER - PAKISTAN TRIP PLAN', f'Report ID: {uuid4()}', f'Generated: {date.today().isoformat()}',
          f'Destination: {plan.destination}', f'Departure city: {plan.departure_city}', f'Travellers: {plan.travellers}',
          f'Days / nights: {plan.days} / {plan.nights}', f'Transport: {plan.transport_preference}', f'Accommodation: {plan.accommodation_preference}',
          'Estimated cost breakdown:']
        for k in ('transport','accommodation','food','activities_misc','emergency','total','cost_per_person'):
            lines.append(f'{k.replace("_", " ").title()}: {pkr(plan.costs[k])}')
        lines += [f'Available budget: {pkr(plan.budget)}', f'Balance: {pkr(f["balance"])}', f'Status: {f["status"]}', 'Itinerary:']
        for d in plan.itinerary:
            lines.append(f'Day {d["day"]}: ' + '; '.join(d['activities']))
        return '\n'.join(lines)

    def budget_text(self, budget, summary):
        lines = ['SMART LIFE PLANNER - MONTHLY FINANCIAL REPORT', f'Report ID: {uuid4()}', f'Report date: {date.today().isoformat()}',
                  f'Month: {budget.month}', f'Budget type: {budget.budget_type}', f'Available: {pkr(budget.total_available)}', 'Categories:']
        for c in budget.planned:
            lines.append(f'{c}: Planned {pkr(budget.planned[c])}; Actual {pkr(summary["actual_by_category"].get(c,0))}; Difference {pkr(budget.planned[c]-summary["actual_by_category"].get(c,0))}')
        for k in ('planned_total','actual_total','remaining_balance','savings'):
            lines.append(f'{k.replace("_", " ").title()}: {pkr(summary[k])}')
        lines.append(f'Savings percentage: {summary["savings_percentage"]:.2f}%')
        lines.append('Overspending: ' + (', '.join(summary['overspending_categories']) or 'None'))
        lines.append(f'Unallocated: {pkr(summary["unallocated_amount"])}')
        return '\n'.join(lines)
