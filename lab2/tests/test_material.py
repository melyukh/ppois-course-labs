import pytest

from lab2.source.enums.MaterialCategory import MaterialCategory
from lab2.source.enums.WorkUnit import WorkUnit
from lab2.source.models.resources.Material import Material


def make_material():
    return Material(
        "MAT-001",
        "Арматура А500",
        MaterialCategory.STEEL,
        72_500.0,
        "Арматура для монолитных конструкций",
    )


def test_material_properties_and_category_default_unit():
    material = make_material()

    assert material.material_id == "MAT-001"
    assert material.name == "Арматура А500"
    assert material.category is MaterialCategory.STEEL
    assert material.unit is WorkUnit.TONS
    assert material.unit_price == 72_500.0
    assert material.description == "Арматура для монолитных конструкций"


def test_material_price_can_be_updated():
    material = make_material()
    material.update_price(75_000)

    assert material.unit_price == 75_000.0


def test_material_can_override_default_unit():
    material = Material(
        "MAT-002",
        "Кабель",
        MaterialCategory.ELECTRICAL,
        120,
        unit=WorkUnit.LINEAR_METERS,
    )
    assert material.unit is WorkUnit.LINEAR_METERS


def test_material_identity_is_based_on_material_id():
    first = make_material()
    second = Material(
        "MAT-001", "Другое название", MaterialCategory.STEEL, 80_000
    )

    assert first == second
    assert len({first, second}) == 1


@pytest.mark.parametrize(
    "material_id,name,category,price",
    [
        (" ", "Цемент", MaterialCategory.CONCRETE, 100),
        ("MAT-X", " ", MaterialCategory.CONCRETE, 100),
        ("MAT-X", "Цемент", MaterialCategory.CONCRETE, -1),
    ],
)
def test_material_rejects_invalid_values(material_id, name, category, price):
    with pytest.raises((ValueError, TypeError)):
        Material(material_id, name, category, price)


def test_material_rejects_invalid_updated_price():
    material = make_material()
    with pytest.raises((ValueError, TypeError)):
        material.update_price(-10)
