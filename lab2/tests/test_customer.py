"""Заказчик: Customer."""
import pytest

from lab2.source.models.people.Customer import Customer


@pytest.mark.parametrize("customer_id, name", [("", "ООО"), ("  ", "ООО"), ("c1", ""), ("c1", "  "), (5, "ООО"), ("c1", None)])
def test_customer_requires_id_and_name(customer_id, name):
    with pytest.raises(ValueError):
        Customer(customer_id, name)


@pytest.mark.parametrize("field", ["contact_person", "email", "phone", "address"])
def test_customer_optional_fields_must_be_strings(field):
    with pytest.raises(TypeError):
        Customer("c1", "ООО", **{field: 123})


def test_customer_strips_values():
    customer = Customer(" c1 ", " ООО Строй ", " Иван ", " a@b.by ", " +375 ", " Минск ")
    assert (customer.customer_id, customer.name, customer.contact_person) == ("c1", "ООО Строй", "Иван")
    assert (customer.email, customer.phone, customer.address) == ("a@b.by", "+375", "Минск")


def test_customer_update_contact_info():
    customer = Customer("c1", "ООО", "Иван", "a@b.by", "1", "Минск")
    customer.update_contact_info(email=" new@b.by ", phone="")
    assert customer.email == "new@b.by" and customer.phone == ""          # пустая строка очищает поле
    assert customer.contact_person == "Иван" and customer.address == "Минск"   # None оставляет как было
    with pytest.raises(TypeError):
        customer.update_contact_info(address=5)


def test_customer_equality_by_id():
    a, b = Customer("c1", "Первое"), Customer("c1", "Другое имя")
    assert a == b and hash(a) == hash(b) and len({a, b}) == 1
    assert a != Customer("c2", "Первое") and a != "c1"
