from decimal import Decimal
from datetime import date
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.models.people.Doctor import Doctor

class Therapist(Doctor):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        base_salary: Decimal,
        hire_date: date,
        license_number: str | None = None,
        license_valid_until: date | None = None,
        department_id: str | None = None
    ):
        super().__init__(
            employee_id, full_name, DoctorSpecialization.THERAPIST, base_salary, hire_date,
            license_number, license_valid_until, department_id
        )

    def primary_examination(self, patient_id: str, complaints: list[str]) -> dict:
        return {
            "therapist_id": self.employee_id,
            "patient_id": patient_id,
            "complaints": complaints,
            "recommendation": "Направлен на первичные анализы"
        }
