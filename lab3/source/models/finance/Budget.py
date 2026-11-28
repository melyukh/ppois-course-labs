from decimal import Decimal
from source.exceptions.InvalidPaymentError import InvalidPaymentError

class Budget:
    def __init__(self, department_id: str, total_budget: Decimal):
        self.department_id = department_id
        self.total_budget = Decimal(str(total_budget))
        self.spent_budget = Decimal("0.00")

    def allocate_expense(self, amount: Decimal) -> None:
        amt = Decimal(str(amount))
        if self.spent_budget + amt > self.total_budget:
            raise InvalidPaymentError("Превышен лимит бюджета отделения")
        self.spent_budget += amt

    def get_remaining(self) -> Decimal:
        return self.total_budget - self.spent_budget
