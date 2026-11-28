from datetime import date

class DischargeSummary:
    def __init__(self, summary_id: str, patient_id: str, doctor_id: str, final_diagnosis: str):
        self.summary_id = summary_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.final_diagnosis = final_diagnosis
        self.created_at = date.today()
