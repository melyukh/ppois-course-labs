from datetime import date

class SickLeave:
    def __init__(self, sick_leave_id: str, patient_id: str, doctor_id: str, start_date: date, end_date: date):
        self.sick_leave_id = sick_leave_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.start_date = start_date
        self.end_date = end_date
        self.is_active = True

    def close(self) -> None:
        self.is_active = False
