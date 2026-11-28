from datetime import datetime

class DoctorAvailability:
    def __init__(self, doctor_id: str, available_from: datetime, available_until: datetime):
        self.doctor_id = doctor_id
        self.available_from = available_from
        self.available_until = available_until
