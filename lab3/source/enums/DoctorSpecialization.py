from enum import Enum

class DoctorSpecialization(str, Enum):
    THERAPIST = "therapist"
    CARDIOLOGIST = "cardiologist"
    SURGEON = "surgeon"
    NEUROLOGIST = "neurologist"
    PEDIATRICIAN = "pediatrician"
    DENTIST = "dentist"
    RADIOLOGIST = "radiologist"
