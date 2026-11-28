from enum import Enum

class PatientStatus(str, Enum):
    OUTPATIENT = "outpatient"
    HOSPITALIZED = "hospitalized"
    DISCHARGED = "discharged"
