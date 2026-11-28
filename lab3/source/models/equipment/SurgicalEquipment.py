from source.models.equipment.MedicalEquipment import MedicalEquipment

class SurgicalEquipment(MedicalEquipment):
    def __init__(self, equipment_id: str, name: str, serial_number: str, department_id: str, is_sterile: bool = True):
        super().__init__(equipment_id, name, serial_number, department_id)
        self.is_sterile = is_sterile
