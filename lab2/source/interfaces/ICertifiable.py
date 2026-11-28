from typing import Protocol, List
from lab2.source.models.safety.Certificate import Certificate
from lab2.source.enums.CertificateKind import CertificateKind
from datetime import date

class ICertifiable(Protocol):
    """Объект, которому нужны действующие сертификаты, допуски или лицензии."""

    @property
    def certificates(self) -> List[Certificate]:
        """Копия списка сертификатов."""
        ...

    def add_certificate(self, certificate: Certificate) -> None:
        """Добавить сертификат. Бросает исключение, если он уже истёк."""
        ...

    def revoke_certificate(self, certificate: Certificate, reason: str) -> None:
        """Аннулировать сертификат с указанием причины."""
        ...

    def has_valid_certificate(self, kind: CertificateKind, on: date) -> bool:
        """Есть ли действующий на дату сертификат нужного вида."""
        ...

    def get_valid_certificates(self, on: date) -> List[Certificate]: ...

    def get_expiring_certificates(self, on: date, within_days: int) -> List[Certificate]:
        """Сертификаты, срок которых истекает в ближайшие within_days дней."""
        ...

    def days_until_expiry(self, kind: CertificateKind, on: date) -> int | None:
        """Дней до истечения (None, если сертификата такого вида нет)."""
        ...