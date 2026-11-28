from datetime import date

class MedicalCertificate:
    def __init__(self, certificate_id: str, patient_id: str, doctor_id: str, cert_type: str, valid_until: date):
        self.certificate_id = certificate_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.cert_type = cert_type
        self.valid_until = valid_until
        self.issue_date = date.today()
        self.is_registered = True

    def is_valid(self, on_date: date | None = None) -> bool:
        check_date = on_date or date.today()
        return self.valid_until >= check_date
