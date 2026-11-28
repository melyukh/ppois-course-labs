from datetime import datetime, timedelta
import pytest

from source.enums.AppointmentStatus import AppointmentStatus
from source.models.appointments.Schedule import Schedule
from source.exceptions.InvalidAppointmentError import InvalidAppointmentError


def test_patient_appointment_booking_and_consultation(workflow, patient, cardiologist, today):
    schedule = Schedule("SCH-1", cardiologist.employee_id)
    start = datetime.combine(today + timedelta(days=1), datetime.min.time()).replace(hour=9, minute=0)
    end = start + timedelta(minutes=30)

    appointment = workflow.book_appointment(
        appointment_id="APT-1",
        patient=patient,
        doctor=cardiologist,
        schedule=schedule,
        start_time=start,
        end_time=end,
        notes="Первичный приём кардиолога",
    )
    assert appointment.status == AppointmentStatus.SCHEDULED
    assert schedule.is_available(start, end) is False

    # Повторная запись в тот же слот должна вызвать ошибку
    with pytest.raises(InvalidAppointmentError):
        workflow.book_appointment("APT-2", patient, cardiologist, schedule, start, end)

    result = workflow.conduct_appointment(appointment, cardiologist, "Жалоб нет, давление в норме")
    assert appointment.status == AppointmentStatus.COMPLETED
    assert result["doctor_id"] == cardiologist.employee_id
