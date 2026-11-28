from __future__ import annotations
from datetime import date, datetime
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.enums.ShiftStatus import ShiftStatus
from lab2.source.enums.ShiftType import ShiftType
from lab2.source.exceptions.ShiftsErrors import InvalidShiftStateError, InvalidShiftTimeError

# from lab2.source.ConstructionSite import ConstructionSite -----! отсутствует импортируемый класс, сделать


class Shift:
    """Рабочая смена на объекте строительства."""

    def __init__(
        self,
        start: datetime,
        end: datetime,
        site: ConstructionSite,
        shift_type: ShiftType = ShiftType.REGULAR,
    ) -> None:
        self._check_period(start, end)
        self._start = start
        self._end = end
        self._site = site
        self._shift_type = shift_type
        self._status = ShiftStatus.PLANNED
        self._actual_start: datetime | None = None
        self._actual_end: datetime | None = None
        self._cancel_reason: str | None = None

    # --- чтение полей ---
    @property
    def start(self) -> datetime:
        return self._start

    @property
    def end(self) -> datetime:
        return self._end

    @property
    def date(self) -> date:
        return self._start.date()

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def shift_type(self) -> ShiftType:
        return self._shift_type

    @property
    def status(self) -> ShiftStatus:
        return self._status

    @property
    def actual_start(self) -> datetime | None:
        return self._actual_start

    @property
    def actual_end(self) -> datetime | None:
        return self._actual_end

    @property
    def cancel_reason(self) -> str | None:
        return self._cancel_reason

    # --- вычисляемые значения ---
    @property
    def planned_hours(self) -> float:
        return (self._end - self._start).total_seconds() / 3600

    @property
    def worked_hours(self) -> float:
        """Фактические часы: только у завершённой смены, иначе 0."""
        if self._status is not ShiftStatus.COMPLETED:
            return 0.0
        assert self._actual_start is not None and self._actual_end is not None
        return (self._actual_end - self._actual_start).total_seconds() / 3600

    def overtime_hours(self, norm_hours: float = 8.0) -> float:
        """Часы сверх нормы (учитываются только по факту работы)."""
        return max(0.0, self.worked_hours - norm_hours)

    # --- жизненный цикл ---
    def begin(self, at: datetime) -> None:
        if self._status is not ShiftStatus.PLANNED:
            raise InvalidShiftStateError(
                f"Начать можно только запланированную смену, сейчас: {self._status.value}"
            )
        self._actual_start = at
        self._status = ShiftStatus.IN_PROGRESS

    def complete(self, at: datetime) -> None:
        if self._status is not ShiftStatus.IN_PROGRESS:
            raise InvalidShiftStateError(
                f"Завершить можно только идущую смену, сейчас: {self._status.value}"
            )
        assert self._actual_start is not None
        if at <= self._actual_start:
            raise InvalidShiftTimeError("Конец смены не может быть раньше её начала")
        self._actual_end = at
        self._status = ShiftStatus.COMPLETED

    def cancel(self, reason: str) -> None:
        if self._status.is_final:
            raise InvalidShiftStateError(
                f"Смена уже в финальном состоянии: {self._status.value}"
            )
        if not reason.strip():
            raise ValueError("Нужно указать причину отмены")
        self._cancel_reason = reason.strip()
        self._status = ShiftStatus.CANCELLED

    # --- изменение плана ---
    def reschedule(self, start: datetime, end: datetime) -> None:
        if self._status is not ShiftStatus.PLANNED:
            raise InvalidShiftStateError("Переносить можно только запланированную смену")
        self._check_period(start, end)
        self._start, self._end = start, end

    def change_type(self, shift_type: ShiftType) -> None:
        if self._status.is_final:
            raise InvalidShiftStateError("Нельзя менять тип завершённой или отменённой смены")
        self._shift_type = shift_type

    # --- запросы ---
    def overlaps(self, other: "Shift") -> bool:
        """Пересекаются ли смены по плановому времени (отменённые не считаются)."""
        if ShiftStatus.CANCELLED in (self._status, other._status):
            return False
        return self._start < other._end and other._start < self._end

    def is_active_at(self, moment: datetime) -> bool:
        return self._status is not ShiftStatus.CANCELLED and self._start <= moment < self._end

    # --- внутренняя проверка ---
    @staticmethod
    def _check_period(start: datetime, end: datetime) -> None:
        if end <= start:
            raise InvalidShiftTimeError("Конец смены должен быть позже начала")