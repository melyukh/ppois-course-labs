from datetime import date

class DischargeRecord:
    def __init__(self, record_id: str, hospitalization_id: str, doctor_id: str, summary: str):
        self.record_id = record_id
        self.hospitalization_id = hospitalization_id
        self.doctor_id = doctor_id
        self.summary = summary
        self.discharge_date = date.today()
