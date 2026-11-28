from dataclasses import dataclass, field
from models.expense import Expense

@dataclass
class Budget:
    month: str
    total_available: float
    budget_type: str
    planned: dict = field(default_factory=dict)
    expenses: list = field(default_factory=list)
    custom_categories: list = field(default_factory=list)

    def add_expense(self, expense):
        if any(e.expense_id == expense.expense_id for e in self.expenses):
            raise ValueError('Duplicate expense ID.')
        self.expenses.append(expense)

    def find_expense(self, expense_id):
        return next((e for e in self.expenses if e.expense_id == expense_id), None)
