from datetime import date
from source.enums.PatientStatus import PatientStatus
from source.models.patients.InsurancePolicy import InsurancePolicy
from source.models.patients.Allergy import Allergy

class Patient:
    def __init__(self, patient_id: str, full_name: str, birth_date: date, passport_num: str):
        self.patient_id = patient_id
        self.full_name = full_name
        self.birth_date = birth_date
        self.passport_num = passport_num
        self.status = PatientStatus.OUTPATIENT
        self.insurance_policy: InsurancePolicy | None = None
        self.allergies: list[Allergy] = []
        self.medical_history_id: str | None = None

    def attach_insurance(self, policy: InsurancePolicy) -> None:
        self.insurance_policy = policy

    def add_allergy(self, allergy: Allergy) -> None:
        self.allergies.append(allergy)
