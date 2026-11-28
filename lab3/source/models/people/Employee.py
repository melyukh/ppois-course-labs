from decimal import Decimal
from datetime import date
from source.enums.EmployeeRole import EmployeeRole
from source.interfaces.IPayable import IPayable

class Employee(IPayable):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        role: EmployeeRole,
        base_salary: Decimal,
        hire_date: date,
        department_id: str | None = None
    ):
        self.employee_id = employee_id
        self.full_name = full_name
        self.role = role
        self.base_salary = Decimal(str(base_salary))
        self.hire_date = hire_date
        self.department_id = department_id
        self._accumulated_bonus = Decimal("0.00")
        self._paid_salary = Decimal("0.00")
        self.work_shifts: list[dict] = []

    def add_shift(self, shift_date: date, hours_worked: float) -> None:
        self.work_shifts.append({"date": shift_date, "hours": hours_worked})

    def add_bonus(self, amount: Decimal) -> None:
        self._accumulated_bonus += Decimal(str(amount))

    def calculate_amount(self) -> Decimal:
        return self.base_salary + self._accumulated_bonus

    def pay(self, amount: Decimal) -> None:
        self._paid_salary += Decimal(str(amount))
        self._accumulated_bonus = Decimal("0.00")

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.employee_id} name='{self.full_name}'>"
