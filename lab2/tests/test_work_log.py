"""Журнал отчётов: WorkLog, TimeReport, VolumeReport."""
from datetime import date, datetime, timedelta

import pytest

from lab2.source.enums.EmployeeRole import EmployeeRole as R
from lab2.source.enums.ShiftType import ShiftType
from lab2.source.enums.WorkUnit import WorkUnit as U
from lab2.source.models.construction.ConstructionSite import ConstructionSite
from lab2.source.models.construction.Shift import Shift
from lab2.source.models.people.Employee import Employee
from lab2.source.models.reports.TimeReport import TimeReport
from lab2.source.models.reports.VolumeReport import VolumeReport
from lab2.source.models.reports.WorkLog import WorkLog

NOW = datetime(2026, 11, 27, 9)
D = NOW.date()


@pytest.fixture
def site():
    return ConstructionSite("s", "Объект", "ул. 1", D, D + timedelta(100))


@pytest.fixture
def worker():
    return Employee("w", "Рабочий", R.WORKER, "BY1", clock=lambda: NOW)


def shift(site, hour=8, shift_type=ShiftType.REGULAR):
    return Shift(NOW.replace(hour=hour), NOW.replace(hour=hour + 4), site, shift_type)


def time_report(worker, sh, hours=8, at=NOW, report_id=None):
    return TimeReport(worker, sh, hours, at, report_id)


def volume_report(worker, sh, volume=40, unit=U.SQUARE_METERS, at=NOW, report_id=None):
    return VolumeReport(worker, sh, volume, unit, at, report_id=report_id)


# ---------- отчёты ----------
@pytest.mark.parametrize("hours", [0, -1])
def test_time_report_rejects_non_positive_hours(worker, site, hours):
    with pytest.raises(ValueError):
        time_report(worker, shift(site), hours)


def test_volume_report_validation_and_summaries(worker, site):
    with pytest.raises(ValueError):
        volume_report(worker, shift(site), -1)
    sh = shift(site, shift_type=ShiftType.OVERTIME)
    time, volume = time_report(worker, sh, 4), VolumeReport(worker, sh, 0, U.TONS, NOW, " бетон ")
    assert time.is_overtime and volume.description == "бетон"       # нулевой объём допустим
    assert "Рабочий" in time.summary() and "т" in volume.summary()
    assert time.is_within(NOW, NOW + timedelta(1)) and not time.is_within(NOW - timedelta(1), NOW)   # [start, end)


# ---------- приём ----------
def test_work_log_rejects_duplicates(worker, site):
    log, sh = WorkLog(), shift(site)
    log.submit_time(time_report(worker, sh, report_id="t1"))
    with pytest.raises(ValueError):
        log.submit_time(time_report(worker, shift(site, 14), report_id="t1"))   # тот же id
    with pytest.raises(ValueError):
        log.submit_time(time_report(worker, sh, report_id="t2"))                # та же смена
    log.submit_volume(volume_report(worker, sh, report_id="v1"))
    with pytest.raises(ValueError):
        log.submit_volume(volume_report(worker, sh, report_id="v1"))
    assert len(log.time_reports()) == 1 and len(log.volume_reports()) == 1


def test_work_log_selections(worker, site):
    other = Employee("o", "Другой", R.WORKER, "BY2", clock=lambda: NOW)
    log, sh, sh2 = WorkLog(), shift(site), shift(site, 14)
    mine, theirs = time_report(worker, sh), time_report(other, sh2)
    log.submit_time(mine)
    log.submit_time(theirs)
    assert log.time_reports(worker) == [mine] and len(log.time_reports()) == 2
    assert log.time_report_for(sh) is mine and log.time_report_for(shift(site, 18)) is None


# ---------- итоги ----------
def test_work_log_totals_and_periods(worker, site):
    log = WorkLog()
    early, late = NOW, NOW + timedelta(days=5)
    log.submit_time(time_report(worker, shift(site, 8), 8, early))
    log.submit_time(time_report(worker, shift(site, 14), 6, late))
    log.submit_volume(volume_report(worker, shift(site, 8), 40, U.SQUARE_METERS, early))
    log.submit_volume(volume_report(worker, shift(site, 14), 10, U.SQUARE_METERS, late))
    log.submit_volume(volume_report(worker, shift(site, 18), 3, U.TONS, late))
    period = (NOW - timedelta(1), NOW + timedelta(1))
    assert log.total_hours(worker) == 14 and log.total_hours(worker, period) == 8
    assert log.total_volume(worker, U.SQUARE_METERS) == 50 and log.total_volume(worker, U.SQUARE_METERS, period) == 40
    assert log.total_volume(worker, U.TONS) == 3
    with pytest.raises(ValueError):
        log.total_hours(worker, (NOW, NOW))                         # пустой период


def test_work_log_output_per_hour(worker, site):
    log, sh, no_time = WorkLog(), shift(site, 8), shift(site, 14)
    log.submit_time(time_report(worker, sh, 8))
    with_time, without_time = volume_report(worker, sh, 40), volume_report(worker, no_time, 10)
    log.submit_volume(with_time)
    log.submit_volume(without_time)
    log.submit_volume(volume_report(worker, sh, 8, U.PIECES))
    assert log.output_per_hour(with_time) == 5
    assert log.output_per_hour(without_time) is None                # нет отчёта о времени
    # среднее считает только смены с обоими отчётами; часы смены берутся один раз
    assert log.average_output_per_hour(worker, U.SQUARE_METERS) == 5
    assert log.average_output_per_hour(worker, U.PIECES) == 1
    assert log.average_output_per_hour(worker, U.TONS) is None
