"""Чертежи: Blueprint."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.ApprovalStatus import ApprovalStatus as A
from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.people.Employee import Employee
from lab2.source.models.planning.Blueprint import Blueprint

D = date(2026, 11, 27)
NOW = datetime(2026, 11, 27, 9)


def employee(uid, role):
    return Employee(uid, "Имя " + uid, role, "BY" + uid, clock=lambda: NOW)


@pytest.fixture
def site():
    return ConstructionSite("s", "Объект", "ул. 1", D, D + timedelta(100))


@pytest.fixture
def blueprint(site):
    return Blueprint("b1", "План", "архитектура", site, employee("a", R.ENGINEER), D)


def test_blueprint_author_must_be_engineer_or_manager(site):
    with pytest.raises(NotAuthorizedError):
        Blueprint("b", "t", "d", site, employee("w", R.WORKER), D)
    Blueprint("b", "t", "d", site, employee("m", R.SITE_MANAGER), D)


@pytest.mark.parametrize("blueprint_id, title, discipline", [("", "t", "d"), ("b", " ", "d"), ("b", "t", "")])
def test_blueprint_validation(site, blueprint_id, title, discipline):
    with pytest.raises(ValueError):
        Blueprint(blueprint_id, title, discipline, site, employee("a", R.ENGINEER), D)


def test_blueprint_approval_cycle(blueprint):
    boss = employee("m", R.SITE_MANAGER)
    assert blueprint.status is A.DRAFT and blueprint.version == 1 and not blueprint.allows_construction
    with pytest.raises(InvalidApprovalStateError):
        blueprint.approve(boss, D)                                 # ещё черновик
    blueprint.submit_for_approval()
    assert not blueprint.can_be_approved_by(blueprint.author)
    assert not blueprint.can_be_approved_by(employee("w", R.WORKER))
    with pytest.raises(NotAuthorizedError):
        blueprint.approve(blueprint.author, D)                     # автор сам себя не утверждает
    blueprint.approve(boss, D)
    assert blueprint.is_approved() and blueprint.approved_by is boss and blueprint.approval_date == D
    assert not blueprint.allows_construction                       # сам объект не утверждён


def test_blueprint_revise_resets_approval(blueprint):
    blueprint.submit_for_approval()
    with pytest.raises(InvalidApprovalStateError):
        blueprint.revise("правка", D)                              # на утверждении править нельзя
    blueprint.approve(employee("m", R.SITE_MANAGER), D)
    blueprint.revise(" добавили этаж ", D + timedelta(2))
    assert blueprint.version == 2 and blueprint.status is A.DRAFT and blueprint.approved_by is None
    assert blueprint.revisions[-1] == (2, D + timedelta(2), "добавили этаж")
    assert blueprint.last_revised_on == D + timedelta(2)
    assert blueprint.days_since_last_revision(D + timedelta(5)) == 3
    blueprint.revisions.clear()
    assert len(blueprint.revisions) == 2                           # наружу отдаётся копия


def test_blueprint_revise_validation(blueprint):
    with pytest.raises(ValueError):
        blueprint.revise(" ", D + timedelta(1))
    with pytest.raises(ValueError):
        blueprint.revise("x", D - timedelta(1))                    # раньше предыдущей версии


def test_blueprint_reject_then_revise(blueprint):
    blueprint.submit_for_approval()
    with pytest.raises(ValueError):
        blueprint.reject(employee("e", R.ENGINEER), " ")
    blueprint.reject(employee("e", R.ENGINEER), " не по нормам ")
    assert blueprint.status is A.REJECTED and blueprint.rejection_reason == "не по нормам"
    blueprint.revise("исправили", D)
    assert blueprint.status is A.DRAFT and blueprint.rejection_reason is None
