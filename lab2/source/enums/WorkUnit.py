from enum import Enum


class WorkUnit(Enum):
    """Единица измерения объёма выполненной работы."""
    SQUARE_METERS = "m2"     # квадратные метры (кладка, штукатурка, покраска)
    CUBIC_METERS = "m3"      # кубические метры (бетон, земляные работы)
    LINEAR_METERS = "m"      # погонные метры (трубы, кабель)
    TONS = "t"               # тонны (арматура, перевозка)
    PIECES = "pcs"           # штуки (монтаж элементов)

    @property
    def symbol(self) -> str:
        return {
            WorkUnit.SQUARE_METERS: "м²",
            WorkUnit.CUBIC_METERS: "м³",
            WorkUnit.LINEAR_METERS: "м",
            WorkUnit.TONS: "т",
            WorkUnit.PIECES: "шт",
        }[self]