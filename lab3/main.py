from datetime import date, datetime, timedelta
from decimal import Decimal

from source.enums.DepartmentType import DepartmentType
from source.enums.DoctorSpecialization import DoctorSpecialization
from source.models.people.Doctor import Doctor
from source.models.patients.Patient import Patient
from source.models.patients.Allergy import Allergy
from source.models.departments.Department import Department
from source.models.appointments.Schedule import Schedule
from source.models.common.HospitalWorkflowService import HospitalWorkflowService


class HospitalCLI:
    """Простая консольная оболочка над классами проекта."""

    def __init__(self):
        self.patients: dict[str, Patient] = {}
        self.doctors: dict[str, Doctor] = {}
        self.departments: dict[str, Department] = {}
        self.schedules: dict[str, Schedule] = {}
        self.workflow = HospitalWorkflowService()

    @staticmethod
    def ask_date(prompt: str) -> date:
        while True:
            try:
                return date.fromisoformat(input(prompt).strip())
            except ValueError:
                print("Введите дату в формате ГГГГ-ММ-ДД.")

    @staticmethod
    def pause():
        input("\nНажмите Enter, чтобы продолжить...")

    def add_patient(self):
        print("\n--- Регистрация пациента ---")
        patient_id = input("ID пациента: ").strip()
        if not patient_id or patient_id in self.patients:
            print("ID пустой или уже используется.")
            return
        name = input("ФИО: ").strip()
        passport = input("Номер паспорта: ").strip()
        birth_date = self.ask_date("Дата рождения (ГГГГ-ММ-ДД): ")
        if not name or not passport:
            print("ФИО и паспорт обязательны.")
            return
        self.patients[patient_id] = Patient(patient_id, name, birth_date, passport)
        print("Пациент успешно добавлен.")

    def list_patients(self):
        print("\n--- Пациенты ---")
        if not self.patients:
            print("Список пуст.")
            return
        for p in self.patients.values():
            print(f"{p.patient_id} | {p.full_name} | {p.birth_date} | {p.status}")

    def add_allergy(self):
        print("\n--- Добавление аллергии ---")
        patient = self.patients.get(input("ID пациента: ").strip())
        if patient is None:
            print("Пациент не найден.")
            return
        allergen = input("Аллерген: ").strip()
        severity = input("Степень тяжести: ").strip()
        reaction = input("Реакция: ").strip()
        if not allergen or not severity:
            print("Аллерген и степень тяжести обязательны.")
            return
        patient.add_allergy(Allergy(allergen, severity, reaction))
        print("Аллергия добавлена.")

    def show_patient(self):
        patient = self.patients.get(input("\nID пациента: ").strip())
        if patient is None:
            print("Пациент не найден.")
            return
        print(f"\n{patient.patient_id} — {patient.full_name}")
        print(f"Дата рождения: {patient.birth_date}")
        print(f"Паспорт: {patient.passport_num}")
        print(f"Статус: {patient.status}")
        print("Аллергии:")
        if patient.allergies:
            for allergy in patient.allergies:
                print(f"- {allergy.allergen}: {allergy.severity}; {allergy.reaction}")
        else:
            print("- нет")
        record = self.workflow.get_or_create_record(patient)
        print(f"Медицинская карта: {record.record_id}")

    def add_doctor(self):
        print("\n--- Добавление врача ---")
        employee_id = input("ID врача: ").strip()
        if not employee_id or employee_id in self.doctors:
            print("ID пустой или уже используется.")
            return
        name = input("ФИО: ").strip()
        print("Специализации:", ", ".join(x.value for x in DoctorSpecialization))
        specialization_value = input("Специализация: ").strip().lower()
        try:
            specialization = DoctorSpecialization(specialization_value)
        except ValueError:
            print("Неизвестная специализация.")
            return
        try:
            salary = Decimal(input("Оклад: ").strip())
        except Exception:
            print("Некорректный оклад.")
            return
        hire_date = self.ask_date("Дата приёма на работу (ГГГГ-ММ-ДД): ")
        license_number = input("Номер лицензии: ").strip()
        license_date = self.ask_date("Лицензия действительна до (ГГГГ-ММ-ДД): ")
        department_id = input("ID отделения (можно пусто): ").strip() or None
        if not name or not license_number or salary < 0:
            print("Проверьте ФИО, лицензию и оклад.")
            return
        doctor = Doctor(
            employee_id=employee_id,
            full_name=name,
            specialization=specialization,
            base_salary=salary,
            hire_date=hire_date,
            license_number=license_number,
            license_valid_until=license_date,
            department_id=department_id,
        )
        self.doctors[employee_id] = doctor
        self.schedules[employee_id] = Schedule(f"SCH-{employee_id}", employee_id)
        if department_id in self.departments:
            self.departments[department_id].add_employee(employee_id)
        print("Врач добавлен.")

    def list_doctors(self):
        print("\n--- Врачи ---")
        if not self.doctors:
            print("Список пуст.")
            return
        for d in self.doctors.values():
            print(
                f"{d.employee_id} | {d.full_name} | {d.specialization.value} | "
                f"лицензия до {d.license_valid_until} | отделение: {d.department_id or '—'}"
            )

    def add_department(self):
        print("\n--- Создание отделения ---")
        department_id = input("ID отделения: ").strip()
        if not department_id or department_id in self.departments:
            print("ID пустой или уже используется.")
            return
        name = input("Название: ").strip()
        print("Типы:", ", ".join(x.value for x in DepartmentType))
        try:
            dept_type = DepartmentType(input("Тип отделения: ").strip().lower())
        except ValueError:
            print("Неизвестный тип отделения.")
            return
        head_id = input("ID заведующего (можно пусто): ").strip() or None
        self.departments[department_id] = Department(department_id, name, dept_type, head_id)
        print("Отделение создано.")

    def list_departments(self):
        print("\n--- Отделения ---")
        if not self.departments:
            print("Список пуст.")
            return
        for d in self.departments.values():
            print(f"{d.department_id} | {d.name} | {d.dept_type.value} | заведующий: {d.head_id or '—'}")
            print("  Сотрудники:", ", ".join(d.employee_ids) or "—")

    def book_appointment(self):
        print("\n--- Запись пациента к врачу ---")
        patient_id = input("ID пациента: ").strip()
        doctor_id = input("ID врача: ").strip()
        patient = self.patients.get(patient_id)
        doctor = self.doctors.get(doctor_id)
        if patient is None or doctor is None:
            print("Пациент или врач не найдены.")
            return
        appointment_id = input("ID записи: ").strip()
        try:
            start = datetime.fromisoformat(input("Начало (ГГГГ-ММ-ДД ЧЧ:ММ): ").strip())
            duration = int(input("Длительность в минутах: ").strip())
            if duration <= 0:
                raise ValueError
        except ValueError:
            print("Некорректная дата или длительность.")
            return
        end = start + timedelta(minutes=duration)
        notes = input("Причина обращения: ").strip()
        appointment = self.workflow.book_appointment(
            appointment_id, patient, doctor, self.schedules[doctor_id], start, end, notes
        )
        print(f"Запись создана: {appointment.appointment_id} на {start}.")

    def list_appointments(self):
        print("\n--- Записи на приём ---")
        if not self.workflow.appointments:
            print("Записей пока нет.")
            return
        for a in self.workflow.appointments:
            print(
                f"{a.appointment_id} | пациент: {a.patient_id} | врач: {a.doctor_id} | "
                f"дата: {a.date_time} | статус: {a.status}"
            )

    def main_menu(self):
        actions = {
            "1": self.add_patient,
            "2": self.list_patients,
            "3": self.show_patient,
            "4": self.add_allergy,
            "5": self.add_doctor,
            "6": self.list_doctors,
            "7": self.add_department,
            "8": self.list_departments,
            "9": self.book_appointment,
            "10": self.list_appointments,
        }
        while True:
            print("\n" + "=" * 48)
            print("        МЕДИЦИНСКАЯ ИНФОРМАЦИОННАЯ СИСТЕМА")
            print("=" * 48)
            print("1. Зарегистрировать пациента")
            print("2. Показать всех пациентов")
            print("3. Карточка пациента")
            print("4. Добавить аллергию пациенту")
            print("5. Добавить врача")
            print("6. Показать всех врачей")
            print("7. Создать отделение")
            print("8. Показать отделения")
            print("9. Записать пациента к врачу")
            print("10. Показать записи на приём")
            print("0. Выход")
            choice = input("\nВыберите действие: ").strip()
            if choice == "0":
                print("Работа завершена.")
                break
            action = actions.get(choice)
            if action is None:
                print("Нет такого пункта меню.")
                self.pause()
                continue
            try:
                action()
            except Exception as exc:
                print(f"Операция не выполнена: {exc}")
            self.pause()


if __name__ == "__main__":
    HospitalCLI().main_menu()
