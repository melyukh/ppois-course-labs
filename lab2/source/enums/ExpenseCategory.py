from enum import Enum


class ExpenseCategory(Enum):
    """Статья расходов по объекту."""
    LABOR = "labor"                # оплата труда
    MATERIALS = "materials"        # материалы
    EQUIPMENT = "equipment"        # оборудование и техника
    SUBCONTRACT = "subcontract"    # подрядчики
    TRANSPORT = "transport"        # транспорт и доставка
    SAFETY = "safety"              # охрана труда
    OTHER = "other"                # прочее

    @property
    def is_direct(self) -> bool:
        """Прямые затраты, которые напрямую идут в стоимость работ."""
        return self in (
            ExpenseCategory.LABOR,
            ExpenseCategory.MATERIALS,
            ExpenseCategory.EQUIPMENT,
            ExpenseCategory.SUBCONTRACT,
        )
