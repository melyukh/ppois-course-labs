from decimal import Decimal
from source.models.services.MedicalService import MedicalService

class Examination(MedicalService):
    def __init__(self, service_id: str, name: str, cost: Decimal, code: str, requires_equipment: bool = True):
        super().__init__(service_id, name, cost, code)
        self.requires_equipment = requires_equipment
