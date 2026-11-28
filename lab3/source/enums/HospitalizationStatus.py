from enum import Enum

class HospitalizationStatus(str, Enum):
    ADMITTED = "admitted"
    ACTIVE = "active"
    DISCHARGED = "discharged"
