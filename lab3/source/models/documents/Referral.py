from datetime import date

class Referral:
    def __init__(self, referral_id: str, patient_id: str, issuing_doctor_id: str, target_specialization: str):
        self.referral_id = referral_id
        self.patient_id = patient_id
        self.issuing_doctor_id = issuing_doctor_id
        self.target_specialization = target_specialization
        self.created_at = date.today()
