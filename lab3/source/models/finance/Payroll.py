from decimal import Decimal
from source.enums.ShiftStatus import ShiftStatus
from source.interfaces.IApprovable import IApprovable

class Payroll(IApprovable):
    def __init__(self, payroll_id: str, employee_id: str, period: str, calculated_salary: Decimal):
        self.payroll_id = payroll_id
        self.employee_id = employee_id
        self.period = period
        self.calculated_salary = Decimal(str(calculated_salary))
        self._approved = False
        self.is_paid = False

    def approve(self, approver_id: str) -> None:
        self._approved = True

    def is_approved(self) -> bool:
        return self._approved

    def mark_paid(self) -> None:
        self.is_paid = True
