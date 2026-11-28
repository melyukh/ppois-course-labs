from datetime import date
from source.enums.EquipmentStatus import EquipmentStatus
from source.interfaces.IInspectable import IInspectable
from source.exceptions.EquipmentUnavailableError import EquipmentUnavailableError

class MedicalEquipment(IInspectable):
    def __init__(self, equipment_id: str, name: str, serial_number: str, department_id: str):
        self.equipment_id = equipment_id
        self.name = name
        self.serial_number = serial_number
        self.department_id = department_id
        self.status = EquipmentStatus.AVAILABLE
        self.last_inspection_date: date | None = None
        self.inspection_history: list[dict] = []

    def inspect(self, inspector_id: str, inspection_date: date, passed: bool, notes: str = "") -> bool:
        self.last_inspection_date = inspection_date
        record = {
            "inspector_id": inspector_id,
            "date": inspection_date,
            "passed": passed,
            "notes": notes
        }
        self.inspection_history.append(record)
        if not passed:
            self.status = EquipmentStatus.NEEDS_MAINTENANCE
        else:
            if self.status == EquipmentStatus.NEEDS_MAINTENANCE:
                self.status = EquipmentStatus.AVAILABLE
        return passed

    def use(self) -> None:
        if self.status != EquipmentStatus.AVAILABLE:
            raise EquipmentUnavailableError(f"Оборудование {self.name} нецелесообразно использовать (статус: {self.status})")
        self.status = EquipmentStatus.IN_USE

    def release(self) -> None:
        if self.status == EquipmentStatus.IN_USE:
            self.status = EquipmentStatus.AVAILABLE
