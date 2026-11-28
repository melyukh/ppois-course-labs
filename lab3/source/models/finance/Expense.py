from decimal import Decimal

class Expense:
    def __init__(self, expense_id: str, category: str, amount: Decimal, description: str):
        self.expense_id = expense_id
        self.category = category
        self.amount = Decimal(str(amount))
        self.description = description
