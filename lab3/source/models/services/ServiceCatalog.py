from source.models.services.MedicalService import MedicalService

class ServiceCatalog:
    def __init__(self):
        self.services: dict[str, MedicalService] = {}

    def add_service(self, service: MedicalService) -> None:
        self.services[service.service_id] = service

    def get_service(self, service_id: str) -> MedicalService | None:
        return self.services.get(service_id)
