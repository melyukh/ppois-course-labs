from source.exceptions.MedicalLabError import MedicalLabError

class InvalidPaymentError(MedicalLabError):
    """Ошибка при выставлении счёта, оплате или возврате средств."""
    pass
