from source.enums.DepartmentType import DepartmentType

class Department:
    def __init__(self, department_id: str, name: str, dept_type: DepartmentType, head_id: str | None = None):
        self.department_id = department_id
        self.name = name
        self.dept_type = dept_type
        self.head_id = head_id
        self.employee_ids: list[str] = []

    def add_employee(self, employee_id: str) -> None:
        if employee_id not in self.employee_ids:
            self.employee_ids.append(employee_id)
