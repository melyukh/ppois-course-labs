from enum import Enum

class ShiftStatus(str, Enum):
    PLANNED = "planned"
    COMPLETED = "completed"
    APPROVED = "approved"
