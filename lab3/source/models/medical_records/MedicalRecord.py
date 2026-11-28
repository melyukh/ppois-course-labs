from source.models.patients.Diagnosis import Diagnosis
from source.models.patients.Prescription import Prescription

class MedicalRecord:
    def __init__(self, record_id: str, patient_id: str):
        self.record_id = record_id
        self.patient_id = patient_id
        self.diagnoses: list[Diagnosis] = []
        self.prescriptions: list[Prescription] = []
        self.entry_logs: list[str] = []

    def add_diagnosis(self, diagnosis: Diagnosis) -> None:
        self.diagnoses.append(diagnosis)
        self.entry_logs.append(f"Диагноз поставлен: {diagnosis.title} ({diagnosis.icd_code})")

    def add_prescription(self, prescription: Prescription) -> None:
        self.prescriptions.append(prescription)
        self.entry_logs.append(f"Назначение создано: {prescription.item_name}")
