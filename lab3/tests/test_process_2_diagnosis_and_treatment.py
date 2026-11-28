from source.enums.DiagnosisSeverity import DiagnosisSeverity


def test_diagnosis_prescriptions_and_nurse_execution(workflow, patient, cardiologist, nurse):
    diagnosis, prescription = workflow.diagnose_and_prescribe(
        patient=patient,
        doctor=cardiologist,
        diagnosis_id="DIAG-1",
        icd_code="I10",
        diagnosis_title="Эссенциальная гипертензия",
        prescription_id="PR-1",
        item_name="Общий анализ крови и ЭКГ",
        dosage="1 раз",
        severity=DiagnosisSeverity.MODERATE,
        is_procedure=True,
    )

    execution = workflow.execute_prescription_by_nurse(
        patient=patient,
        prescription=prescription,
        nurse=nurse,
        result_summary="Анализы взяты, ЭКГ снята",
    )

    assert execution["status"] == "executed"
    assert prescription.is_executed is True

    record = workflow.get_or_create_record(patient)
    assert diagnosis in record.diagnoses
    assert prescription in record.prescriptions
    assert any("ЭКГ снята" in log for log in record.entry_logs)
