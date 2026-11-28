from enum import Enum

class DepartmentType(str, Enum):
    THERAPY = "therapy"
    CARDIOLOGY = "cardiology"
    SURGERY = "surgery"
    DIAGNOSTICS = "diagnostics"
    ADMINISTRATION = "administration"
