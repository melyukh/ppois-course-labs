# Документация проекта управления строительством

## Классы проекта

Формат строки: `Класс | число полей | число методов | связанные классы`.

| Класс | Поля | Методы | Ассоциации (связанные классы) |
|---|---:|---:|---|
| Accountant | 1 | 2 | — |
| ApprovalFlow | 6 | 9 | CertificateKind, Employee, None |
| Blueprint | 9 | 21 | ConstructionSite, Employee |
| Budget | 8 | 25 | ConstructionSite |
| Certificate | 8 | 15 | CertificateKind |
| CertificateBook | 2 | 7 | — |
| ConstructionSite | 16 | 36 | — |
| Contract | 17 | 32 | ConstructionSite, Customer, Estimate |
| Crew | 4 | 8 | Foreman |
| Customer | 6 | 7 | — |
| Employee | 10 | 29 | EmployeeRole |
| Engineer | 1 | 3 | — |
| Equipment | 9 | 19 | — |
| Estimate | 6 | 23 | ConstructionSite |
| EstimateItem | 6 | 9 | ExpenseCategory, None, WorkUnit |
| Expense | 9 | 16 | ExpenseCategory, None, Payment |
| Foreman | 1 | 5 | — |
| Incident | 9 | 11 | ConstructionSite, Employee, IncidentSeverity, None |
| Incident | 9 | 11 | ConstructionSite, Employee, IncidentSeverity, None |
| IncidentSeverity | 0 | 0 | — |
| IncidentSeverity | 0 | 0 | — |
| InspectionJournal | 5 | 11 | — |
| InspectionReport | 6 | 15 | None, SafetyInspector, Violation |
| Invoice | 9 | 16 | Contract, None |
| Material | 6 | 7 | MaterialCategory, None, WorkUnit |
| Milestone | 6 | 10 | None, Task |
| Payment | 7 | 11 | IPayable, None |
| PaymentLedger | 3 | 6 | IPayable |
| Payroll | 5 | 13 | None, ShiftType, WorkLog |
| Penalty | 8 | 15 | Contract, None |
| Project | 8 | 13 | ConstructionSite |
| PurchaseOrder | 9 | 18 | None, Supplier |
| PurchaseOrderItem | 0 | 1 | — |
| SafetyInspector | 2 | 11 | — |
| SafetyTraining | 9 | 11 | CertificateKind, Employee, None |
| Shift | 8 | 19 | ConstructionSite, ShiftType |
| SiteManager | 0 | 3 | — |
| StockEntry | 5 | 8 | Material, None, Warehouse |
| Subcontractor | 7 | 16 | — |
| Supplier | 5 | 9 | — |
| Task | 8 | 12 | None |
| TaskStatus | 0 | 0 | — |
| TimeReport | 1 | 3 | Employee, None, Shift |
| Violation | 7 | 14 | None, ViolationSeverity |
| VolumeReport | 3 | 4 | Employee, None, Shift, WorkUnit |
| Warehouse | 4 | 9 | — |
| WorkLog | 2 | 9 | — |
| WorkReport | 4 | 8 | Employee, None, Shift |

## Исключения (13)

- InvalidShiftStateError
- InvalidShiftTimeError
- InvalidAmountError
- PaymentAlreadyRefundedError
- CertificateRevokedError
- InvalidCertificatePeriodError
- ShiftConflictError
- ShiftNotFoundError
- NotAuthorizedError
- SiteWorkNotAllowedError
- ViolationAlreadyResolvedError
- InvalidApprovalStateError
- InvalidContractStateError

## Итоговая статистика примера

| Показатель | Значение |
|---|---:|
| Классы | 48 |
| Поля | 274 |
| Методы | 560 |
| Ассоциации | 69 |
| Исключения | 13 |
| Тестовые файлы | 25 |

## Структура проекта

- `source/interfaces` — интерфейсы поведения объектов.
- `source/enums` — перечисления статусов, ролей и категорий.
- `source/models/people` — сотрудники, заказчики и поставщики.
- `source/models/construction` — строительные площадки и смены.
- `source/models/planning` — проекты, задачи, бригады, этапы и чертежи.
- `source/models/resources` — материалы, оборудование, склады и закупки.
- `source/models/finance` — бюджет, расходы, платежи и зарплата.
- `source/models/contracts` — договоры, сметы, счета и штрафы.
- `source/models/safety` — сертификаты, нарушения, проверки и инциденты.
- `source/models/reports` — рабочие журналы и отчёты.
- `source/models/common` — общие механизмы согласования и учёта.
- `source/exceptions` — исключения предметной области.
- `tests` — модульные и сценарные тесты.

## Описание проекта

Проект предназначен для моделирования процессов строительной организации: управления персоналом и сменами, планирования проектов, учёта материалов и оборудования, финансовых операций, договоров, охраны труда и отчётности.

## Примечание к подсчётам

Количество полей определено по присваиваниям атрибутов `self` в конструкторах классов. Количество методов включает публичные методы, объявленные непосредственно в классе, без конструктора и служебных методов с подчёркиванием. Ассоциации указаны по типам, присутствующим в аннотациях параметров конструктора. Поэтому подсчёт отражает структуру исходного кода и может не включать неявные связи, создаваемые внутри методов.
