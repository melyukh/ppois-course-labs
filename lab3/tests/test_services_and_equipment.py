from datetime import date
from decimal import Decimal
import pytest

from source.enums.EquipmentStatus import EquipmentStatus
from source.models.services.ServiceCatalog import ServiceCatalog
from source.exceptions.EquipmentUnavailableError import EquipmentUnavailableError


def test_service_catalog(sample_services):
    catalog = ServiceCatalog()
    for srv in sample_services:
        catalog.add_service(srv)

    assert catalog.get_service("SRV-1").name == "Консультация кардиолога"
    assert catalog.get_service("UNKNOWN") is None


def test_equipment_inspection_and_usage(ecg_equipment):
    assert ecg_equipment.status == EquipmentStatus.AVAILABLE
    ecg_equipment.use()
    assert ecg_equipment.status == EquipmentStatus.IN_USE
    ecg_equipment.release()
    assert ecg_equipment.status == EquipmentStatus.AVAILABLE

    failed = ecg_equipment.inspect("INSP-1", date.today(), passed=False, notes="Помехи сигнала")
    assert failed is False
    assert ecg_equipment.status == EquipmentStatus.NEEDS_MAINTENANCE

    with pytest.raises(EquipmentUnavailableError):
        ecg_equipment.use()
