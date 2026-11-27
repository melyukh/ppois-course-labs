from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import uuid4
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite
    from lab2.source.models.people.Employee import Employee


class IncidentSeverity(Enum):
    """Тяжесть несчастного случая."""
    MINOR = "minor"
    SERIOUS = "serious"
    CRITICAL = "critical"


class Incident:
    """Несчастный случай или другое происшествие на строительном объекте."""

    def __init__(
        self,
        site: ConstructionSite,
        occurred_at: datetime,
        description: str,
        severity: IncidentSeverity,
        reported_by: Employee,
        injured_person: Employee | None = None,
        incident_id: str | None = None,
    ) -> None:
        if not description.strip():
            raise ValueError("Описание происшествия не может быть пустым")

        self._incident_id = incident_id or uuid4().hex
        self._site = site
        self._occurred_at = occurred_at
        self._description = description.strip()
        self._severity = severity
        self._reported_by = reported_by
        self._injured_person = injured_person
        self._closed_at: datetime | None = None
        self._resolution_note: str | None = None

    @property
    def incident_id(self) -> str:
        return self._incident_id

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def occurred_at(self) -> datetime:
        return self._occurred_at

    @property
    def description(self) -> str:
        return self._description

    @property
    def severity(self) -> IncidentSeverity:
        return self._severity

    @property
    def reported_by(self) -> Employee:
        return self._reported_by

    @property
    def injured_person(self) -> Employee | None:
        return self._injured_person

    @property
    def closed_at(self) -> datetime | None:
        return self._closed_at

    @property
    def resolution_note(self) -> str | None:
        return self._resolution_note

    @property
    def is_closed(self) -> bool:
        return self._closed_at is not None

    def close(self, on: datetime, resolution_note: str) -> None:
        if self.is_closed:
            raise ValueError("Это происшествие уже закрыто")
        if on < self._occurred_at:
            raise ValueError("Нельзя закрыть происшествие раньше даты его возникновения")
        if not resolution_note.strip():
            raise ValueError("Укажите, какие меры были приняты")
        self._closed_at = on
        self._resolution_note = resolution_note.strip()

    def __repr__(self) -> str:
        return (
            f"Incident({self._incident_id!r}, {self._severity.value!r}, "
            f"{self._occurred_at.isoformat()!r})"
        )
from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import uuid4
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lab2.source.models.construction.ConstructionSite import ConstructionSite
    from lab2.source.models.people.Employee import Employee


class IncidentSeverity(Enum):
    """Тяжесть несчастного случая."""
    MINOR = "minor"
    SERIOUS = "serious"
    CRITICAL = "critical"


class Incident:
    """Несчастный случай или другое происшествие на строительном объекте."""

    def __init__(
        self,
        site: ConstructionSite,
        occurred_at: datetime,
        description: str,
        severity: IncidentSeverity,
        reported_by: Employee,
        injured_person: Employee | None = None,
        incident_id: str | None = None,
    ) -> None:
        if not description.strip():
            raise ValueError("Описание происшествия не может быть пустым")

        self._incident_id = incident_id or uuid4().hex
        self._site = site
        self._occurred_at = occurred_at
        self._description = description.strip()
        self._severity = severity
        self._reported_by = reported_by
        self._injured_person = injured_person
        self._closed_at: datetime | None = None
        self._resolution_note: str | None = None

    @property
    def incident_id(self) -> str:
        return self._incident_id

    @property
    def site(self) -> ConstructionSite:
        return self._site

    @property
    def occurred_at(self) -> datetime:
        return self._occurred_at

    @property
    def description(self) -> str:
        return self._description

    @property
    def severity(self) -> IncidentSeverity:
        return self._severity

    @property
    def reported_by(self) -> Employee:
        return self._reported_by

    @property
    def injured_person(self) -> Employee | None:
        return self._injured_person

    @property
    def closed_at(self) -> datetime | None:
        return self._closed_at

    @property
    def resolution_note(self) -> str | None:
        return self._resolution_note

    @property
    def is_closed(self) -> bool:
        return self._closed_at is not None

    def close(self, on: datetime, resolution_note: str) -> None:
        if self.is_closed:
            raise ValueError("Это происшествие уже закрыто")
        if on < self._occurred_at:
            raise ValueError("Нельзя закрыть происшествие раньше даты его возникновения")
        if not resolution_note.strip():
            raise ValueError("Укажите, какие меры были приняты")
        self._closed_at = on
        self._resolution_note = resolution_note.strip()

    def __repr__(self) -> str:
        return (
            f"Incident({self._incident_id!r}, {self._severity.value!r}, "
            f"{self._occurred_at.isoformat()!r})"
        )
