from enum import Enum


class ContractStatus(Enum):
    """Состояние договора с заказчиком."""
    DRAFT = "draft"              # составлен, не подписан
    ACTIVE = "active"            # подписан, идут работы
    COMPLETED = "completed"      # выполнен и закрыт
    TERMINATED = "terminated"    # расторгнут

    @property
    def is_final(self) -> bool:
        return self in (ContractStatus.COMPLETED, ContractStatus.TERMINATED)

    @property
    def accepts_invoices(self) -> bool:
        return self is ContractStatus.ACTIVE
