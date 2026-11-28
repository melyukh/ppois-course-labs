from datetime import datetime
from source.enums.DiagnosisSeverity import DiagnosisSeverity

class Diagnosis:
    def __init__(self, diagnosis_id: str, icd_code: str, title: str, doctor_id: str, severity: DiagnosisSeverity = DiagnosisSeverity.MODERATE):
        self.diagnosis_id = diagnosis_id
        self.icd_code = icd_code
        self.title = title
        self.doctor_id = doctor_id
        self.severity = severity
        self.created_at = datetime.now()

    def __repr__(self) -> str:
        return f"<Diagnosis {self.icd_code}: {self.title}>"
