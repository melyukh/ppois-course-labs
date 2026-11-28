from lab2.source.enums.MaterialCategory import MaterialCategory
from lab2.source.enums.WorkUnit import WorkUnit


class Material:
    """Строительный материал с категорией, единицей измерения и ценой."""

    def __init__(
        self,
        material_id: str,
        name: str,
        category: MaterialCategory,
        unit_price: float,
        description: str = "",
        unit: WorkUnit | None = None,
    ) -> None:
        if not isinstance(material_id, str) or not material_id.strip():
            raise ValueError("Идентификатор материала не может быть пустым")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Название материала не может быть пустым")
        if not isinstance(category, MaterialCategory):
            raise TypeError("Категория должна быть значением MaterialCategory")
        if isinstance(unit_price, bool) or not isinstance(unit_price, (int, float)):
            raise TypeError("Цена за единицу должна быть числом")
        if unit_price < 0:
            raise ValueError("Цена за единицу не может быть отрицательной")
        if not isinstance(description, str):
            raise TypeError("Описание должно быть строкой")
        if unit is not None and not isinstance(unit, WorkUnit):
            raise TypeError("Единица измерения должна быть значением WorkUnit")

        self._material_id = material_id.strip()
        self._name = name.strip()
        self._category = category
        self._unit = unit or category.unit
        self._unit_price = float(unit_price)
        self._description = description.strip()

    @property
    def material_id(self) -> str:
        return self._material_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def category(self) -> MaterialCategory:
        return self._category

    @property
    def unit(self) -> WorkUnit:
        return self._unit

    @property
    def unit_price(self) -> float:
        return round(self._unit_price, 2)

    @property
    def description(self) -> str:
        return self._description

    def update_price(self, new_price: float) -> None:
        if isinstance(new_price, bool) or not isinstance(new_price, (int, float)):
            raise TypeError("Цена за единицу должна быть числом")
        if new_price < 0:
            raise ValueError("Цена за единицу не может быть отрицательной")
        self._unit_price = float(new_price)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Material) and self._material_id == other._material_id

    def __hash__(self) -> int:
        return hash((Material, self._material_id))

    def __repr__(self) -> str:
        return f"Material({self._material_id!r}, {self._name!r}, {self._category.value!r})"
