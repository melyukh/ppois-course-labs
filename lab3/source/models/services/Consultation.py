from decimal import Decimal
from source.models.services.MedicalService import MedicalService

class Consultation(MedicalService):
    def __init__(self, service_id: str, name: str, cost: Decimal, code: str, doctor_specialization: str):
        super().__init__(service_id, name, cost, code)
        self.doctor_specialization = doctor_specialization
