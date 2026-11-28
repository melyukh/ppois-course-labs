from decimal import Decimal
from datetime import date
from source.enums.EmployeeRole import EmployeeRole
from source.interfaces.ITreatable import ITreatable
from source.models.people.Employee import Employee

class Nurse(Employee, ITreatable):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        base_salary: Decimal,
        hire_date: date,
        qualification_category: str = "Первая",
        department_id: str | None = None
    ):
        super().__init__(employee_id, full_name, EmployeeRole.NURSE, base_salary, hire_date, department_id)
        self.qualification_category = qualification_category
        self.completed_procedures: list[dict] = []

    def perform_treatment(self, performer_id: str, details: str) -> None:
        self.completed_procedures.append({"nurse_id": performer_id, "details": details})

    def execute_prescription(self, patient_id: str, prescription_id: str, procedure_name: str) -> dict:
        self.perform_treatment(self.employee_id, f"Процедура '{procedure_name}' для пациента {patient_id}")
        return {
            "nurse_id": self.employee_id,
            "patient_id": patient_id,
            "prescription_id": prescription_id,
            "procedure": procedure_name,
            "status": "executed"
        }
