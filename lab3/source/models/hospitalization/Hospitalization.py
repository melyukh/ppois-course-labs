from datetime import date
from source.enums.HospitalizationStatus import HospitalizationStatus

class Hospitalization:
    def __init__(self, hospitalization_id: str, patient_id: str, ward_id: str, attending_doctor_id: str):
        self.hospitalization_id = hospitalization_id
        self.patient_id = patient_id
        self.ward_id = ward_id
        self.attending_doctor_id = attending_doctor_id
        self.admission_date = date.today()
        self.discharge_date: date | None = None
        self.status = HospitalizationStatus.ADMITTED

    def activate(self) -> None:
        self.status = HospitalizationStatus.ACTIVE

    def discharge(self, discharge_date: date | None = None) -> None:
        self.discharge_date = discharge_date or date.today()
        self.status = HospitalizationStatus.DISCHARGED
