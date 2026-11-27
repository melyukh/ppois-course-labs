from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Iterable
from uuid import uuid4

from lab2.source.models.safety.Violation import Violation
from lab2.source.enums.ViolationSeverity import ViolationSeverity

if TYPE_CHECKING:
    from lab2.source.models.people.SafetyInspector import SafetyInspector


class InspectionReport:
    """Отчёт об одной инспекции. После создания не меняется."""

    def __init__(
        self,
        subject_name: str,
        inspector: SafetyInspector,
        inspected_on: date,
        violations: Iterable[Violation] = (),
        notes: str = "",
        report_id: str | None = None,
    ) -> None:
        if not subject_name.strip():
            raise ValueError("Нужно указать, что именно проверялось")
        self._report_id = report_id or uuid4().hex
        self._subject_name = subject_name.strip()
        self._inspector = inspector
        self._inspected_on = inspected_on
        self._violations = tuple(violations)
        self._notes = notes.strip()

    # --- чтение полей ---
    @property
    def report_id(self) -> str:
        return self._report_id

    @property
    def subject_name(self) -> str:
        return self._subject_name

    @property
    def inspector(self) -> SafetyInspector:
        return self._inspector

    @property
    def inspected_on(self) -> date:
        return self._inspected_on

    @property
    def notes(self) -> str:
        return self._notes

    @property
    def violations(self) -> list[Violation]:
        """Копия списка нарушений."""
        return list(self._violations)

    # --- вычисляемые значения ---
    @property
    def violation_count(self) -> int:
        return len(self._violations)

    @property
    def has_violations(self) -> bool:
        return bool(self._violations)

    @property
    def total_score(self) -> int:
        """Сумма весов нарушений: чем больше, тем хуже."""
        return sum(v.severity.weight for v in self._violations)

    @property
    def max_severity(self) -> ViolationSeverity | None:
        if not self._violations:
            return None
        return max((v.severity for v in self._violations), key=lambda s: s.weight)

    @property
    def requires_work_stop(self) -> bool:
        return any(v.severity.blocks_work for v in self._violations)

    @property
    def is_passed(self) -> bool:
        """Проверка пройдена: нет нарушений тяжелее незначительных."""
        return self.max_severity in (None, ViolationSeverity.MINOR)

    # --- запросы ---
    def count_by_severity(self) -> dict[ViolationSeverity, int]:
        return {s: sum(1 for v in self._violations if v.severity is s) for s in ViolationSeverity}

    def violations_of(self, severity: ViolationSeverity) -> list[Violation]:
        return [v for v in self._violations if v.severity is severity]

    def summary(self) -> str:
        verdict = "пройдена" if self.is_passed else "не пройдена"
        return (
            f"{self._subject_name}, {self._inspected_on}: проверка {verdict}, "
            f"нарушений {self.violation_count}, балл {self.total_score}"
        )