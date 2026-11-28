from source.exceptions.MedicalLabError import MedicalLabError

class InvalidMedicalLicenseError(MedicalLabError):
    """Просроченная, недействительная или отсутствующая лицензия/сертификат."""
    pass
