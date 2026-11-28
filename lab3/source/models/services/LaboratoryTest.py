from decimal import Decimal
from source.models.services.MedicalService import MedicalService

class LaboratoryTest(MedicalService):
    def __init__(self, service_id: str, name: str, cost: Decimal, code: str, processing_days: int = 1):
        super().__init__(service_id, name, cost, code)
        self.processing_days = processing_days
