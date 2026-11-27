from __future__ import annotations

from datetime import date, timedelta
from uuid import uuid4

from lab2.source.enums.ViolationSeverity import ViolationSeverity
from lab2.source.exceptions.ViolationError import ViolationAlreadyResolvedError


class Violation:
    """Нарушение, выявленное при инспекции. Меняется только устранением и переносом срока."""

    def __init__(
        self,
        description: str,
        severity: ViolationSeverity,
        found_on: date,
        deadline: date | None = None,
        violation_id: str | None = None,
    ) -> None:
        if not description.strip():
            raise ValueError("Описание нарушения не может быть пустым")
        if deadline is None:
            deadline = found_on + timedelta(days=severity.default_fix_days)
        elif deadline < found_on:
            raise ValueError("Срок устранения не может быть раньше даты обнаружения")
        self._violation_id = violation_id or uuid4().hex
        self._description = description.strip()
        self._severity = severity
        self._found_on = found_on
        self._deadline = deadline
        self._resolved_on: date | None = None
        self._resolution_note: str | None = None

    # --- чтение полей ---
    @property
    def violation_id(self) -> str:
        return self._violation_id

    @property
    def description(self) -> str:
        return self._description

    @property
    def severity(self) -> ViolationSeverity:
        return self._severity

    @property
    def found_on(self) -> date:
        return self._found_on

    @property
    def deadline(self) -> date:
        return self._deadline

    @property
    def resolved_on(self) -> date | None:
        return self._resolved_on

    @property
    def resolution_note(self) -> str | None:
        return self._resolution_note

    @property
    def is_resolved(self) -> bool:
        return self._resolved_on is not None

    @property
    def was_resolved_in_time(self) -> bool | None:
        """None, пока нарушение не устранено."""
        if self._resolved_on is None:
            return None
        return self._resolved_on <= self._deadline

    # --- запросы ---
    def is_overdue(self, on: date) -> bool:
        return not self.is_resolved and on > self._deadline

    def days_until_deadline(self, on: date) -> int:
        """Дней до срока (отрицательное, если срок прошёл)."""
        return (self._deadline - on).days

    def days_open(self, on: date) -> int:
        """Сколько дней нарушение было или остаётся неустранённым."""
        end = self._resolved_on or on
        return (end - self._found_on).days

    # --- поведение ---
    def resolve(self, on: date, note: str = "") -> None:
        if self.is_resolved:
            raise ViolationAlreadyResolvedError(
                f"Нарушение {self._violation_id} уже устранено {self._resolved_on}"
            )
        if on < self._found_on:
            raise ValueError("Нельзя устранить нарушение раньше, чем оно обнаружено")
        self._resolved_on = on
        self._resolution_note = note.strip() or None

    def extend_deadline(self, new_deadline: date) -> None:
        if self.is_resolved:
            raise ViolationAlreadyResolvedError("У устранённого нарушения срок не переносится")
        if new_deadline <= self._deadline:
            raise ValueError("Новый срок должен быть позже текущего")
        self._deadline = new_deadline