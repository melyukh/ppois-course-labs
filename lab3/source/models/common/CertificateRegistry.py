from datetime import date
from source.interfaces.ICertifiable import ICertifiable
from source.exceptions.InvalidMedicalLicenseError import InvalidMedicalLicenseError


class CertificateRegistry:
    """Реестр медицинских лицензий и сертификатов."""

    def __init__(self):
        self.issued_certificates: list[dict] = []

    def register_certificate(self, holder: ICertifiable, cert_number: str, valid_until: date) -> None:
        if not cert_number:
            raise InvalidMedicalLicenseError("Номер сертификата не может быть пустым")
        holder.issue_certificate(cert_number, valid_until)
        self.issued_certificates.append({
            "holder": holder,
            "cert_number": cert_number,
            "valid_until": valid_until,
        })

    def verify(self, holder: ICertifiable, on_date: date | None = None) -> bool:
        return holder.has_valid_certificate(on_date=on_date)
