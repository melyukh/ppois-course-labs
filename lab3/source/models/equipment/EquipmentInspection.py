from datetime import date

class EquipmentInspection:
    def __init__(self, inspection_id: str, equipment_id: str, inspector_id: str, inspection_date: date):
        self.inspection_id = inspection_id
        self.equipment_id = equipment_id
        self.inspector_id = inspector_id
        self.inspection_date = inspection_date
        self.passed = False
        self.comments = ""

    def record_result(self, passed: bool, comments: str = "") -> None:
        self.passed = passed
        self.comments = comments
