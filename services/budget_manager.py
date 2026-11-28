from collections import defaultdict, Counter
from datetime import date
from models.budget import Budget
from models.expense import Expense

DEFAULT_CATEGORIES = {
 'Home & Kitchen': ['Grocery','Electricity','Gas','Water','Internet','Rent','Kitchen Supplies','Medical Expenses','Transportation','Emergency Savings','Other Expenses'],
 'Personal Finance': ['Cosmetics and Personal Care','Fitness and Gym','Health and Medical','Shopping','Clothing','Food and Restaurants','Transportation','Education','Entertainment','Investments and Savings','Other Expenses']
}

class MonthlyBudgetManager:
    def __init__(self, data_manager=None):
        self.data_manager = data_manager
        self.budgets = []
        if data_manager:
            self.load()

    def create_budget(self, month, total_available, budget_type):
        if total_available <= 0: raise ValueError('Monthly amount must be greater than zero.')
        if budget_type not in DEFAULT_CATEGORIES: raise ValueError('Choose a supported budget type.')
        b = Budget(month, float(total_available), budget_type, {c: 0.0 for c in DEFAULT_CATEGORIES[budget_type]})
        self.budgets.append(b)
        self.save()
        return b

    def add_category(self, budget, category, planned=0):
        category = category.strip()
        if not category or category in budget.planned: raise ValueError('Category is empty or already exists.')
        if planned < 0: raise ValueError('Planned amount cannot be negative.')
        budget.planned[category] = float(planned)
        budget.custom_categories.append(category)
        self.save()

    def update_category(self, budget, old, new, planned=None):
        if old not in budget.planned: raise KeyError('Category does not exist.')
        if new.strip() != old and new.strip() in budget.planned: raise ValueError('Category already exists.')
        amount = budget.planned.pop(old)
        budget.planned[new.strip()] = amount if planned is None else float(planned)
        for e in budget.expenses:
            if e.category == old: e.category = new.strip()
        self.save()

    def remove_category(self, budget, category):
        if category not in budget.planned: raise KeyError('Category does not exist.')
        if any(e.category == category for e in budget.expenses): raise ValueError('Remove or reassign category expenses first.')
        del budget.planned[category]
        self.save()

    def set_planned(self, budget, category, amount):
        if category not in budget.planned: raise KeyError('Category does not exist.')
        if amount < 0: raise ValueError('Planned amount cannot be negative.')
        budget.planned[category] = float(amount)
        self.save()

    def record_expense(self, budget, amount, category, description, expense_date=None, expense_id=None):
        if category not in budget.planned: raise ValueError('Create/select a category first.')
        exp = Expense(float(amount), category, description, expense_date or date.today().isoformat(), expense_id)
        budget.add_expense(exp)
        self.save()
        return exp

    def update_expense(self, budget, expense_id, **changes):
        exp = budget.find_expense(expense_id)
        if not exp: raise KeyError('Expense not found.')
        if 'amount' in changes and float(changes['amount']) <= 0: raise ValueError('Expense amount must be positive.')
        if 'category' in changes and changes['category'] not in budget.planned: raise ValueError('Unknown category.')
        if 'amount' in changes: changes['amount'] = float(changes['amount'])
        if 'category' in changes: changes['category'] = str(changes['category']).strip()
        for k, v in changes.items(): setattr(exp, k, v)
        self.save()
        return exp

    def delete_expense(self, budget, expense_id):
        exp = budget.find_expense(expense_id)
        if not exp: raise KeyError('Expense not found.')
        budget.expenses.remove(exp)
        self.save()

    def summary(self, budget):
        actual_by_category = defaultdict(float)
        expense_counts = Counter()
        for e in budget.expenses:
            actual_by_category[e.category] += e.amount
            expense_counts[e.category] += 1
        planned_total = sum(budget.planned.values())
        actual_total = sum(e.amount for e in budget.expenses)
        overspend = {cat: actual_by_category[cat]-planned for cat, planned in budget.planned.items() if actual_by_category[cat] > planned}
        savings = budget.total_available - actual_total
        return {'planned_by_category': dict(budget.planned), 'actual_by_category': dict(actual_by_category),
                'difference_by_category': {c: budget.planned[c]-actual_by_category[c] for c in budget.planned},
                'expense_counts': dict(expense_counts), 'planned_total': planned_total, 'actual_total': actual_total,
                'remaining_balance': budget.total_available-actual_total, 'savings': savings,
                'savings_percentage': (savings / budget.total_available * 100) if budget.total_available else 0,
                'overspending_categories': overspend, 'overall_overspending': max(0, actual_total-budget.total_available),
                'unallocated_amount': budget.total_available-planned_total}

    def save(self):
        if not self.data_manager: return
        self.data_manager.save_json('budgets.json', [self._serialize(b) for b in self.budgets])

    def load(self):
        if not self.data_manager: return
        rows = self.data_manager.load_json('budgets.json', [])
        for row in rows:
            b = Budget(row['month'], row['total_available'], row['budget_type'], row.get('planned', {}), [], row.get('custom_categories', []))
            for e in row.get('expenses', []):
                try: b.expenses.append(Expense(**e))
                except (TypeError, ValueError): continue
            self.budgets.append(b)

    @staticmethod
    def _serialize(b):
        return {'month': b.month, 'total_available': b.total_available, 'budget_type': b.budget_type,
                'planned': b.planned, 'expenses': [e.to_dict() for e in b.expenses], 'custom_categories': b.custom_categories}
