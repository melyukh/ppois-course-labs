from decimal import Decimal
from datetime import date
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.models.people.Doctor import Doctor

class Pediatrician(Doctor):
    def __init__(self, employee_id: str, full_name: str, base_salary: Decimal, hire_date: date, **kwargs):
        super().__init__(employee_id, full_name, DoctorSpecialization.PEDIATRICIAN, base_salary, hire_date, **kwargs)
