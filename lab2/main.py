from __future__ import annotations

import importlib
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def try_import(module_path: str, attr: str | None = None) -> Any:
    """Безопасный импорт модуля/атрибута из lab2.source.* для постепенного подключения реальных классов."""
    try:
        mod = importlib.import_module(module_path)
        return getattr(mod, attr) if attr else mod
    except Exception:
        return None


def collect_domain_exceptions() -> tuple[type[BaseException], ...]:
    """Собирает пользовательские исключения из lab2/source/exceptions/."""
    exc_modules = [
        ("lab2.source.exceptions.ShiftsErrors", None),
        ("lab2.source.exceptions.PaymentsErrors", None),
        ("lab2.source.exceptions.CretificatesErrors", None),
        ("lab2.source.exceptions.SchedulesErrors", None),
        ("lab2.source.exceptions.AuthorizationError", None),
        ("lab2.source.exceptions.SiteError", None),
        ("lab2.source.exceptions.ViolationError", None),
        ("lab2.source.exceptions.ApprovalError", None),
        ("lab2.source.exceptions.ContractsErrors", None),
    ]
    found: list[type[BaseException]] = []
    for mod_name, _ in exc_modules:
        mod = try_import(mod_name)
        if mod is None:
            continue
        for obj_name in dir(mod):
            obj = getattr(mod, obj_name)
            if (
                isinstance(obj, type)
                and issubclass(obj, BaseException)
                and obj.__module__ == mod.__name__
            ):
                found.append(obj)
    return tuple(found)


DOMAIN_EXCEPTIONS = collect_domain_exceptions()


class Lab2State:
    def __init__(self) -> None:
        self._seq = 0
        # Planning & Construction
        self.projects: dict[str, dict[str, Any]] = {}
        self.milestones: dict[str, dict[str, Any]] = {}
        self.tasks: dict[str, dict[str, Any]] = {}
        self.crews: dict[str, dict[str, Any]] = {}
        self.blueprints: dict[str, dict[str, Any]] = {}
        self.sites: dict[str, dict[str, Any]] = {}
        self.shifts: dict[str, dict[str, Any]] = {}
        # People
        self.employees: dict[str, dict[str, Any]] = {}
        self.contractors: dict[str, dict[str, Any]] = {}
        # Finance & Contracts
        self.budgets: dict[str, dict[str, Any]] = {}
        self.payrolls: list[dict[str, Any]] = []
        self.payments: list[dict[str, Any]] = []
        self.expenses: list[dict[str, Any]] = []
        self.contracts: dict[str, dict[str, Any]] = {}
        self.estimates: dict[str, dict[str, Any]] = {}
        self.invoices: dict[str, dict[str, Any]] = {}
        self.penalties: list[dict[str, Any]] = []
        # Resources
        self.warehouses: dict[str, dict[str, Any]] = {}
        self.stock: list[dict[str, Any]] = []
        self.equipment: dict[str, dict[str, Any]] = {}
        self.orders: list[dict[str, Any]] = []
        # Safety
        self.certificates: list[dict[str, Any]] = []
        self.violations: list[dict[str, Any]] = []
        self.inspections: list[dict[str, Any]] = []
        self.incidents: list[dict[str, Any]] = []
        self.trainings: list[dict[str, Any]] = []
        # Reports & Approvals
        self.reports: list[dict[str, Any]] = []
        self.approvals: list[dict[str, Any]] = []

    def uid(self, prefix: str) -> str:
        self._seq += 1
        return f"{prefix}-{self._seq:03d}"


def p_str(label: str, default: str | None = None) -> str:
    hint = f" [{default}]" if default is not None else ""
    val = input(f"  {label}{hint}: ").strip()
    return val if val else (default or "")


def p_float(label: str, default: float) -> float:
    while True:
        raw = input(f"  {label} [{default}]: ").strip()
        if not raw:
            return default
        try:
            return float(raw.replace(",", "."))
        except ValueError:
            print("  ! Введите число.")


def p_int(label: str, default: int) -> int:
    while True:
        raw = input(f"  {label} [{default}]: ").strip()
        if not raw:
            return default
        try:
            return int(raw)
        except ValueError:
            print("  ! Введите целое число.")


