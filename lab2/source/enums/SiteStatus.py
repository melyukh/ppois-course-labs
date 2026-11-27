from enum import Enum


class SiteStatus(Enum):
    """Рабочее состояние строительного объекта."""
    PLANNED = "planned"        # работы ещё не начаты
    ACTIVE = "active"          # работы идут
    SUSPENDED = "suspended"    # приостановлен
    COMPLETED = "completed"    # завершён

    @property
    def is_final(self) -> bool:
        return self is SiteStatus.COMPLETED

    @property
    def allows_work(self) -> bool:
        return self is SiteStatus.ACTIVE