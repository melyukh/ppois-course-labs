from enum import Enum

class ApprovalStatus(Enum):
    """Состояние утверждения документа или заказа."""
    DRAFT = "draft"          # черновик
    PENDING = "pending"      # ожидает утверждения
    APPROVED = "approved"    # утверждён
    REJECTED = "rejected"    # отклонён

    @property
    def is_final(self) -> bool:
        return self in (ApprovalStatus.APPROVED, ApprovalStatus.REJECTED)