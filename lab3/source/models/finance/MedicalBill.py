from decimal import Decimal

class MedicalBill:
    def __init__(self, bill_id: str, patient_id: str):
        self.bill_id = bill_id
        self.patient_id = patient_id
        self.services: list[dict] = []

    def add_service(self, service_id: str, name: str, cost: Decimal) -> None:
        self.services.append({"service_id": service_id, "name": name, "cost": Decimal(str(cost))})

    def calculate_total(self) -> Decimal:
        return sum((s["cost"] for s in self.services), Decimal("0.00"))
