from decimal import Decimal
from datetime import date
from source.enums.EmployeeRole import EmployeeRole
from source.interfaces.IApprovable import IApprovable
from source.models.people.Doctor import Doctor
from source.enums.DoctorSpecialization import DoctorSpecialization

class DepartmentHead(Doctor, IApprovable):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        specialization: DoctorSpecialization,
        base_salary: Decimal,
        hire_date: date,
        managed_department_id: str,
        license_number: str | None = None,
        license_valid_until: date | None = None
    ):
        super().__init__(
            employee_id, full_name, specialization, base_salary, hire_date,
            license_number, license_valid_until, managed_department_id
        )
        self.role = EmployeeRole.DEPARTMENT_HEAD
        self.managed_department_id = managed_department_id
        self.approved_items: list[str] = []

    def approve(self, approver_id: str) -> None:
        self.approved_items.append(approver_id)

    def is_approved(self) -> bool:
        return len(self.approved_items) > 0

    def approve_schedule(self, schedule_id: str) -> bool:
        self.approve(schedule_id)
        return True