def pick_key(mapping: dict[str, dict[str, Any]], title: str, allow_empty: bool = False) -> str | None:
    if not mapping:
        if not allow_empty:
            print(f"  ! Список '{title}' пуст.")
        return None
    print(f"  Доступные {title}:")
    for k, v in mapping.items():
        label = v.get("name") or v.get("full_name") or v.get("title") or v.get("code") or ""
        print(f"    - {k} ({label})")
    default_k = next(iter(mapping)) if not allow_empty else ""
    chosen = p_str(f"Выберите ID ({title})", default_k)
    if not chosen and allow_empty:
        return None
    if chosen not in mapping:
        print(f"  ! ID '{chosen}' не найден.")
        return None
    return chosen


# --- 1. ПЛАНИРОВАНИЕ И ПЛОЩАДКИ ---

def cmd_create_project(st: Lab2State) -> None:
    pid = st.uid("PRJ")
    name = p_str("Название проекта", f"Жилой комплекс {pid}")
    code = p_str("Код проекта", pid)
    budget_limit = p_float("Лимит бюджета", 5_000_000.0)
    proj = {
        "id": pid,
        "code": code,
        "name": name,
        "status": "ACTIVE",
        "created_at": date.today().isoformat(),
    }
    budget = {
        "id": st.uid("BDG"),
        "project_id": pid,
        "limit": budget_limit,
        "spent": 0.0,
    }
    st.projects[pid] = proj
    st.budgets[pid] = budget
    print(f"  [OK] Проект: {proj} | Бюджет: {budget}")


def cmd_create_site_and_shift(st: Lab2State) -> None:
    pid = pick_key(st.projects, "проекты", allow_empty=True)
    sid = st.uid("SITE")
    site = {
        "id": sid,
        "project_id": pid,
        "name": p_str("Площадка", f"Участок {sid}"),
        "status": p_str("Статус площадки (SiteStatus)", "OPEN").upper(),
    }
    st.sites[sid] = site

    sh_id = st.uid("SHF")
    shift = {
        "id": sh_id,
        "site_id": sid,
        "shift_type": p_str("Тип смены (DAY/NIGHT/EVENING)", "DAY").upper(),
        "status": p_str("Статус смены (PLANNED/IN_PROGRESS/COMPLETED)", "PLANNED").upper(),
        "hours": p_float("Длительность смены (ч)", 8.0),
    }
    st.shifts[sh_id] = shift
    print(f"  [OK] Площадка: {site} | Смена: {shift}")


def cmd_plan_work_item(st: Lab2State) -> None:
    pid = pick_key(st.projects, "проекты", allow_empty=True)
    kind = p_str("Сущность планирования (milestone / task / crew / blueprint)", "task").lower()
    item_id = st.uid(kind[:3].upper())
    title = p_str("Наименование / шифр", f"{kind.capitalize()} {item_id}")
    record = {"id": item_id, "project_id": pid, "kind": kind, "title": title, "status": "NEW"}
    if kind == "milestone":
        st.milestones[item_id] = record
    elif kind == "crew":
        record["members"] = p_int("Численность бригады", 6)
        st.crews[item_id] = record
    elif kind == "blueprint":
        record["version"] = p_str("Версия чертежа", "v1.0")
        record["approved"] = False
        st.blueprints[item_id] = record
    else:
        record["hours_est"] = p_float("Оценка трудозатрат (ч)", 24.0)
        st.tasks[item_id] = record
    print(f"  [OK] Добавлено ({kind}): {record}")


# --- 2. ЛЮДИ И КОНТРАГЕНТЫ ---

def cmd_create_employee(st: Lab2State) -> None:
    eid = st.uid("EMP")
    emp = {
        "id": eid,
        "full_name": p_str("ФИО", f"Иванов И.И. ({eid})"),
        "role": p_str(
            "Роль (SITE_MANAGER/ENGINEER/FOREMAN/ACCOUNTANT/SAFETY_INSPECTOR)",
            "ENGINEER",
        ).upper(),
        "hourly_rate": p_float("Часовая ставка", 65.0),
        "project_id": pick_key(st.projects, "проекты", allow_empty=True),
        "active": True,
    }
    st.employees[eid] = emp
    print(f"  [OK] Сотрудник: {emp}")


