from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import uuid4
from typing import TYPE_CHECKING

from lab2.source.enums.ApprovalStatus import ApprovalStatus
from lab2.source.enums.EmployeeRole import EmployeeRole
from lab2.source.exceptions.ApprovalError import InvalidApprovalStateError
from lab2.source.exceptions.AuthorizationError import NotAuthorizedError
from lab2.source.models.people.Employee import Employee
from lab2.source.models.people.Supplier import Supplier
from lab2.source.models.resources.Material import Material
from lab2.source.enums.CertificateKind import CertificateKind


@dataclass(frozen=True)
class PurchaseOrderItem:
    """Одна позиция заказа на закупку."""

    material: Material
    quantity: float
    unit_price: float

    @property
    def total(self) -> float:
        return round(self.quantity * self.unit_price, 2)


class PurchaseOrder:
    """Заказ поставщику на закупку материалов с процессом утверждения."""

    def __init__(
        self,
        order_id: str,
        supplier: Supplier,
        created_on: date,
        delivery_date: date | None = None,
    ) -> None:
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("Идентификатор заказа не может быть пустым")
        if not isinstance(supplier, Supplier):
            raise TypeError("Ожидается объект Supplier")
        if delivery_date is not None and delivery_date < created_on:
            raise ValueError("Дата поставки не может быть раньше даты создания")

        self._order_id = order_id.strip()
        self._supplier = supplier
        self._created_on = created_on
        self._delivery_date = delivery_date
        self._items: list[PurchaseOrderItem] = []
        self._status = ApprovalStatus.DRAFT
        self._approved_by: Employee | None = None
        self._approval_date: date | None = None
        self._rejection_reason: str | None = None

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def supplier(self) -> Supplier:
        return self._supplier

    @property
    def created_on(self) -> date:
        return self._created_on

    @property
    def delivery_date(self) -> date | None:
        return self._delivery_date

    @property
    def items(self) -> list[PurchaseOrderItem]:
        return list(self._items)

    @property
    def total_amount(self) -> float:
        return round(sum(item.total for item in self._items), 2)

    # --- IApprovable ---
    @property
    def status(self) -> ApprovalStatus:
        return self._status

    @property
    def approved_by(self) -> Employee | None:
        return self._approved_by

    @property
    def approval_date(self) -> date | None:
        return self._approval_date

    @property
    def rejection_reason(self) -> str | None:
        return self._rejection_reason

    def add_item(
        self,
        material: Material,
        quantity: float,
        unit_price: float | None = None,
    ) -> None:
        if self._status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("Изменять можно только черновик заказа")
        if not isinstance(material, Material):
            raise TypeError("Ожидается объект Material")
        self._validate_positive_number(quantity, "Количество")
        price = material.unit_price if unit_price is None else unit_price
        self._validate_non_negative_number(price, "Цена")
        self._items.append(PurchaseOrderItem(material, float(quantity), float(price)))

    def remove_item(self, index: int) -> None:
        if self._status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("Изменять можно только черновик заказа")
        if not 0 <= index < len(self._items):
            raise IndexError("Неверный индекс позиции заказа")
        self._items.pop(index)

    def set_delivery_date(self, delivery_date: date) -> None:
        if self._status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("Изменять можно только черновик заказа")
        if delivery_date < self._created_on:
            raise ValueError("Дата поставки не может быть раньше даты создания")
        self._delivery_date = delivery_date

    def submit_for_approval(self) -> None:
        if self._status is not ApprovalStatus.DRAFT:
            raise InvalidApprovalStateError("На утверждение можно отправить только черновик")
        if not self._items:
            raise InvalidApprovalStateError("Нельзя отправить пустой заказ")
        self._status = ApprovalStatus.PENDING

    def can_be_approved_by(self, employee: Employee) -> bool:
        return employee.role.can_approve

    def approve(self, by: Employee, on: date) -> None:
        self._check_pending()
        self._check_approver(by)
        if not by.has_valid_certificate(CertificateKind.SITE_MANAGER_LICENSE, on):
            raise NotAuthorizedError(
                f"У {by.name} нет действующей лицензии руководителя объекта на {on}"
            )
        self._status = ApprovalStatus.APPROVED
        self._approved_by = by
        self._approval_date = on

    def reject(self, by: Employee, reason: str) -> None:
        self._check_pending()
        self._check_approver(by)
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Нужно указать причину отклонения")
        self._status = ApprovalStatus.REJECTED
        self._approved_by = by
        self._rejection_reason = reason.strip()

    def is_approved(self) -> bool:
        return self._status is ApprovalStatus.APPROVED

    def _check_pending(self) -> None:
        if self._status is not ApprovalStatus.PENDING:
            raise InvalidApprovalStateError(
                "Утвердить или отклонить можно только заказ, ожидающий решения"
            )

    @staticmethod
    def _check_approver(employee: Employee) -> None:
        if not isinstance(employee, Employee) or not employee.role.can_approve:
            raise NotAuthorizedError("Сотрудник не вправе утверждать заказы")

    @staticmethod
    def _validate_positive_number(value: float, field: str) -> None:
        PurchaseOrder._validate_non_negative_number(value, field)
        if value == 0:
            raise ValueError(f"{field} должно быть больше нуля")

    @staticmethod
    def _validate_non_negative_number(value: float, field: str) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{field} должно быть числом")
        if value < 0:
            raise ValueError(f"{field} не может быть отрицательным")

    def __eq__(self, other: object) -> bool:
        return isinstance(other, PurchaseOrder) and self._order_id == other._order_id

    def __hash__(self) -> int:
        return hash((PurchaseOrder, self._order_id))

    def __repr__(self) -> str:
        return f"PurchaseOrder({self._order_id!r}, {self._supplier.name!r}, {self._status.value!r})"
