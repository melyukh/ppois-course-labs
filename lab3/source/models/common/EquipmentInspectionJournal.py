from datetime import date
from source.models.equipment.MedicalEquipment import MedicalEquipment
from source.models.equipment.EquipmentMaintenance import EquipmentMaintenance
from source.enums.EquipmentStatus import EquipmentStatus


class EquipmentInspectionJournal:
    """Журнал технических проверок и обслуживания оборудования."""

    def __init__(self):
        self.inspections: list[dict] = []
        self.maintenance_orders: list[EquipmentMaintenance] = []

    def run_inspection(
        self,
        equipment: MedicalEquipment,
        inspector_id: str,
        inspection_date: date,
        passed: bool,
        notes: str = "",
        technician_id: str = "TECH-001",
    ) -> dict:
        is_ok = equipment.inspect(inspector_id, inspection_date, passed, notes)
        maintenance_order: EquipmentMaintenance | None = None
        if not is_ok:
            maintenance_order = EquipmentMaintenance(
                maintenance_id=f"MNT-{len(self.maintenance_orders) + 1:04d}",
                equipment_id=equipment.equipment_id,
                technician_id=technician_id,
                issue_description=notes or "Выявлена неисправность при проверке",
            )
            equipment.status = EquipmentStatus.UNDER_MAINTENANCE
            self.maintenance_orders.append(maintenance_order)

        entry = {
            "equipment_id": equipment.equipment_id,
            "inspector_id": inspector_id,
            "date": inspection_date,
            "passed": is_ok,
            "maintenance_order": maintenance_order,
        }
        self.inspections.append(entry)
        return entry

    def complete_repair(
        self,
        equipment: MedicalEquipment,
        maintenance_order: EquipmentMaintenance,
        completion_date: date,
        resolution: str,
    ) -> None:
        maintenance_order.complete_maintenance(completion_date, resolution)
        equipment.status = EquipmentStatus.AVAILABLE
