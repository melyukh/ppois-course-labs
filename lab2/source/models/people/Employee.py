from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING, Callable

from lab2.source.models.safety.Certificate import Certificate
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.reports.TimeReport import TimeReport
from lab2.source.models.reports.VolumeReport import VolumeReport
from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.enums.ShiftStatus import ShiftStatus
from lab2.source.enums.WorkUnit import WorkUnit
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.exceptions.CretificatesErrors import CertificateRevokedError, InvalidCertificatePeriodError
from lab2.source.exceptions.PaymentsErrors import InvalidAmountError
from lab2.source.exceptions.SchedulesErrors import ShiftConflictError, ShiftNotFoundError
from lab2.source.exceptions.ShiftsErrors import InvalidShiftStateError
from lab2.source.exceptions.SiteError import SiteWorkNotAllowedError

from lab2.source.interfaces.ISchedulable import ISchedulable
from lab2.source.interfaces.IPayable import IPayable
from lab2.source.interfaces.ICertifiable import ICertifiable

if TYPE_CHECKING:
    from lab2.source.models.construction.Shift import Shift

# Период [начало, конец), как в Payment.is_within
Period = tuple[datetime, datetime]

class Employee(IPayable, ISchedulable, ICertifiable):
    """Сотрудник: работает по сменам (ISchedulable), сдаёт отчёты о времени и объёме работы, имеет допуски
    (ICertifiable) и числится получателем выплат (IPayable). Ставок, учёта отработанного и расчёта оплаты
    у него нет: отчёты принимает WorkLog, ставки и деньги ведёт Payroll."""

    def __init__(
        self,
        user_id: str,
        name: str,
        role: EmployeeRole,
        payment_account: str,
        hours_per_week: int = 40,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        if not user_id.strip():
            raise ValueError("Идентификатор сотрудника не может быть пустым")
        if not name.strip():
            raise ValueError("Имя сотрудника не может быть пустым")
        if not payment_account.strip():
            raise ValueError("Платёжный счёт не может быть пустым")
        if not 1 <= hours_per_week <= 80:
            raise ValueError("Часов в неделю должно быть от 1 до 80")
        self._user_id = user_id.strip()
        self._name = name.strip()
        self._role = role
        self._payment_account = payment_account.strip()
        self._hours_per_week = hours_per_week
        self._clock = clock
        self._certificates: list[Certificate] = []
        self._shifts: list[Shift] = []
        self._payments: list[Payment] = []
        self._accrued = 0.0

    # --- идентификация (IPayable) ---
    @property
    def name(self) -> str:
        return self._name

    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def payment_account(self) -> str:
        return self._payment_account

    @property
    def role(self) -> EmployeeRole:
        return self._role

    # --- состояние расчётов (IPayable) ---
    @property
    def accrued_amount(self) -> float:
        return round(self._accrued, 2)

    @property
    def paid_amount(self) -> float:
        """Выплачено с учётом возвратов."""
        return round(sum(p.net_amount for p in self._payments), 2)

    @property
    def outstanding_amount(self) -> float:
        return round(self._accrued - self.paid_amount, 2)

    # --- получение выплат (IPayable), начисляет и платит Payroll ---
    def register_accrual(self, amount: float) -> None:
        self._accrued += amount

    def receive_payment(self, payment: Payment) -> None:
        if payment.recipient is not self:
            raise ValueError("Платёж адресован другому получателю")
        self._payments.append(payment)

    def get_payment_history(self) -> list[Payment]:
        return list(self._payments)

    # --- расписание (ISchedulable) ---
    @property
    def shifts(self) -> list[Shift]:
        return list(self._shifts)

    @property
    def hours_per_week(self) -> int:
        return self._hours_per_week

    def worked_hours(self, period: Period) -> float:
        """Часы завершённых смен, начавшихся в период [начало, конец)."""
        start, end = self._check_period(period)
        return sum(
            s.worked_hours
            for s in self._shifts
            if s.status is ShiftStatus.COMPLETED and s.actual_start is not None
            and start <= s.actual_start < end
        )

    def overpayed_hours(self, period: Period) -> float:
        """Сверхурочные за период: по каждой календарной неделе (пн-вс) часы сверх hours_per_week."""
        start, end = self._check_period(period)
        per_week: dict[tuple[int, int], float] = {}
        for s in self._shifts:
            if s.status is ShiftStatus.COMPLETED and s.actual_start is not None and start <= s.actual_start < end:
                year, week, _ = s.actual_start.isocalendar()
                per_week[(year, week)] = per_week.get((year, week), 0.0) + s.worked_hours
        return sum(max(0.0, hours - self._hours_per_week) for hours in per_week.values())

    def has_conflict(self, shift: Shift) -> bool:
        return any(s.overlaps(shift) for s in self._shifts if s is not shift)

    def add_shift(self, shift: Shift) -> None:
        if any(s is shift for s in self._shifts):
            raise ValueError("Смена уже есть в расписании")
        if shift.status.is_final:
            raise InvalidShiftStateError("Нельзя добавить завершённую или отменённую смену")
        if self.has_conflict(shift):
            raise ShiftConflictError(f"Смена {shift.start} – {shift.end} пересекается с расписанием")
        self._shifts.append(shift)

    def remove_shift(self, shift: Shift) -> None:
        self._own(shift)
        if shift.status is not ShiftStatus.PLANNED:
            raise InvalidShiftStateError("Убрать можно только запланированную смену, остальные отменяют")
        self._shifts.remove(shift)

    def start_shift(self, shift: Shift) -> None:
        self._own(shift)
        if not shift.site.allows_work:
            raise SiteWorkNotAllowedError(f"На объекте «{shift.site.name}» сейчас работы не ведутся")
        now = self._clock()
        if not self.has_valid_certificate(CertificateKind.SAFETY_BRIEFING, now.date()):
            raise NotAuthorizedError("Нет действующего инструктажа по технике безопасности")
        shift.begin(now)

    def complete_shift(self, shift: Shift) -> TimeReport:
        """Завершить смену и вернуть отчёт об отработанном времени (его принимает WorkLog)."""
        self._own(shift)
        now = self._clock()
        shift.complete(now)
        return TimeReport(self, shift, shift.worked_hours, now)

    def report_volume(
        self, shift: Shift, work_volume: float, unit: WorkUnit, description: str = ""
    ) -> VolumeReport:
        """Сообщить об объёме работы, сделанном за завершённую смену."""
        self._own(shift)
        if shift.status is not ShiftStatus.COMPLETED:
            raise InvalidShiftStateError("Объём работы сдаётся только по завершённой смене")
        return VolumeReport(self, shift, work_volume, unit, self._clock(), description)

    def cancel_shift(self, shift: Shift, reason: str = "Отменена сотрудником") -> None:
        self._own(shift)
        shift.cancel(reason)

    def is_available(self, period: Period) -> bool:
        """Нет неотменённых смен, пересекающихся с периодом."""
        start, end = self._check_period(period)
        return not any(
            s.status is not ShiftStatus.CANCELLED and s.start < end and start < s.end
            for s in self._shifts
        )

    # --- сертификаты (ICertifiable) ---
    @property
    def certificates(self) -> list[Certificate]:
        return list(self._certificates)

    def add_certificate(self, certificate: Certificate) -> None:
        today = self._clock().date()
        if certificate.is_revoked:
            raise CertificateRevokedError(f"Сертификат {certificate.number} аннулирован")
        if certificate.is_expired_on(today):
            raise InvalidCertificatePeriodError(f"Сертификат {certificate.number} уже истёк")
        if any(c.number == certificate.number for c in self._certificates):
            raise ValueError(f"Сертификат {certificate.number} уже добавлен")
        self._certificates.append(certificate)

    def revoke_certificate(self, certificate: Certificate, reason: str) -> None:
        if certificate not in self._certificates:
            raise ValueError("Этот сертификат не относится к сотруднику")
        certificate.revoke(reason, self._clock().date())

    def has_valid_certificate(self, kind: CertificateKind, on: date) -> bool:
        return any(c.kind is kind and c.is_valid_on(on) for c in self._certificates)

    def get_valid_certificates(self, on: date) -> list[Certificate]:
        return [c for c in self._certificates if c.is_valid_on(on)]

    def get_expiring_certificates(self, on: date, within_days: int) -> list[Certificate]:
        return [c for c in self._certificates if c.is_expiring_within(on, within_days)]

    def days_until_expiry(self, kind: CertificateKind, on: date) -> int | None:
        """Дней до истечения самого позднего неаннулированного сертификата вида; None, если такого нет."""
        days = [c.days_until_expiry(on) for c in self._certificates if c.kind is kind and not c.is_revoked]
        return max(days) if days else None

    # --- служебное ---
    def _own(self, shift: Shift) -> None:
        if not any(s is shift for s in self._shifts):
            raise ShiftNotFoundError("Этой смены нет в расписании сотрудника")

    @staticmethod
    def _check_period(period: Period) -> Period:
        start, end = period
        if end <= start:
            raise ValueError("Конец периода должен быть позже начала")
        return start, end

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Employee) and self._user_id == other._user_id

    def __hash__(self) -> int:
        return hash(self._user_id)

    def __repr__(self) -> str:
        return f"Employee({self._user_id!r}, {self._name!r}, {self._role.value})"