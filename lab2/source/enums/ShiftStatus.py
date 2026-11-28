from enum import Enum

class ShiftStatus(Enum):
    """Состояние смены в жизненном цикле."""
    PLANNED = "planned"            # запланирована
    IN_PROGRESS = "in_progress"    # идёт
    COMPLETED = "completed"        # отработана
    CANCELLED = "cancelled"        # отменена

    @property
    def is_final(self) -> bool:
        return self in (ShiftStatus.COMPLETED, ShiftStatus.CANCELLED)