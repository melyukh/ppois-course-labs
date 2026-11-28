from datetime import timedelta
import pytest

from source.enums.DiagnosisSeverity import DiagnosisSeverity
from source.exceptions.InvalidTreatmentError import InvalidTreatmentError


def test_medical_certificate_issuance_requires_history_and_diagnosis(workflow, patient, cardiologist, future_date):
    # Без диагноза и истории справка выдаваться не должна
    with pytest.raises(InvalidTreatmentError):
        workflow.issue_medical_certificate(
            certificate_id="CERT-ERR",
            patient=patient,
            doctor=cardiologist,
            cert_type="Справка для бассейна",
            valid_until=future_date,
        )

    workflow.diagnose_and_prescribe(
        patient=patient,
        doctor=cardiologist,
        diagnosis_id="DIAG-10",
        icd_code="Z00.0",
        diagnosis_title="Общий медицинский осмотр",
        prescription_id="PR-10",
        item_name="Наблюдение",
        dosage="-",
        severity=DiagnosisSeverity.MILD,
    )

    cert = workflow.issue_medical_certificate(
        certificate_id="CERT-001",
        patient=patient,
        doctor=cardiologist,
        cert_type="Справка о допуске",
        valid_until=future_date,
    )
    assert cert.certificate_id == "CERT-001"
    assert cert.is_valid() is True
    assert cert in workflow.certificates
