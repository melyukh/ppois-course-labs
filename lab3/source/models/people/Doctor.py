from decimal import Decimal
from datetime import date
from source.enums.EmployeeRole import EmployeeRole
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.interfaces.ICertifiable import ICertifiable
from source.interfaces.ISchedulable import ISchedulable
from source.models.people.Employee import Employee
from source.exceptions.InvalidMedicalLicenseError import InvalidMedicalLicenseError

class Doctor(Employee, ICertifiable, ISchedulable):
    def __init__(
        self,
        employee_id: str,
        full_name: str,
        specialization: DoctorSpecialization,
        base_salary: Decimal,
        hire_date: date,
        license_number: str | None = None,
        license_valid_until: date | None = None,
        department_id: str | None = None
    ):
        super().__init__(employee_id, full_name, EmployeeRole.DOCTOR, base_salary, hire_date, department_id)
        self.specialization = specialization
        self.license_number = license_number
        self.license_valid_until = license_valid_until
        self.schedule_slots: list[dict] = []
        self.consultation_count = 0

    def issue_certificate(self, cert_number: str, valid_until: date) -> None:
        self.license_number = cert_number
        self.license_valid_until = valid_until

    def has_valid_certificate(self, on_date: date | None = None) -> bool:
        if not self.license_number or not self.license_valid_until:
            return False
        check_date = on_date or date.today()
        return self.license_valid_until >= check_date

    def is_available(self, start_time, end_time) -> bool:
        if not self.has_valid_certificate():
            return False
        for slot in self.schedule_slots:
            if not (end_time <= slot['start'] or start_time >= slot['end']):
                return False
        return True

    def reserve_slot(self, start_time, end_time) -> None:
        if not self.is_available(start_time, end_time):
            raise InvalidMedicalLicenseError("Врач недоступен или лицензия недействительна")
        self.schedule_slots.append({'start': start_time, 'end': end_time})

    def conduct_consultation(self, patient_id: str, notes: str = "") -> dict:
        if not self.has_valid_certificate():
            raise InvalidMedicalLicenseError(f"У врача {self.full_name} недействительна лицензия")
        self.consultation_count += 1
        return {
            "doctor_id": self.employee_id,
            "patient_id": patient_id,
            "specialization": self.specialization,
            "notes": notes
        }
