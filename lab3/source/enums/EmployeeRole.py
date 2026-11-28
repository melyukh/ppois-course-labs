from enum import Enum

class EmployeeRole(str, Enum):
    DOCTOR = "doctor"
    NURSE = "nurse"
    ACCOUNTANT = "accountant"
    DEPARTMENT_HEAD = "department_head"
    TECHNICIAN = "technician"
