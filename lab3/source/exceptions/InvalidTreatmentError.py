from source.exceptions.MedicalLabError import MedicalLabError

class InvalidTreatmentError(MedicalLabError):
    """Некорректное назначение, госпитализация или выписка пациента."""
    pass
