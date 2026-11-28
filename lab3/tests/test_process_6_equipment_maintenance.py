from datetime import date
from source.enums.EquipmentStatus import EquipmentStatus


def test_equipment_inspection_failure_repair_and_return_to_service(equipment_journal, ecg_equipment, today):
    result = equipment_journal.run_inspection(
        equipment=ecg_equipment,
        inspector_id="INSP-10",
        inspection_date=today,
        passed=False,
        notes="Неисправен блок питания",
        technician_id="TECH-5",
    )
    assert result["passed"] is False
    assert ecg_equipment.status == EquipmentStatus.UNDER_MAINTENANCE
    maintenance_order = result["maintenance_order"]
    assert maintenance_order is not None
    assert maintenance_order.is_completed is False

    equipment_journal.complete_repair(
        equipment=ecg_equipment,
        maintenance_order=maintenance_order,
        completion_date=date.today(),
        resolution="Заменён блок питания, проведена калибровка",
    )
    assert maintenance_order.is_completed is True
    assert ecg_equipment.status == EquipmentStatus.AVAILABLE
