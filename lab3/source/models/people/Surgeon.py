from decimal import Decimal
from datetime import date
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.models.people.Doctor import Doctor

class Surgeon(Doctor):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        base_salary: Decimal,
        hire_date: date,
        surgeries_performed: int = 0,
        license_number: str | None = None,
        license_valid_until: date | None = None,
        department_id: str | None = None
    ):
        super().__init__(
            employee_id, full_name, DoctorSpecialization.SURGEON, base_salary, hire_date,
            license_number, license_valid_until, department_id
        )
        self.surgeries_performed = surgeries_performed

    def perform_surgery(self, patient_id: str, surgery_name: str) -> dict:
        if not self.has_valid_certificate():
            from source.exceptions.InvalidMedicalLicenseError import InvalidMedicalLicenseError
            raise InvalidMedicalLicenseError("Хирург не имеет действующей лицензии")
        self.surgeries_performed += 1
        return {
            "surgeon_id": self.employee_id,
            "patient_id": patient_id,
            "surgery": surgery_name,
            "status": "completed"
        }
