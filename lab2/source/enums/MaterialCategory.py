from enum import Enum

from lab2.source.enums.WorkUnit import WorkUnit

class MaterialCategory(Enum):
    """Категория строительного материала."""
    CONCRETE = "concrete"          # бетон и растворы
    STEEL = "steel"                # арматура и металлопрокат
    WOOD = "wood"                  # пиломатериалы
    BRICK = "brick"                # кирпич и блоки
    INSULATION = "insulation"      # утеплители
    ELECTRICAL = "electrical"      # кабель и электрика
    PLUMBING = "plumbing"          # трубы и сантехника
    FINISHING = "finishing"        # отделочные материалы

    @property
    def unit(self) -> WorkUnit:
        """В чём обычно измеряется материал этой категории."""
        return {
            MaterialCategory.CONCRETE: WorkUnit.CUBIC_METERS,
            MaterialCategory.STEEL: WorkUnit.TONS,
            MaterialCategory.WOOD: WorkUnit.CUBIC_METERS,
            MaterialCategory.BRICK: WorkUnit.PIECES,
            MaterialCategory.INSULATION: WorkUnit.SQUARE_METERS,
            MaterialCategory.ELECTRICAL: WorkUnit.LINEAR_METERS,
            MaterialCategory.PLUMBING: WorkUnit.LINEAR_METERS,
            MaterialCategory.FINISHING: WorkUnit.SQUARE_METERS,
        }[self]
