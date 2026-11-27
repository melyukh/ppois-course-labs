from enum import Enum


class EmployeeRole(Enum):
    """Должность сотрудника строительной компании."""
    WORKER = "worker"                        # рабочий
    FOREMAN = "foreman"                      # бригадир
    ENGINEER = "engineer"                    # инженер
    SITE_MANAGER = "site_manager"            # руководитель объекта
    SAFETY_INSPECTOR = "safety_inspector"    # инспектор по безопасности
    ACCOUNTANT = "accountant"                # бухгалтер

    @property
    def can_approve(self) -> bool:
        """Вправе утверждать документы и объекты."""
        return self in (EmployeeRole.ENGINEER, EmployeeRole.SITE_MANAGER)

    @property
    def can_inspect(self) -> bool:
        return self is EmployeeRole.SAFETY_INSPECTOR