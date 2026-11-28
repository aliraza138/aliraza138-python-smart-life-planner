import json
from pathlib import Path
from utils.data_manager import DataManager
from utils.validators import positive_number, positive_int, validate_days_nights, non_empty
from utils.calculations import pkr
from services.trip_planner import TripPlanner
from services.budget_manager import MonthlyBudgetManager
from services.report_generator import ReportGenerator
from pdf.pdf_generator import PDFReportGenerator

ROOT = Path(__file__).resolve().parent

def ask_number(prompt, integer=False, zero=False):
    while True:
        try: return positive_int(input(prompt), allow_zero=zero) if integer else positive_number(input(prompt), allow_zero=zero)
        except ValueError as e: print('Invalid input:', e)

def ask_choice(prompt, options):
    while True:
        v = input(prompt).strip()
        if v in options: return v
        print('Choose one of:', ', '.join(options))

def main():
    dm = DataManager(ROOT)
    destinations = dm.load_destinations()
    trip_service = TripPlanner(destinations, dm)
    budget_service = MonthlyBudgetManager(dm)
    pdf = PDFReportGenerator(dm.reports_dir)
    while True:
        print('\n=== SMART LIFE PLANNER ===\n1. Pakistan Trip Planner\n2. Monthly Budget Manager\n3. View Previous Reports\n4. Developer Information\n5. Exit')
        choice = input('Select: ').strip()
        if choice == '1': trip_menu(trip_service, dm, pdf)
        elif choice == '2': budget_menu(budget_service, dm, pdf)
        elif choice == '3':
            files = sorted(dm.reports_dir.glob('*.pdf'))
            print('\n'.join(f.name for f in files) or 'No PDF reports yet.')
        elif choice == '4':
            try: dev = json.loads((ROOT/'config'/'developer.json').read_text())
            except (OSError, json.JSONDecodeError): dev = {'developer_name':'Ali Raza','contact':'03238763183'}
            print(f"Developer: {dev.get('developer_name','Ali Raza')} | Contact: {dev.get('contact','03238763183')}")
        elif choice == '5': print('Goodbye!'); break
        else: print('Invalid menu choice. Try again.')

def trip_menu(service, dm, pdf):
    while True:
        print('\n-- Trip Planner --\n1. Create trip\n2. Modify current confirmed trip\n3. View current trip\n4. Dynamic affordable options\n5. Generate confirmed trip PDF\n6. Back')
        c = input('Select: ').strip()
        if c == '1':
            try:
                budget = ask_number('Budget PKR: '); travellers = ask_number('Travellers: ', True)
                types = ['Mountains','Historical Places','Lakes & Nature','Any']
                preferred = ask_choice('Destination type '+str(types)+': ', types)
                matches = [d for d in service.destinations if preferred == 'Any' or d.destination_type == preferred]
                print('Available:', ', '.join(d.name for d in matches))
                dest = ask_choice('Destination: ', [d.name for d in matches])
                city = non_empty(input('Departure city: '), 'Departure city')
                days = ask_number('Days: ', True); nights = ask_number('Nights: ', True, zero=True)
                days, nights = validate_days_nights(days, nights)
                category = ask_choice('Travel category (Budget/Standard/Premium): ', ['Budget','Standard','Premium'])
                transport = non_empty(input('Transport preference (e.g. bus, car, any): '))
                lodging = ask_choice('Accommodation category (Budget/Standard/Premium): ', ['Budget','Standard','Premium'])
                plan = service.create_plan(budget, travellers, dest, city, days, nights, category, transport, lodging)
                print('Estimate:', pkr(plan.costs['total']), '|', plan.feasibility['status'])
                if plan.feasibility['status'] == 'Over Budget':
                    print('Shortage:', pkr(plan.feasibility['shortage']))
                    print('Minimum budget needed:', pkr(plan.costs['total']))
                    print('Maximum affordable travellers:', service.optimizer.max_affordable_travellers(service.get_destination(dest), budget, days, nights, category, lodging))
                    print('Feasible durations:', service.optimizer.feasible_durations(service.get_destination(dest), budget, travellers, category, lodging)[:8])
                    print('Affordable destinations:', service.optimizer.affordable_destinations(budget, travellers, days, nights, category, lodging, preferred)['options'])
                    print('Affordable preference combinations:', service.optimizer.affordable_category_options(service.get_destination(dest), budget, travellers, days, nights))
                print('Itinerary:')
                for day in plan.itinerary: print(day['day'], ' | '.join(day['activities']))
                if ask_choice('Confirm/save this plan? (y/n): ', ['y','n']) == 'y': service.confirm(plan); print('Confirmed and saved.')
                else: print('Plan not saved.')
            except (ValueError, KeyError) as e: print('Could not create plan:', e)
        elif c == '2':
            old = service.confirmed_plan
            if not old: print('No confirmed plan to modify.'); continue
            print('Enter new values or press Enter to keep current.')
            try:
                fields = {'budget':ask_optional('Budget', old.budget), 'travellers':ask_optional('Travellers',old.travellers,True), 'destination':ask_optional('Destination',old.destination), 'departure_city':ask_optional('Departure city',old.departure_city), 'days':ask_optional('Days',old.days,True), 'nights':ask_optional('Nights',old.nights,True), 'travel_category':ask_optional('Travel category',old.travel_category), 'transport_preference':ask_optional('Transport preference',old.transport_preference), 'accommodation_preference':ask_optional('Accommodation category',old.accommodation_preference)}
                new = service.propose_edit(old, **fields)
                print('Recalculated:', pkr(new.costs['total']), new.feasibility['status'])
                if ask_choice('Apply modification? (y/n): ',['y','n']) == 'y': service.confirm(new); print('Updated plan confirmed.')
                else: print('Cancelled; original confirmed plan preserved.')
            except (ValueError, KeyError) as e: print('Edit failed:',e)
        elif c == '3':
            p = service.confirmed_plan
            if not p: print('No confirmed plan.')
            else: print(ReportGenerator().trip_text(p))
        elif c == '4':
            print('Available destination options:', [d.name for d in service.destinations])
            if service.confirmed_plan:
                p=service.confirmed_plan; dest=service.get_destination(p.destination)
                print('Affordable destination alternatives:', service.optimizer.affordable_destinations(p.budget,p.travellers,p.days,p.nights,p.travel_category,p.accommodation_preference)['options'])
                print('Duration alternatives:', service.optimizer.feasible_durations(dest,p.budget,p.travellers,p.travel_category,p.accommodation_preference))
        elif c == '5':
            p=service.confirmed_plan
            if not p: print('PDF refused: no confirmed plan.'); continue
            if ask_choice('Generate trip PDF? (y/n): ',['y','n']) != 'y': print('PDF cancelled.'); continue
            try: print('Saved:', pdf.trip_pdf(p, confirmed=True))
            except ValueError as e: print(e)
        elif c == '6': return
        else: print('Invalid choice.')

