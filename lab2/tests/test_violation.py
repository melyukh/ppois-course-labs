from datetime import date

import pytest

from lab2.source.enums.ViolationSeverity import ViolationSeverity
from lab2.source.exceptions.ViolationError import ViolationAlreadyResolvedError
from lab2.source.models.safety.Violation import Violation


def test_violation_uses_default_deadline_for_severity():
    minor = Violation("Нет таблички", ViolationSeverity.MINOR, date(2026, 1, 1))
    critical = Violation("Нет ограждения", ViolationSeverity.CRITICAL, date(2026, 1, 1))

    assert minor.deadline == date(2026, 1, 31)
    assert critical.deadline == date(2026, 1, 2)
    assert not minor.is_resolved
    assert minor.was_resolved_in_time is None


def test_violation_overdue_and_days_counters():
    violation = Violation(
        "Повреждён кабель",
        ViolationSeverity.MAJOR,
        date(2026, 1, 1),
        date(2026, 1, 10),
    )

    assert violation.is_overdue(date(2026, 1, 11))
    assert not violation.is_overdue(date(2026, 1, 10))
    assert violation.days_until_deadline(date(2026, 1, 5)) == 5
    assert violation.days_open(date(2026, 1, 6)) == 5


def test_violation_resolution_records_date_and_note():
    violation = Violation(
        "Неисправен инструмент",
        ViolationSeverity.MINOR,
        date(2026, 2, 1),
        date(2026, 2, 20),
    )
    violation.resolve(date(2026, 2, 10), "Инструмент заменён")

    assert violation.is_resolved
    assert violation.resolved_on == date(2026, 2, 10)
    assert violation.resolution_note == "Инструмент заменён"
    assert violation.was_resolved_in_time
    assert not violation.is_overdue(date(2026, 3, 1))

    with pytest.raises(ViolationAlreadyResolvedError):
        violation.resolve(date(2026, 2, 11))


def test_violation_deadline_can_only_be_extended_before_resolution():
    violation = Violation(
        "Нарушение",
        ViolationSeverity.MAJOR,
        date(2026, 3, 1),
        date(2026, 3, 10),
    )
    violation.extend_deadline(date(2026, 3, 20))
    assert violation.deadline == date(2026, 3, 20)

    with pytest.raises(ValueError):
        violation.extend_deadline(date(2026, 3, 20))

    violation.resolve(date(2026, 3, 15))
    with pytest.raises(ViolationAlreadyResolvedError):
        violation.extend_deadline(date(2026, 3, 25))


def test_violation_rejects_empty_description_and_invalid_dates():
    with pytest.raises(ValueError):
        Violation(" ", ViolationSeverity.MINOR, date(2026, 1, 1))

    with pytest.raises(ValueError):
        Violation(
            "Нарушение", ViolationSeverity.MINOR,
            date(2026, 1, 10), date(2026, 1, 9),
        )

    with pytest.raises(ValueError):
        Violation(
            "Нарушение", ViolationSeverity.MINOR, date(2026, 1, 10)
        ).resolve(date(2026, 1, 9))
