from source.exceptions.MedicalLabError import MedicalLabError

class AuthorizationError(MedicalLabError):
    """Недостаточно прав или роли для выполнения операции."""
    pass
