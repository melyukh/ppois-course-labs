"""Общие помощники: ApprovalFlow, CertificateBook, InspectionJournal, PaymentLedger."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.CertificateKind import CertificateKind as K
from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.ViolationSeverity import ViolationSeverity as V
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.exceptions.CretificatesErrors import CertificateRevokedError, InvalidCertificatePeriodError
from lab2.source.models.common.ApprovalFlow import ApprovalFlow
from lab2.source.models.common.CertificateBook import CertificateBook
from lab2.source.models.common.InspectionJournal import InspectionJournal
from lab2.source.models.common.PaymentLedger import PaymentLedger
from lab2.source.models.finance.Payment import Payment
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.SafetyInspector import SafetyInspector
from lab2.source.models.safety.Certificate import Certificate

NOW = datetime(2026, 11, 27, 9, 0)
D = NOW.date()


def clock():
    return NOW


def cert(kind=K.WELDING, number="C1", days=60):
    return Certificate(kind, number, "орг", D - timedelta(1), D + timedelta(days))


def employee(uid, role):
    return Employee(uid, "Имя " + uid, role, "BY" + uid, clock=clock)


def licensed_inspector():
    inspector = SafetyInspector("i", "Инспектор", "BY3", clock=clock)
    inspector.add_certificate(cert(K.INSPECTOR_LICENSE, "IL"))
    return inspector


# ---------- ApprovalFlow ----------
def test_approval_flow_full_cycle_with_certificate():
    boss, worker = employee("m", R.SITE_MANAGER), employee("w", R.WORKER)
    flow = ApprovalFlow(lambda e: e.role.can_approve, K.SITE_MANAGER_LICENSE)
    with pytest.raises(InvalidApprovalStateError):
        flow.approve(boss, D)                      # ещё черновик
    flow.submit()
    with pytest.raises(InvalidApprovalStateError):
        flow.submit()                              # повторно нельзя
    with pytest.raises(NotAuthorizedError):
        flow.approve(worker, D)                    # нет прав
    with pytest.raises(NotAuthorizedError):
        flow.approve(boss, D)                      # нет лицензии
    boss.add_certificate(cert(K.SITE_MANAGER_LICENSE, "L"))
    flow.approve(boss, D)
    assert flow.is_approved() and flow.approved_by is boss and flow.approval_date == D
    with pytest.raises(InvalidApprovalStateError):
        flow.reject(boss, "поздно")


def test_approval_flow_reject_requires_reason():
    flow = ApprovalFlow(lambda e: e.role.can_approve)
    flow.submit()
    engineer = employee("e", R.ENGINEER)
    with pytest.raises(ValueError):
        flow.reject(engineer, "  ")
    flow.reject(engineer, " дорого ")
    assert flow.status is ApprovalStatus.REJECTED and flow.rejection_reason == "дорого"


# ---------- CertificateBook ----------
def test_certificate_book_validity_and_expiry():
    book = CertificateBook(clock)
    short, long_ = cert(days=10), cert(number="C2", days=50)
    book.add_certificate(short)
    assert book.has_valid_certificate(K.WELDING, D) and not book.has_valid_certificate(K.FIRST_AID, D)
    assert book.days_until_expiry(K.WELDING, D) == 10 and book.days_until_expiry(K.FIRST_AID, D) is None
    assert book.get_expiring_certificates(D, 10) == [short] and book.get_expiring_certificates(D, 9) == []
    book.add_certificate(long_)
    assert book.days_until_expiry(K.WELDING, D) == 50
    book.certificates.clear()
    assert len(book.certificates) == 2             # наружу отдаётся копия


def test_certificate_book_rejects_bad_certificates():
    book = CertificateBook(clock)
    book.add_certificate(cert())
    expired = Certificate(K.FIRST_AID, "old", "о", D - timedelta(9), D - timedelta(1))
    with pytest.raises(ValueError):
        book.add_certificate(cert(K.FIRST_AID, "C1"))           # дубль номера
    with pytest.raises(InvalidCertificatePeriodError):
        book.add_certificate(expired)
    revoked = cert(number="C3")
    revoked.revoke("брак", D)
    with pytest.raises(CertificateRevokedError):
        book.add_certificate(revoked)


def test_certificate_book_revoke():
    book = CertificateBook(clock)
    c = cert()
    book.add_certificate(c)
    book.revoke_certificate(c, "брак")
    assert book.get_valid_certificates(D) == [] and book.days_until_expiry(K.WELDING, D) is None
    with pytest.raises(ValueError):
        book.revoke_certificate(cert(number="чужой"), "x")


# ---------- InspectionJournal ----------
def test_inspection_journal_flow():
    inspector, journal = licensed_inspector(), InspectionJournal("Кран", 30)
    assert journal.needs_inspection(D) and journal.is_compliant()
    inspector.note_violation("трещина", V.CRITICAL, D)
    inspector.note_violation("грязь", V.MINOR, D)
    report = journal.conduct(inspector, D)
    assert report.violation_count == 2 and journal.last_inspection_date == D
    assert not journal.needs_inspection(D + timedelta(29)) and journal.needs_inspection(D + timedelta(30))
    critical = journal.blocking_violations()[0]
    journal.resolve_violation(critical, D + timedelta(1))
    assert journal.blocking_violations() == [] and len(journal.get_violations()) == 1
    assert not journal.is_compliant() and journal.get_inspection_history() == [report]
    with pytest.raises(ValueError):
        journal.conduct(inspector, D - timedelta(1))           # дата раньше предыдущей


def test_inspection_journal_unlicensed_inspector_keeps_findings():
    inspector = SafetyInspector("i2", "Без лицензии", "BY4", clock=clock)
    inspector.note_violation("x", V.MINOR, D)
    journal = InspectionJournal("Леса", 7)
    with pytest.raises(NotAuthorizedError):
        journal.conduct(inspector, D)
    assert len(inspector.pending_findings) == 1 and journal.get_inspection_history() == []


@pytest.mark.parametrize("name, interval", [("", 5), ("x", 0), ("x", -1)])
def test_inspection_journal_bad_args(name, interval):
    with pytest.raises(ValueError):
        InspectionJournal(name, interval)


# ---------- PaymentLedger ----------
def test_payment_ledger_accrual_payment_refund():
    owner, stranger = object(), object()
    ledger = PaymentLedger(owner)
    ledger.register_accrual(100)
    payment = Payment(owner, 40, NOW, "x")
    ledger.receive_payment(payment)
    assert (ledger.accrued_amount, ledger.paid_amount, ledger.outstanding_amount) == (100, 40, 60)
    with pytest.raises(ValueError):
        ledger.receive_payment(Payment(stranger, 5, NOW))
    payment.refund("ошибка", NOW)
    assert ledger.paid_amount == 0 and ledger.outstanding_amount == 100
    ledger.get_payment_history().clear()
    assert len(ledger.get_payment_history()) == 1
