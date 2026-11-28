class Bed:
    def __init__(self, bed_id: str, ward_id: str, bed_number: int):
        self.bed_id = bed_id
        self.ward_id = ward_id
        self.bed_number = bed_number
        self.is_occupied = False
        self.patient_id: str | None = None

    def assign_patient(self, patient_id: str) -> bool:
        if self.is_occupied:
            return False
        self.is_occupied = True
        self.patient_id = patient_id
        return True

    def release_patient(self) -> None:
        self.is_occupied = False
        self.patient_id = None
