from enum import Enum

class CertificateKind(Enum):
    """Вид сертификата, допуска или лицензии."""
    SAFETY_BRIEFING = "safety_briefing"            # инструктаж по технике безопасности
    WORK_AT_HEIGHT = "work_at_height"              # работы на высоте
    ELECTRICAL_SAFETY = "electrical_safety"        # электробезопасность
    WELDING = "welding"                            # сварочные работы
    CRANE_OPERATOR = "crane_operator"              # управление краном
    FIRST_AID = "first_aid"                        # первая помощь
    SITE_MANAGER_LICENSE = "site_manager_license"  # лицензия руководителя объекта
    INSPECTOR_LICENSE = "inspector_license"        # лицензия инспектора по безопасности

    @property
    def is_management(self) -> bool:
        """Управленческий допуск (руководитель, инспектор), а не рабочая квалификация."""
        return self in (CertificateKind.SITE_MANAGER_LICENSE, CertificateKind.INSPECTOR_LICENSE)