def cmd_create_counterparty(st: Lab2State) -> None:
    cid = st.uid("CP")
    cp_type = p_str("Тип контрагента (SUPPLIER / SUBCONTRACTOR / CUSTOMER)", "SUPPLIER").upper()
    cp = {
        "id": cid,
        "type": cp_type,
        "name": p_str("Название компании", f"Компания {cid}"),
        "rating": p_float("Рейтинг/надёжность", 4.5),
    }
    st.contractors[cid] = cp
    print(f"  [OK] Контрагент: {cp}")


# --- 3. ФИНАНСЫ, ЗП И ДОГОВОРЫ ---

def cmd_pay_salary(st: Lab2State) -> None:
    eid = pick_key(st.employees, "сотрудники")
    if not eid:
        return
    emp = st.employees[eid]
    hours = p_float("Отработано часов", 160.0)
    bonus = p_float("Премия", 0.0)
    deduction = p_float("Удержания / штрафы", 0.0)
    net = round(max(0.0, emp["hourly_rate"] * hours + bonus - deduction), 2)

    pid = emp.get("project_id")
    if pid and pid in st.budgets:
        b = st.budgets[pid]
        if b["spent"] + net > b["limit"]:
            print(f"  [!] Превышен лимит бюджета проекта {pid}: потрачено {b['spent']}, нужно +{net}, лимит {b['limit']}.")
        b["spent"] = round(b["spent"] + net, 2)

    rec = {
        "id": st.uid("PAY"),
        "employee_id": eid,
        "project_id": pid,
        "hours": hours,
        "bonus": bonus,
        "deduction": deduction,
        "net_amount": net,
        "paid_at": datetime.now().isoformat(timespec="seconds"),
    }
    st.payrolls.append(rec)
    st.payments.append({"id": st.uid("PMT"), "kind": "PAYROLL", "ref_id": rec["id"], "amount": net})
    print(f"  [OK] Выплачена ЗП: {rec}")


def cmd_expense_and_contract(st: Lab2State) -> None:
    mode = p_str("Операция (expense / contract / invoice / penalty)", "expense").lower()
    pid = pick_key(st.projects, "проекты", allow_empty=True)
    amount = p_float("Сумма", 15_000.0)

    if mode == "contract":
        c_id = st.uid("CNT")
        rec = {
            "id": c_id,
            "project_id": pid,
            "counterparty_id": pick_key(st.contractors, "контрагенты", allow_empty=True),
            "title": p_str("Предмет договора", f"Договор {c_id}"),
            "amount": amount,
            "status": "ACTIVE",
        }
        st.contracts[c_id] = rec
        print(f"  [OK] Договор: {rec}")
    elif mode == "invoice":
        i_id = st.uid("INV")
        rec = {
            "id": i_id,
            "project_id": pid,
            "amount": amount,
            "status": p_str("Статус счёта (ISSUED/PAID/OVERDUE)", "ISSUED").upper(),
        }
        st.invoices[i_id] = rec
        print(f"  [OK] Счёт: {rec}")
    elif mode == "penalty":
        rec = {
            "id": st.uid("PNL"),
            "project_id": pid,
            "reason": p_str("Основание штрафа/неустойки", "Нарушение сроков"),
            "amount": amount,
        }
        st.penalties.append(rec)
        print(f"  [OK] Штраф/неустойка: {rec}")
    else:
        rec = {
            "id": st.uid("EXP"),
            "project_id": pid,
            "category": p_str("Категория расхода (ExpenseCategory)", "OPERATIONAL").upper(),
            "amount": amount,
        }
        st.expenses.append(rec)
        if pid and pid in st.budgets:
            st.budgets[pid]["spent"] = round(st.budgets[pid]["spent"] + amount, 2)
        print(f"  [OK] Расход: {rec}")


# --- 4. РЕСУРСЫ, СКЛАД И ЗАКУПКИ ---

