from source.models.hospitalization.Bed import Bed


def test_ward_and_bed_allocation(ward_and_bed, patient):
    ward, bed = ward_and_bed
    assert ward.has_available_bed() is True
    assert bed.assign_patient(patient.patient_id) is True
    assert ward.occupy_bed() is True
    assert ward.occupied_beds == 1

    bed2 = Bed("BED-301-2", ward.ward_id, bed_number=2)
    assert bed2.assign_patient("PAT-002") is True
    assert ward.occupy_bed() is True
    assert ward.has_available_bed() is False

    bed.release_patient()
    ward.free_bed()
    assert ward.has_available_bed() is True
    assert bed.is_occupied is False
