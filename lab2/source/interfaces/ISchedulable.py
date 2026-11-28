from typing import Protocol, List
from lab2.source.models.construction.Shift import Shift

class ISchedulable(Protocol):
    @property
    def shifts(self) -> List[Shift]:
        """Возвращает копию списка смен"""
        ...

    @property
    def hours_per_week(self) -> int:
        """Возвращает количество часов в неделю, нужен для сверки количества сверхурочных"""
        ...

    def worked_hours(self, period) -> int:
        """Возвращает количество часов за период"""
        ...

    def overpayed_hours(self, period) -> int:
        """Возвращает количество сверхурочных часов за период"""
        ...

    def add_shift(self, shift: Shift) -> None:
        """Добавить смену в расписание"""
        ...

    def remove_shift(self, shift: Shift) -> None:
        """Убрать смену из расписания"""
        ...

    def start_shift(self, shift: Shift) -> None:
        """Начать смену"""
        ...

    def complete_shift(self, shift: Shift) -> None:
        """Пометить смену как завершенную"""
        ...

    def cancel_shift(self, shift: Shift) -> None:
        """Отменить смену окончательно"""
        ...

    def is_available(self, period) -> bool:
        """Возвращает статус на период"""
        ...

    def _has_conflict(self, shift: Shift) -> bool:
        """Возвращает наличие конфликта смены с настоящим графиком"""
        ...

    