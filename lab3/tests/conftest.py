from datetime import date, timedelta
from decimal import Decimal
import pytest

from source.enums.DoctorSpecialization import DoctorSpecialization
from source.enums.DepartmentType import DepartmentType
from source.models.people.Cardiologist import Cardiologist
from source.models.people.Surgeon import Surgeon
from source.models.people.Therapist import Therapist
from source.models.people.Nurse import Nurse
from source.models.people.Accountant import Accountant
from source.models.people.DepartmentHead import DepartmentHead
from source.models.patients.Patient import Patient
from source.models.departments.Department import Department
from source.models.departments.Ward import Ward
from source.models.hospitalization.Bed import Bed
from source.models.services.Consultation import Consultation
from source.models.services.LaboratoryTest import LaboratoryTest
from source.models.services.MedicalProcedure import MedicalProcedure
from source.models.equipment.DiagnosticEquipment import DiagnosticEquipment
from source.models.common.CertificateRegistry import CertificateRegistry
from source.models.common.EquipmentInspectionJournal import EquipmentInspectionJournal
from source.models.common.ApprovalRegistry import ApprovalRegistry
from source.models.common.PaymentLedger import PaymentLedger
from source.models.common.HospitalWorkflowService import HospitalWorkflowService


@pytest.fixture
def today():
    return date.today()


@pytest.fixture
def future_date(today):
    return today + timedelta(days=365)


@pytest.fixture
def cert_registry():
    return CertificateRegistry()


@pytest.fixture
def equipment_journal():
    return EquipmentInspectionJournal()


@pytest.fixture
def approval_registry():
    return ApprovalRegistry()


@pytest.fixture
def payment_ledger():
    return PaymentLedger()


@pytest.fixture
def workflow(payment_ledger):
    return HospitalWorkflowService(payment_ledger=payment_ledger)


@pytest.fixture
def head_doctor(cert_registry, future_date):
    head = DepartmentHead(
        employee_id="EMP-HEAD-1",
        full_name="Смирнов Алексей Викторович",
        specialization=DoctorSpecialization.CARDIOLOGIST,
        base_salary=Decimal("120000.00"),
        hire_date=date(2020, 1, 10),
        managed_department_id="DEPT-CARDIO",
    )
    cert_registry.register_certificate(head, "LIC-HEAD-001", future_date)
    return head


@pytest.fixture
def cardiologist(cert_registry, future_date):
    doc = Cardiologist(
        employee_id="EMP-CARD-1",
        full_name="Орлова Елена Сергеевна",
        base_salary=Decimal("95000.00"),
        hire_date=date(2021, 3, 15),
        department_id="DEPT-CARDIO",
    )
    cert_registry.register_certificate(doc, "LIC-CARD-101", future_date)
    return doc


@pytest.fixture
def surgeon(cert_registry, future_date):
    doc = Surgeon(
        employee_id="EMP-SURG-1",
        full_name="Громов Игорь Николаевич",
        base_salary=Decimal("130000.00"),
        hire_date=date(2019, 6, 1),
        department_id="DEPT-SURG",
    )
    cert_registry.register_certificate(doc, "LIC-SURG-201", future_date)
    return doc


@pytest.fixture
def therapist(cert_registry, future_date):
    doc = Therapist(
        employee_id="EMP-THER-1",
        full_name="Соколова Ольга Дмитриевна",
        base_salary=Decimal("80000.00"),
        hire_date=date(2022, 2, 10),
        department_id="DEPT-THER",
    )
    cert_registry.register_certificate(doc, "LIC-THER-301", future_date)
    return doc


@pytest.fixture
def nurse():
    return Nurse(
        employee_id="EMP-NUR-1",
        full_name="Волкова Мария Ивановна",
        base_salary=Decimal("52000.00"),
        hire_date=date(2022, 5, 1),
        department_id="DEPT-CARDIO",
    )


@pytest.fixture
def accountant():
    return Accountant(
        employee_id="EMP-ACC-1",
        full_name="Морозова Анна Павловна",
        base_salary=Decimal("70000.00"),
        hire_date=date(2019, 9, 1),
    )


@pytest.fixture
def patient():
    return Patient(
        patient_id="PAT-001",
        full_name="Иванов Дмитрий Петрович",
        birth_date=date(1988, 4, 12),
        passport_num="AB1234567",
    )


@pytest.fixture
def cardio_department(head_doctor, cardiologist, nurse):
    dept = Department("DEPT-CARDIO", "Кардиологическое отделение", DepartmentType.CARDIOLOGY, head_doctor.employee_id)
    dept.add_employee(head_doctor.employee_id)
    dept.add_employee(cardiologist.employee_id)
    dept.add_employee(nurse.employee_id)
    return dept


@pytest.fixture
def ward_and_bed(cardio_department):
    ward = Ward("WARD-301", cardio_department.department_id, "301", total_beds=2)
    bed = Bed("BED-301-1", ward.ward_id, bed_number=1)
    return ward, bed


@pytest.fixture
def sample_services():
    return [
        Consultation("SRV-1", "Консультация кардиолога", Decimal("2500.00"), "C-01", "cardiologist"),
        LaboratoryTest("SRV-2", "Общий анализ крови", Decimal("1200.00"), "L-02", processing_days=1),
        MedicalProcedure("SRV-3", "Суточное мониторирование ЭКГ", Decimal("3300.00"), "P-03", duration_minutes=60),
    ]


@pytest.fixture
def ecg_equipment(cardio_department):
    return DiagnosticEquipment(
        equipment_id="EQ-ECG-1",
        name="Электрокардиограф ЭК12Т",
        serial_number="SN-998877",
        department_id=cardio_department.department_id,
        modality="ECG",
    )