def cmd_resources(st: Lab2State) -> None:
    mode = p_str("Действие (order / warehouse / equipment)", "order").lower()
    pid = pick_key(st.projects, "проекты", allow_empty=True)

    if mode == "warehouse":
        wid = st.uid("WHS")
        wh = {"id": wid, "project_id": pid, "name": p_str("Склад", f"Склад {wid}")}
        st.warehouses[wid] = wh
        mat = p_str("Материал", "Цемент М500")
        qty = p_float("Количество на приход", 50.0)
        entry = {
            "id": st.uid("STK"),
            "warehouse_id": wid,
            "material": mat,
            "category": p_str("Категория (MaterialCategory)", "CEMENT").upper(),
            "unit": p_str("Ед. изм. (WorkUnit)", "TON").upper(),
            "quantity": qty,
        }
        st.stock.append(entry)
        print(f"  [OK] Склад: {wh} | Приход: {entry}")
    elif mode == "equipment":
        eq_id = st.uid("EQP")
        eq = {
            "id": eq_id,
            "project_id": pid,
            "name": p_str("Техника/оборудование", "Автокран 25т"),
            "status": "AVAILABLE",
            "daily_rate": p_float("Ставка аренды/сутки", 4500.0),
        }
        st.equipment[eq_id] = eq
        print(f"  [OK] Оборудование: {eq}")
    else:
        mat = p_str("Материал/ресурс", "Арматура А500С")
        qty = p_float("Количество", 120.0)
        price = p_float("Цена за единицу", 110.0)
        order = {
            "id": st.uid("ORD"),
            "project_id": pid,
            "material": mat,
            "category": p_str("Категория (MaterialCategory)", "STEEL").upper(),
            "unit": p_str("Ед. изм. (WorkUnit)", "KG").upper(),
            "quantity": qty,
            "unit_price": price,
            "total": round(qty * price, 2),
            "status": "ORDERED",
        }
        st.orders.append(order)
        print(f"  [OK] Заказ ресурсов: {order}")


# --- 5. БЕЗОПАСНОСТЬ, ПРОВЕРКИ И СЕРТИФИКАЦИЯ ---

def cmd_safety(st: Lab2State) -> None:
    mode = p_str("Событие (certificate / inspection / violation / incident / training)", "certificate").lower()
    target = p_str("ID объекта / сотрудника / оборудования", next(iter(st.employees), "SITE-001"))

    if mode == "inspection":
        rec = {
            "id": st.uid("INSP"),
            "target_id": target,
            "inspector": p_str("Инспектор", "SafetyInspector"),
            "passed": p_str("Проверка пройдена? (y/n)", "y").lower() == "y",
            "notes": p_str("Замечания", "Нарушений не выявлено"),
        }
        st.inspections.append(rec)
        print(f"  [OK] Акт проверки: {rec}")
    elif mode == "violation":
        rec = {
            "id": st.uid("VIO"),
            "target_id": target,
            "severity": p_str("Тяжесть (LOW/MEDIUM/HIGH/CRITICAL)", "MEDIUM").upper(),
            "description": p_str("Описание нарушения", "Отсутствие каски в зоне работ"),
        }
        st.violations.append(rec)
        print(f"  [OK] Нарушение: {rec}")
    elif mode == "incident":
        rec = {
            "id": st.uid("INC"),
            "target_id": target,
            "description": p_str("Описание инцидента", "Нештатная ситуация на участке"),
            "resolved": False,
        }
        st.incidents.append(rec)
        print(f"  [OK] Инцидент: {rec}")
    elif mode == "training":
        rec = {
            "id": st.uid("TRN"),
            "employee_id": target,
            "topic": p_str("Тема инструктажа", "Охрана труда на высоте"),
            "date": date.today().isoformat(),
        }
        st.trainings.append(rec)
        print(f"  [OK] Инструктаж: {rec}")
    else:
        rec = {
            "id": st.uid("CERT"),
            "target_id": target,
            "kind": p_str("Вид сертификата (CertificateKind)", "SAFETY").upper(),
            "issued_by": p_str("Кем выдан", "CertificationBody"),
            "valid_until_days": p_int("Срок действия (дней)", 365),
        }
        st.certificates.append(rec)
        print(f"  [OK] Сертификат: {rec}")


# --- 6. ОТЧЁТНОСТЬ И СОГЛАСОВАНИЯ ---

