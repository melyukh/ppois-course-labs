from enum import Enum


class ViolationSeverity(Enum):
    """Тяжесть нарушения, выявленного при инспекции."""
    MINOR = "minor"          # незначительное
    MAJOR = "major"          # серьёзное
    CRITICAL = "critical"    # критическое, работы нужно остановить

    @property
    def weight(self) -> int:
        """Вес для подсчёта суммарного балла нарушений."""
        return {
            ViolationSeverity.MINOR: 1,
            ViolationSeverity.MAJOR: 3,
            ViolationSeverity.CRITICAL: 10,
        }[self]

    @property
    def default_fix_days(self) -> int:
        """Срок устранения по умолчанию, в днях."""
        return {
            ViolationSeverity.MINOR: 30,
            ViolationSeverity.MAJOR: 7,
            ViolationSeverity.CRITICAL: 1,
        }[self]

    @property
    def blocks_work(self) -> bool:
        return self is ViolationSeverity.CRITICAL