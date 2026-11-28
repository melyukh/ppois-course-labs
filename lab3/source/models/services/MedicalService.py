from decimal import Decimal

class MedicalService:
    def __init__(self, service_id: str, name: str, cost: Decimal, code: str):
        self.service_id = service_id
        self.name = name
        self.cost = Decimal(str(cost))
        self.code = code

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self.code}: {self.name} ({self.cost} руб.)>"
