class Customer:
    """Заказчик строительной компании."""

    def __init__(
        self,
        customer_id: str,
        name: str,
        contact_person: str = "",
        email: str = "",
        phone: str = "",
        address: str = "",
    ) -> None:
        if not isinstance(customer_id, str) or not customer_id.strip():
            raise ValueError("Идентификатор заказчика не может быть пустым")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Имя или название заказчика не может быть пустым")

        self._customer_id = customer_id.strip()
        self._name = name.strip()
        self._contact_person = self._validate_optional_text(
            contact_person, "Контактное лицо"
        )
        self._email = self._validate_optional_text(email, "Электронная почта")
        self._phone = self._validate_optional_text(phone, "Телефон")
        self._address = self._validate_optional_text(address, "Адрес")

    # --- чтение полей ---
    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def contact_person(self) -> str:
        return self._contact_person

    @property
    def email(self) -> str:
        return self._email

    @property
    def phone(self) -> str:
        return self._phone

    @property
    def address(self) -> str:
        return self._address

    # --- изменение контактных данных ---
    def update_contact_info(
        self,
        contact_person: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        address: str | None = None,
    ) -> None:
        """Обновить переданные контактные данные; None оставляет поле без изменений."""
        if contact_person is not None:
            self._contact_person = self._validate_optional_text(
                contact_person, "Контактное лицо"
            )
        if email is not None:
            self._email = self._validate_optional_text(email, "Электронная почта")
        if phone is not None:
            self._phone = self._validate_optional_text(phone, "Телефон")
        if address is not None:
            self._address = self._validate_optional_text(address, "Адрес")

    @staticmethod
    def _validate_optional_text(value: str, field_name: str) -> str:
        if not isinstance(value, str):
            raise TypeError(f"{field_name} должны быть строкой")
        return value.strip()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Customer) and self._customer_id == other._customer_id

    def __hash__(self) -> int:
        return hash((Customer, self._customer_id))

    def __repr__(self) -> str:
        return f"Customer({self._customer_id!r}, {self._name!r})"
