from decimal import Decimal
from datetime import date
from source.enums.EmployeeRole import EmployeeRole
from source.models.people.Employee import Employee

class Accountant(Employee):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        base_salary: Decimal,
        hire_date: date,
        department_id: str | None = None
    ):
        super().__init__(employee_id, full_name, EmployeeRole.ACCOUNTANT, base_salary, hire_date, department_id)
        self.processed_payrolls: list[str] = []
        self.processed_invoices: list[str] = []

    def process_payroll(self, payroll_id: str) -> None:
        self.processed_payrolls.append(payroll_id)

    def process_invoice(self, invoice_id: str) -> None:
        self.processed_invoices.append(invoice_id)