def ask_optional(label, old, integer=False):
    raw=input(f'{label} [{old}]: ').strip()
    if not raw: return old
    return positive_int(raw, allow_zero=(label=='Nights')) if integer else positive_number(raw)

def budget_menu(manager, dm, pdf):
    while True:
        print('\n-- Monthly Budget --\n1. Create budget\n2. List budgets / summary\n3. Set planned category amount\n4. Add custom category\n5. Record expense\n6. Update expense\n7. Delete expense\n8. Generate budget PDF\n9. View expenses\n10. Rename/remove category\n11. Back')
        c=input('Select: ').strip()
        if c=='1':
            try:
                month=non_empty(input('Budget month (YYYY-MM): '),'Month'); total=ask_number('Available amount PKR: ')
                typ=ask_choice('Type (Home & Kitchen / Personal Finance): ',['Home & Kitchen','Personal Finance'])
                b=manager.create_budget(month,total,typ); print('Budget created with',len(b.planned),'categories.')
            except ValueError as e: print(e)
        elif c=='2':
            for i,b in enumerate(manager.budgets,1): print(i,b.month,b.budget_type,pkr(b.total_available),manager.summary(b))
        elif c in {'3','4','5','6','7','8','9','10'}:
            if not manager.budgets: print('Create a budget first.'); continue
            try: b=manager.budgets[ask_number('Budget number: ',True)-1]
            except (ValueError,IndexError): print('Invalid selection.'); continue
            try:
                if c=='3': manager.set_planned(b,ask_choice('Category: ',list(b.planned)),ask_number('Planned amount: ',zero=True)); print('Saved.')
                elif c=='4': manager.add_category(b,non_empty(input('Category name: ')),ask_number('Planned amount: ',zero=True)); print('Category added.')
                elif c=='5':
                    cat=ask_choice('Category: ',list(b.planned)); amount=ask_number('Expense amount: '); desc=input('Description: '); dt=input('Date YYYY-MM-DD (blank=today): ').strip() or None
                    e=manager.record_expense(b,amount,cat,desc,dt); print('Expense ID:',e.expense_id)
                elif c=='6':
                    eid=non_empty(input('Expense ID: ')); amount=input('New amount (blank unchanged): ').strip(); category=input('New category (blank unchanged): ').strip(); description=input('New description (blank unchanged): ').strip()
                    changes={}
                    if amount: changes['amount']=float(amount)
                    if category: changes['category']=category
                    if description: changes['description']=description
                    manager.update_expense(b,eid,**changes); print('Updated.')
                elif c=='7': manager.delete_expense(b,non_empty(input('Expense ID: '))); print('Deleted.')
                elif c=='8':
                    if ask_choice('Generate PDF now? (y/n): ',['y','n'])!='y': print('Cancelled.'); continue
                    summary=manager.summary(b); summary['actual_by_category']=summary['actual_by_category']
                    print('Saved:',pdf.budget_pdf(b,summary,confirmed=True))
                elif c=='9':
                    for expense in b.expenses: print(expense.expense_id, expense.date, expense.category, pkr(expense.amount), expense.description)
                    if not b.expenses: print('No expenses recorded yet.')
                elif c=='10':
                    action=ask_choice('Category action (rename/remove): ',['rename','remove'])
                    old=ask_choice('Category: ',list(b.planned))
                    if action=='rename': manager.update_category(b,old,non_empty(input('New category name: ')),ask_number('New planned amount (0 allowed): ',zero=True))
                    else: manager.remove_category(b,old)
                    print('Category change saved.')
            except (ValueError,KeyError,IndexError) as e: print('Action failed:',e)
        elif c=='11': return
        else: print('Invalid choice.')

if __name__ == '__main__': main()