def cmd_reports_and_approvals(st: Lab2State) -> None:
    mode = p_str("Действие (work / time / volume / log / approval)", "work").lower()
    pid = pick_key(st.projects, "проекты", allow_empty=True)

    if mode == "approval":
        rec = {
            "id": st.uid("APR"),
            "project_id": pid,
            "entity_ref": p_str("ID согласуемого объекта", ""),
            "status": p_str("Статус (PENDING/APPROVED/REJECTED)", "APPROVED").upper(),
            "comment": p_str("Комментарий", "Согласовано"),
        }
        st.approvals.append(rec)
        print(f"  [OK] Согласование: {rec}")
        return

    if mode not in {"work", "time", "volume", "log"}:
        mode = "work"
    rec = {
        "id": st.uid("REP"),
        "project_id": pid,
        "report_type": mode,
        "metric": p_float("Числовой показатель (часы / объём / %)", 100.0),
        "summary": p_str("Описание отчёта", "Плановые работы выполнены"),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    st.reports.append(rec)
    print(f"  [OK] Отчёт ({mode}): {rec}")


# --- 7. СВОДКА ПО ВСЕМ ДОМЕНАМ ---

def cmd_summary(st: Lab2State) -> None:
    print("\n=== СВОДКА ПО ДОМЕНАМ ===")
    print(f"Проекты: {len(st.projects)} | Площадки: {len(st.sites)} | Смены: {len(st.shifts)}")
    print(
        f"Вехи: {len(st.milestones)} | Задачи: {len(st.tasks)} | "
        f"Бригады: {len(st.crews)} | Чертежи: {len(st.blueprints)}"
    )
    print(f"Сотрудники: {len(st.employees)} | Контрагенты: {len(st.contractors)}")
    print(
        f"Выплаты ЗП: {len(st.payrolls)} | Платежи: {len(st.payments)} | Расходы: {len(st.expenses)}"
    )
    print(
        f"Договоры: {len(st.contracts)} | Счета: {len(st.invoices)} | Штрафы: {len(st.penalties)}"
    )
    print(
        f"Склады: {len(st.warehouses)} | Приходы: {len(st.stock)} | "
        f"Техника: {len(st.equipment)} | Заказы: {len(st.orders)}"
    )
    print(
        f"Сертификаты: {len(st.certificates)} | Проверки: {len(st.inspections)} | "
        f"Нарушения: {len(st.violations)} | Инциденты: {len(st.incidents)} | "
        f"Инструктажи: {len(st.trainings)}"
    )
    print(f"Отчёты: {len(st.reports)} | Согласования: {len(st.approvals)}")
    for pid, b in st.budgets.items():
        print(f"  Бюджет {pid}: потрачено {b['spent']} из {b['limit']}")
    print("=========================\n")


def main() -> None:
    st = Lab2State()
    menu = {
        "1": ("Создать проект и бюджет", cmd_create_project),
        "2": ("Создать площадку и смену", cmd_create_site_and_shift),
        "3": ("Планирование (веха / задача / бригада / чертёж)", cmd_plan_work_item),
        "4": ("Создать сотрудника", cmd_create_employee),
        "5": ("Создать контрагента (поставщик/подрядчик/заказчик)", cmd_create_counterparty),
        "6": ("Выплатить ЗП", cmd_pay_salary),
        "7": ("Расход / договор / счёт / штраф", cmd_expense_and_contract),
        "8": ("Ресурсы (заказ / склад / оборудование)", cmd_resources),
        "9": ("Безопасность (сертификат/проверка/нарушение/инцидент/инструктаж)", cmd_safety),
        "10": ("Отчётность (work/time/volume/log) и согласования", cmd_reports_and_approvals),
        "11": ("Сводка по всем доменам", cmd_summary),
    }

    while True:
        print("\n=== LAB2 MULTI-DOMAIN CLI ===")
        for k, (title, _) in menu.items():
            print(f"  {k:>2}. {title}")
        print("   0. Выход")

        choice = input("> ").strip()
        if choice == "0":
            break
        entry = menu.get(choice)
        if not entry:
            print("  ! Неверный пункт меню.")
            continue
        try:
            entry[1](st)
        except DOMAIN_EXCEPTIONS as exc:
            print(f"  [DOMAIN ERROR] {type(exc).__name__}: {exc}")
        except Exception as exc:
            print(f"  [ERROR] {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()