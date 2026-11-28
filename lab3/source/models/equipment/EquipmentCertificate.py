from datetime import date

class EquipmentCertificate:
    def __init__(self, cert_id: str, equipment_id: str, cert_number: str, valid_until: date):
        self.cert_id = cert_id
        self.equipment_id = equipment_id
        self.cert_number = cert_number
        self.valid_until = valid_until

    def is_valid(self, on_date: date | None = None) -> bool:
        check_date = on_date or date.today()
        return self.valid_until >= check_date
