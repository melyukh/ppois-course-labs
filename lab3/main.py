from datetime import date, datetime, timedelta
from decimal import Decimal

from source.enums.DoctorSpecialization import DoctorSpecialization
from source.enums.DepartmentType import DepartmentType
from source.models.people.Cardiologist import Cardiologist
from source.models.people.Nurse import Nurse
from source.models.people.Accountant import Accountant
from source.models.people.DepartmentHead import DepartmentHead
from source.models.patients.Patient import Patient
from source.models.appointments.Schedule import Schedule
from source.models.departments.Department import Department
from source.models.departments.Ward import Ward
from source.models.hospitalization.Bed import Bed
from source.models.services.Consultation import Consultation
from source.models.services.LaboratoryTest import LaboratoryTest
from source.models.equipment.DiagnosticEquipment import DiagnosticEquipment
from source.models.common.CertificateRegistry import CertificateRegistry
from source.models.common.EquipmentInspectionJournal import EquipmentInspectionJournal
from source.models.common.HospitalWorkflowService import HospitalWorkflowService


def run_demo() -> None:
    today = date.today()
    future_date = today + timedelta(days=365)

    # Инициализация реестров и сервиса процессов
    cert_registry = CertificateRegistry()
    equipment_journal = EquipmentInspectionJournal()
    workflow = HospitalWorkflowService()

    # Персонал и отделение кардиологии
    head_doctor = DepartmentHead(
        employee_id="EMP-HEAD-1",
        full_name="Смирнов Алексей Викторович",
        specialization=DoctorSpecialization.CARDIOLOGIST,
        base_salary=Decimal("120000.00"),
        hire_date=date(2020, 1, 10),
        managed_department_id="DEPT-CARDIO",
    )
    cert_registry.register_certificate(head_doctor, "LIC-HEAD-001", future_date)

    cardiologist = Cardiologist(
        employee_id="EMP-DOC-1",
        full_name="Орлова Елена Сергеевна",
        base_salary=Decimal("95000.00"),
        hire_date=date(2021, 3, 15),
        department_id="DEPT-CARDIO",
    )
    cert_registry.register_certificate(cardiologist, "LIC-CARD-101", future_date)

    nurse = Nurse(
        employee_id="EMP-NUR-1",
        full_name="Волкова Мария Ивановна",
        base_salary=Decimal("52000.00"),
        hire_date=date(2022, 5, 1),
        department_id="DEPT-CARDIO",
    )
    accountant = Accountant(
        employee_id="EMP-ACC-1",
        full_name="Морозова Анна Павловна",
        base_salary=Decimal("70000.00"),
        hire_date=date(2019, 9, 1),
    )

    cardio_dept = Department("DEPT-CARDIO", "Кардиологическое отделение", DepartmentType.CARDIOLOGY, head_doctor.employee_id)
    cardio_dept.add_employee(head_doctor.employee_id)
    cardio_dept.add_employee(cardiologist.employee_id)
    cardio_dept.add_employee(nurse.employee_id)

    patient = Patient("PAT-001", "Иванов Дмитрий Петрович", date(1988, 4, 12), "AB1234567")

    # 1. Запись к врачу и консультация
    schedule = Schedule("SCH-DOC-1", cardiologist.employee_id)
    slot_start = datetime.combine(today + timedelta(days=1), datetime.min.time()).replace(hour=10, minute=0)
    slot_end = slot_start + timedelta(minutes=30)
    appointment = workflow.book_appointment("APT-001", patient, cardiologist, schedule, slot_start, slot_end, "Боли в груди")
    workflow.conduct_appointment(appointment, cardiologist, "Проведён осмотр и снята ЭКГ")

    # 2. Диагностика и лечение
    diagnosis, prescription = workflow.diagnose_and_prescribe(
        patient=patient,
        doctor=cardiologist,
        diagnosis_id="DIAG-001",
        icd_code="I20.9",
        diagnosis_title="Стенокардия неуточнённая",
        prescription_id="PR-001",
        item_name="Суточное мониторирование ЭКГ и общий анализ крови",
        dosage="1 раз",
        is_procedure=True,
    )
    workflow.execute_prescription_by_nurse(patient, prescription, nurse, "Показатели в пределах нормы")

    # 3. Госпитализация и выписка
    ward = Ward("WARD-301", cardio_dept.department_id, "301", total_beds=4)
    bed = Bed("BED-301-1", ward.ward_id, bed_number=1)
    hosp = workflow.admit_patient("HOSP-001", patient, ward, bed, cardiologist)
    workflow.discharge_patient(hosp, patient, ward, bed, cardiologist, "Состояние стабилизировано")

    # 4. Счёт и частичная/полная оплата
    services = [
        Consultation("SRV-1", "Консультация кардиолога", Decimal("2500.00"), "C-01", "cardiologist"),
        LaboratoryTest("SRV-2", "Лабораторный анализ крови", Decimal("1500.00"), "L-02", processing_days=1),
    ]
    invoice = workflow.issue_invoice_from_services("BILL-001", "INV-001", patient, services, accountant)
    workflow.pay_invoice("INV-001", "PAY-001", Decimal("2000.00"), patient.full_name, accountant)
    workflow.pay_invoice("INV-001", "PAY-002", Decimal("2000.00"), patient.full_name, accountant)

    # 5. Смены и начисление зарплаты
    cardiologist.add_shift(today, 8.0)
    cardiologist.add_bonus(Decimal("5000.00"))
    payroll = workflow.create_and_pay_payroll("PRL-001", cardiologist, "2026-11", head_doctor, accountant)

    # 6. Проверка оборудования, поломка и ремонт
    ecg_device = DiagnosticEquipment("EQ-ECG-1", "Электрокардиограф ЭК12Т", "SN-998877", cardio_dept.department_id, "ECG")
    inspection_res = equipment_journal.run_inspection(ecg_device, "INSP-1", today, passed=False, notes="Сбой термопечати")
    if inspection_res["maintenance_order"] is not None:
        equipment_journal.complete_repair(ecg_device, inspection_res["maintenance_order"], today, "Заменён термоэлемент")

    # 7. Выдача медицинской справки
    certificate = workflow.issue_medical_certificate("CERT-001", patient, cardiologist, "Справка о состоянии здоровья", future_date)

    print("Демонстрация завершена. Статус счёта:", invoice.status, "| Выплата:", payroll.is_paid, "| Справка:", certificate.certificate_id)


if __name__ == "__main__":
    run_demo()
