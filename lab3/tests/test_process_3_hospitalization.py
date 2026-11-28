from source.enums.PatientStatus import PatientStatus
from source.enums.HospitalizationStatus import HospitalizationStatus


def test_hospitalization_and_discharge_lifecycle(workflow, patient, cardiologist, ward_and_bed):
    ward, bed = ward_and_bed

    hosp = workflow.admit_patient(
        hospitalization_id="HOSP-1",
        patient=patient,
        ward=ward,
        bed=bed,
        attending_doctor=cardiologist,
    )
    assert hosp.status == HospitalizationStatus.ACTIVE
    assert patient.status == PatientStatus.HOSPITALIZED
    assert bed.is_occupied is True
    assert bed.patient_id == patient.patient_id
    assert ward.occupied_beds == 1

    discharge_record = workflow.discharge_patient(
        hospitalization=hosp,
        patient=patient,
        ward=ward,
        bed=bed,
        doctor=cardiologist,
        summary="Выписан с улучшением",
    )
    assert hosp.status == HospitalizationStatus.DISCHARGED
    assert patient.status == PatientStatus.DISCHARGED
    assert bed.is_occupied is False
    assert ward.occupied_beds == 0
    assert discharge_record.summary == "Выписан с улучшением"
