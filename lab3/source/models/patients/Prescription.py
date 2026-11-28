from datetime import datetime

class Prescription:
    def __init__(self, prescription_id: str, doctor_id: str, item_name: str, dosage: str, is_procedure: bool = False):
        self.prescription_id = prescription_id
        self.doctor_id = doctor_id
        self.item_name = item_name
        self.dosage = dosage
        self.is_procedure = is_procedure
        self.is_executed = False
        self.executed_by: str | None = None
        self.executed_at: datetime | None = None

    def mark_executed(self, nurse_id: str) -> None:
        self.is_executed = True
        self.executed_by = nurse_id
        self.executed_at = datetime.now()
