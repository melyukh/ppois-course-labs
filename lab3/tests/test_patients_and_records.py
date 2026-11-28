from datetime import date, timedelta
from source.enums.PatientStatus import PatientStatus
from source.enums.DiagnosisSeverity import DiagnosisSeverity
from source.models.patients.Allergy import Allergy
from source.models.patients.InsurancePolicy import InsurancePolicy
from source.models.patients.Diagnosis import Diagnosis
from source.models.patients.Prescription import Prescription
from source.models.medical_records.MedicalRecord import MedicalRecord


def test_patient_insurance_and_allergies(patient):
    assert patient.status == PatientStatus.OUTPATIENT
    policy = InsurancePolicy("POL-123", "Ингосстрах", date.today() + timedelta(days=180))
    patient.attach_insurance(policy)
    patient.add_allergy(Allergy("Пенициллин", "Высокая", "Крапивница"))

    assert patient.insurance_policy is not None
    assert patient.insurance_policy.is_valid() is True
    assert len(patient.allergies) == 1
    assert patient.allergies[0].allergen == "Пенициллин"


def test_medical_record_diagnoses_and_prescriptions(patient, cardiologist, nurse):
    record = MedicalRecord("REC-1", patient.patient_id)
    diag = Diagnosis("D-1", "I10", "Артериальная гипертензия", cardiologist.employee_id, DiagnosisSeverity.MODERATE)
    presc = Prescription("P-1", cardiologist.employee_id, "Эналаприл", "10 мг 2 раза в день")

    record.add_diagnosis(diag)
    record.add_prescription(presc)
    presc.mark_executed(nurse.employee_id)

    assert len(record.diagnoses) == 1
    assert len(record.prescriptions) == 1
    assert presc.is_executed is True
    assert presc.executed_by == nurse.employee_id
