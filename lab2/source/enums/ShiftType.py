from enum import Enum

class ShiftType(Enum):
    """Тип смены: определяет, как она оплачивается."""
    REGULAR = "regular"        # обычная
    OVERTIME = "overtime"      # сверхурочная
    NIGHT = "night"            # ночная
    WEEKEND = "weekend"        # выходной день
    HOLIDAY = "holiday"        # праздничный день