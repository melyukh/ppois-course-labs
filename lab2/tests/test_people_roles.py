"""Роли сотрудников: Engineer, Accountant, Foreman, SiteManager."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.CertificateKind import CertificateKind as K
from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.models.people.Accountant import Accountant
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.Engineer import Engineer
from lab2.source.models.people.Foreman import Foreman
from lab2.source.models.people.SiteManager import SiteManager
from lab2.source.models.safety.Certificate import Certificate

NOW = datetime(2026, 11, 27, 9)
D = NOW.date()


def clock():
    return NOW


# ---------- Engineer ----------
def test_engineer_role_and_specialization():
    engineer = Engineer("e", "Инженер", "BY1", " конструктор ", clock=clock)
    assert engineer.role is R.ENGINEER and engineer.specialization == "конструктор"
    assert engineer.can_approve_documents
    engineer.change_specialization(" сметчик ")
    assert engineer.specialization == "сметчик"


@pytest.mark.parametrize("value", ["", "   "])
def test_engineer_rejects_empty_specialization(value):
    with pytest.raises(ValueError):
        Engineer("e", "Инженер", "BY1", value)
    engineer = Engineer("e", "Инженер", "BY1", "конструктор")
    with pytest.raises(ValueError):
        engineer.change_specialization(value)
    assert engineer.specialization == "конструктор"


# ---------- Accountant ----------
def test_accountant_defaults_and_change():
    accountant = Accountant("a", "Бухгалтер", "BY2", clock=clock)
    assert accountant.role is R.ACCOUNTANT and accountant.accounting_section == "общий учёт"
    accountant.change_accounting_section(" зарплата ")
    assert accountant.accounting_section == "зарплата"


@pytest.mark.parametrize("value", ["", "  "])
def test_accountant_rejects_empty_section(value):
    with pytest.raises(ValueError):
        Accountant("a", "Бухгалтер", "BY2", accounting_section=value)
    accountant = Accountant("a", "Бухгалтер", "BY2")
    with pytest.raises(ValueError):
        accountant.change_accounting_section(value)


# ---------- Foreman ----------
def test_foreman_team_management():
    foreman = Foreman("f", "Прораб", "BY3", clock=clock)
    worker = Employee("w", "Рабочий", R.WORKER, "BY4", clock=clock)
    assert foreman.role is R.FOREMAN and foreman.team_size == 0
    foreman.add_team_member(worker)
    assert foreman.has_team_member(worker) and foreman.team_size == 1
    foreman.team.clear()
    assert foreman.team_size == 1                                  # наружу отдаётся копия
    foreman.remove_team_member(worker)
    assert not foreman.has_team_member(worker)


def test_foreman_team_errors():
    foreman = Foreman("f", "Прораб", "BY3")
    worker = Employee("w", "Рабочий", R.WORKER, "BY4")
    with pytest.raises(ValueError):
        foreman.add_team_member(foreman)                           # себя нельзя
    with pytest.raises(TypeError):
        foreman.add_team_member("не сотрудник")
    with pytest.raises(ValueError):
        foreman.remove_team_member(worker)                         # не в бригаде
    foreman.add_team_member(worker)
    with pytest.raises(ValueError):
        foreman.add_team_member(worker)                            # дубль


# ---------- SiteManager ----------
def test_site_manager_licence():
    manager = SiteManager("m", "Руководитель", "BY5", clock=clock)
    assert manager.role is R.SITE_MANAGER and manager.can_approve_documents
    assert not manager.can_manage_site(D)
    with pytest.raises(NotAuthorizedError):
        manager.ensure_can_manage_site(D)
    manager.add_certificate(Certificate(K.SITE_MANAGER_LICENSE, "L1", "орг", D - timedelta(1), D + timedelta(30)))
    manager.ensure_can_manage_site(D)
    assert manager.can_manage_site(D) and not manager.can_manage_site(D + timedelta(60))
