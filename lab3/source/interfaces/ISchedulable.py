from abc import ABC, abstractmethod
from datetime import datetime

class ISchedulable(ABC):
    @abstractmethod
    def is_available(self, start_time: datetime, end_time: datetime) -> bool:
        """Проверить доступность в заданный интервал времени."""
        pass

    @abstractmethod
    def reserve_slot(self, start_time: datetime, end_time: datetime) -> None:
        """Забронировать слот в расписании."""
        pass
