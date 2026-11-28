from decimal import Decimal
from datetime import date
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.models.people.Doctor import Doctor

class Radiologist(Doctor):
    def __init__(self, employee_id: str, full_name: str, base_salary: Decimal, hire_date: date, **kwargs):
        super().__init__(employee_id, full_name, DoctorSpecialization.RADIOLOGIST, base_salary, hire_date, **kwargs)

    def interpret_xray(self, patient_id: str, image_id: str) -> dict:
        return {
            "radiologist_id": self.employee_id,
            "patient_id": patient_id,
            "image_id": image_id,
            "conclusion": "Снимок обработан"
        }
