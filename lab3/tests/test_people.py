from datetime import date, timedelta
from decimal import Decimal
import pytest

from source.enums.EmployeeRole import EmployeeRole
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.models.people.Employee import Employee
from source.exceptions.InvalidMedicalLicenseError import InvalidMedicalLicenseError


def test_employee_salary_calculation_and_payment():
    emp = Employee("E-1", "Тест Сотрудник", EmployeeRole.TECHNICIAN, Decimal("40000.00"), date(2023, 1, 1))
    emp.add_shift(date(2026, 11, 1), 8.0)
    emp.add_bonus(Decimal("5000.00"))

    assert len(emp.work_shifts) == 1
    assert emp.calculate_amount() == Decimal("45000.00")

    emp.pay(Decimal("45000.00"))
    assert emp.calculate_amount() == Decimal("40000.00")


def test_doctor_license_and_specializations(cardiologist, surgeon, therapist):
    assert cardiologist.specialization == DoctorSpecialization.CARDIOLOGIST
    assert cardiologist.has_valid_certificate() is True

    ecg = cardiologist.analyze_ecg("PAT-1", "Синусовый ритм")
    assert "Синусовый ритм" in ecg["ecg_result"]

    surg = surgeon.perform_surgery("PAT-1", "Аортокоронарное шунтирование")
    assert surg["status"] == "completed"
    assert surgeon.surgeries_performed == 1

    exam = therapist.primary_examination("PAT-1", ["головная боль"])
    assert exam["therapist_id"] == therapist.employee_id


def test_doctor_expired_license_raises(cardiologist):
    expired_date = date.today() - timedelta(days=1)
    cardiologist.issue_certificate("LIC-OLD", expired_date)
    assert cardiologist.has_valid_certificate() is False

    with pytest.raises(InvalidMedicalLicenseError):
        cardiologist.conduct_consultation("PAT-1", "Попытка приёма без лицензии")


def test_nurse_and_department_head(nurse, head_doctor, accountant):
    res = nurse.execute_prescription("PAT-1", "PR-1", "Инъекция")
    assert res["status"] == "executed"
    assert len(nurse.completed_procedures) == 1

    assert head_doctor.approve_schedule("SCH-1") is True
    assert head_doctor.is_approved() is True

    accountant.process_payroll("PRL-1")
    accountant.process_invoice("INV-1")
    assert "PRL-1" in accountant.processed_payrolls
    assert "INV-1" in accountant.processed_invoices
