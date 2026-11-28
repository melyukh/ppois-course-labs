from source.interfaces.IApprovable import IApprovable
from source.exceptions.AuthorizationError import AuthorizationError


class ApprovalRegistry:
    """Журнал утверждений документов, табелей и заявок."""

    def __init__(self):
        self.records: list[dict] = []

    def approve_item(self, item: IApprovable, approver_id: str, reason: str = "") -> None:
        if not approver_id:
            raise AuthorizationError("Не указан идентификатор утверждающего лица")
        item.approve(approver_id)
        self.records.append({
            "item": item,
            "approver_id": approver_id,
            "reason": reason,
        })
