from decimal import Decimal
from source.models.services.MedicalService import MedicalService

class Surgery(MedicalService):
    def __init__(self, service_id: str, name: str, cost: Decimal, code: str, operating_room_required: bool = True):
        super().__init__(service_id, name, cost, code)
        self.operating_room_required = operating_room_required
