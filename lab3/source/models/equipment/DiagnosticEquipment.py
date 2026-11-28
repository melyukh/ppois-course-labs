from source.models.equipment.MedicalEquipment import MedicalEquipment

class DiagnosticEquipment(MedicalEquipment):
    def __init__(self, equipment_id: str, name: str, serial_number: str, department_id: str, modality: str):
        super().__init__(equipment_id, name, serial_number, department_id)
        self.modality = modality  # e.g., ECG, MRI, Ultrasound
