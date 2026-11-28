from source.exceptions.MedicalLabError import MedicalLabError

class EquipmentUnavailableError(MedicalLabError):
    """Оборудование неисправно, на ремонте или занято."""
    pass
