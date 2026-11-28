class Ward:
    def __init__(self, ward_id: str, department_id: str, ward_number: str, total_beds: int):
        self.ward_id = ward_id
        self.department_id = department_id
        self.ward_number = ward_number
        self.total_beds = total_beds
        self.occupied_beds = 0

    def has_available_bed(self) -> bool:
        return self.occupied_beds < self.total_beds

    def occupy_bed(self) -> bool:
        if not self.has_available_bed():
            return False
        self.occupied_beds += 1
        return True

    def free_bed(self) -> None:
        if self.occupied_beds > 0:
            self.occupied_beds -= 1
