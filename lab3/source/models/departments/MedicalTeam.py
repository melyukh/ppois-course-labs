class MedicalTeam:
    def __init__(self, team_id: str, leader_doctor_id: str):
        self.team_id = team_id
        self.leader_doctor_id = leader_doctor_id
        self.member_ids: list[str] = []

    def add_member(self, employee_id: str) -> None:
        if employee_id not in self.member_ids:
            self.member_ids.append(employee_id)
