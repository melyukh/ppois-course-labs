from datetime import datetime
from source.interfaces.ISchedulable import ISchedulable

class Schedule(ISchedulable):
    def __init__(self, schedule_id: str, doctor_id: str):
        self.schedule_id = schedule_id
        self.doctor_id = doctor_id
        self.slots: list[dict] = []

    def is_available(self, start_time: datetime, end_time: datetime) -> bool:
        for slot in self.slots:
            if not (end_time <= slot['start'] or start_time >= slot['end']):
                return False
        return True

    def reserve_slot(self, start_time: datetime, end_time: datetime) -> None:
        from source.exceptions.InvalidAppointmentError import InvalidAppointmentError
        if not self.is_available(start_time, end_time):
            raise InvalidAppointmentError("Слот в расписании врача уже занят")
        self.slots.append({'start': start_time, 'end': end_time})
