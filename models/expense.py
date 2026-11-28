from dataclasses import dataclass, asdict
from datetime import date
import uuid

@dataclass
class Expense:
    amount: float
    category: str
    description: str
    date: str
    expense_id: str = None

    def __post_init__(self):
        if not self.expense_id:
            self.expense_id = str(uuid.uuid4())
        if self.amount <= 0:
            raise ValueError('Expense amount must be greater than zero.')
        if not self.category.strip():
            raise ValueError('Expense category cannot be empty.')
        if not self.date:
            self.date = date.today().isoformat()

    def to_dict(self):
        return asdict(self)
