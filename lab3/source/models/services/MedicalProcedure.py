from decimal import Decimal
from source.models.services.MedicalService import MedicalService

class MedicalProcedure(MedicalService):
    def __init__(self, service_id: str, name: str, cost: Decimal, code: str, duration_minutes: int = 30):
        super().__init__(service_id, name, cost, code)
        self.duration_minutes = duration_minutes
