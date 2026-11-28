from datetime import date
from source.enums.EquipmentStatus import EquipmentStatus

class EquipmentMaintenance:
    def __init__(self, maintenance_id: str, equipment_id: str, technician_id: str, issue_description: str):
        self.maintenance_id = maintenance_id
        self.equipment_id = equipment_id
        self.technician_id = technician_id
        self.issue_description = issue_description
        self.start_date = date.today()
        self.end_date: date | None = None
        self.is_completed = False

    def complete_maintenance(self, completion_date: date, resolution: str) -> None:
        self.end_date = completion_date
        self.is_completed = True
