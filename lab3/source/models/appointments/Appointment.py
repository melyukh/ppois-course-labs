from datetime import datetime
from source.enums.AppointmentStatus import AppointmentStatus

class Appointment:
    def __init__(self, appointment_id: str, patient_id: str, doctor_id: str, date_time: datetime):
        self.appointment_id = appointment_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.date_time = date_time
        self.status = AppointmentStatus.SCHEDULED
        self.notes = ""

    def start_appointment(self) -> None:
        self.status = AppointmentStatus.IN_PROGRESS

    def complete_appointment(self, notes: str = "") -> None:
        self.status = AppointmentStatus.COMPLETED
        self.notes = notes
