from abc import ABC, abstractmethod
from datetime import date

class ICertifiable(ABC):
    @abstractmethod
    def issue_certificate(self, cert_number: str, valid_until: date) -> None:
        """Выдать медицинскую лицензию или сертификат."""
        pass

    @abstractmethod
    def has_valid_certificate(self, on_date: date | None = None) -> bool:
        """Проверить актуальность сертификата/лицензии."""
        pass
