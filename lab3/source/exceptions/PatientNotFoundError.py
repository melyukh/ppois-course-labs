from source.exceptions.MedicalLabError import MedicalLabError

class PatientNotFoundError(MedicalLabError):
    """Пациент или связанная медицинская запись не найдены."""
    pass
