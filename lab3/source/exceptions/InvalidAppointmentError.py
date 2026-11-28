from source.exceptions.MedicalLabError import MedicalLabError

class InvalidAppointmentError(MedicalLabError):
    """Конфликт расписания, недоступный слот или некорректный статус приёма."""
    pass
