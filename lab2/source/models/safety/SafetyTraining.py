from __future__ import annotations

from datetime import date
from uuid import uuid4
from typing import TYPE_CHECKING

from lab2.source.enums.CertificateKind import CertificateKind
from lab2.source.models.safety.Certificate import Certificate

if TYPE_CHECKING:
    from lab2.source.models.people.Employee import Employee


class SafetyTraining:
    """Запись о прохождении сотрудником обучения по технике безопасности."""

    def __init__(
        self,
        employee: Employee,
        training_name: str,
        certificate_kind: CertificateKind,
        trainer_name: str,
        completed_on: date,
        valid_until: date,
        passed: bool = True,
        training_id: str | None = None,
    ) -> None:
        if not training_name.strip():
            raise ValueError("Название обучения не может быть пустым")
        if not trainer_name.strip():
            raise ValueError("Нужно указать имя или организацию инструктора")
        if valid_until <= completed_on:
            raise ValueError("Срок действия обучения должен быть позже даты прохождения")

        self._training_id = training_id or uuid4().hex
        self._employee = employee
        self._training_name = training_name.strip()
        self._certificate_kind = certificate_kind
        self._trainer_name = trainer_name.strip()
        self._completed_on = completed_on
        self._valid_until = valid_until
        self._passed = bool(passed)
        self._certificate: Certificate | None = None

    @property
    def training_id(self) -> str:
        return self._training_id

    @property
    def employee(self) -> Employee:
        return self._employee

    @property
    def training_name(self) -> str:
        return self._training_name

    @property
    def certificate_kind(self) -> CertificateKind:
        return self._certificate_kind

    @property
    def trainer_name(self) -> str:
        return self._trainer_name

    @property
    def completed_on(self) -> date:
        return self._completed_on

    @property
    def valid_until(self) -> date:
        return self._valid_until

    @property
    def passed(self) -> bool:
        return self._passed

    @property
    def certificate(self) -> Certificate | None:
        return self._certificate

    def is_valid_on(self, on: date) -> bool:
        return self._passed and self._completed_on <= on <= self._valid_until

    def issue_certificate(self) -> Certificate:
        """Создать и добавить сотруднику сертификат по успешно пройденному обучению."""
        if not self._passed:
            raise ValueError("Нельзя выдать сертификат: обучение не пройдено")
        if self._certificate is not None:
            raise ValueError("По этому обучению сертификат уже выдан")

        certificate = Certificate(
            kind=self._certificate_kind,
            number=f"TRAINING-{self._training_id}",
            issued_by=self._trainer_name,
            issued_on=self._completed_on,
            valid_until=self._valid_until,
        )
        self._employee.add_certificate(certificate)
        self._certificate = certificate
        return certificate

    def __repr__(self) -> str:
        return (
            f"SafetyTraining({self._training_id!r}, "
            f"{self._training_name!r}, passed={self._passed})"
        )
