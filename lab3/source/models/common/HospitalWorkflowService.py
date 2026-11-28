from datetime import date, datetime
from decimal import Decimal
from source.models.people.Doctor import Doctor
from source.models.people.Nurse import Nurse
from source.models.people.Accountant import Accountant
from source.models.people.DepartmentHead import DepartmentHead
from source.models.patients.Patient import Patient
from source.models.patients.Diagnosis import Diagnosis
from source.models.patients.Prescription import Prescription
from source.models.medical_records.MedicalRecord import MedicalRecord
from source.models.appointments.Appointment import Appointment
from source.models.appointments.Schedule import Schedule
from source.models.departments.Ward import Ward
from source.models.hospitalization.Hospitalization import Hospitalization
from source.models.hospitalization.Bed import Bed
from source.models.hospitalization.DischargeRecord import DischargeRecord
from source.models.finance.MedicalBill import MedicalBill
from source.models.finance.PatientInvoice import PatientInvoice
from source.models.finance.Payroll import Payroll
from source.models.services.MedicalService import MedicalService
from source.models.documents.MedicalCertificate import MedicalCertificate
from source.models.common.PaymentLedger import PaymentLedger
from source.enums.PatientStatus import PatientStatus
from source.enums.AppointmentStatus import AppointmentStatus
from source.enums.DiagnosisSeverity import DiagnosisSeverity
from source.exceptions.InvalidAppointmentError import InvalidAppointmentError
from source.exceptions.InvalidTreatmentError import InvalidTreatmentError
from source.exceptions.InvalidPaymentError import InvalidPaymentError


class HospitalWorkflowService:
    """Интеграционный сервис связных бизнес-процессов клиники."""

    def __init__(self, payment_ledger: PaymentLedger | None = None):
        self.payment_ledger = payment_ledger or PaymentLedger()
        self.medical_records: dict[str, MedicalRecord] = {}
        self.appointments: list[Appointment] = []
        self.hospitalizations: list[Hospitalization] = []
        self.payrolls: list[Payroll] = []
        self.certificates: list[MedicalCertificate] = []

    def get_or_create_record(self, patient: Patient) -> MedicalRecord:
        record = self.medical_records.get(patient.patient_id)
        if record is None:
            record = MedicalRecord(record_id=f"REC-{patient.patient_id}", patient_id=patient.patient_id)
            self.medical_records[patient.patient_id] = record
            patient.medical_history_id = record.record_id
        return record

    # 1. Запись пациента к врачу
    def book_appointment(
        self,
        appointment_id: str,
        patient: Patient,
        doctor: Doctor,
        schedule: Schedule,
        start_time: datetime,
        end_time: datetime,
        notes: str = "",
    ) -> Appointment:
        if not doctor.has_valid_certificate(start_time.date()):
            raise InvalidAppointmentError("У врача отсутствует действующая лицензия на дату приёма")
        if not schedule.is_available(start_time, end_time) or not doctor.is_available(start_time, end_time):
            raise InvalidAppointmentError("Выбранное время недоступно в расписании врача")

        schedule.reserve_slot(start_time, end_time)
        doctor.reserve_slot(start_time, end_time)
        appointment = Appointment(
            appointment_id=appointment_id,
            patient_id=patient.patient_id,
            doctor_id=doctor.employee_id,
            date_time=start_time,
        )
        appointment.notes = notes
        self.appointments.append(appointment)
        return appointment

    def conduct_appointment(self, appointment: Appointment, doctor: Doctor, consultation_notes: str = "") -> dict:
        appointment.start_appointment()
        result = doctor.conduct_consultation(appointment.patient_id, notes=consultation_notes)
        appointment.complete_appointment(notes=consultation_notes)
        return result

    # 2. Диагностика и лечение
    def diagnose_and_prescribe(
        self,
        patient: Patient,
        doctor: Doctor,
        diagnosis_id: str,
        icd_code: str,
        diagnosis_title: str,
        prescription_id: str,
        item_name: str,
        dosage: str,
        severity: DiagnosisSeverity = DiagnosisSeverity.MODERATE,
        is_procedure: bool = False,
    ) -> tuple[Diagnosis, Prescription]:
        record = self.get_or_create_record(patient)
        diagnosis = Diagnosis(
            diagnosis_id=diagnosis_id,
            icd_code=icd_code,
            title=diagnosis_title,
            doctor_id=doctor.employee_id,
            severity=severity,
        )
        prescription = Prescription(
            prescription_id=prescription_id,
            doctor_id=doctor.employee_id,
            item_name=item_name,
            dosage=dosage,
            is_procedure=is_procedure,
        )
        record.add_diagnosis(diagnosis)
        record.add_prescription(prescription)
        return diagnosis, prescription

    def execute_prescription_by_nurse(
        self,
        patient: Patient,
        prescription: Prescription,
        nurse: Nurse,
        result_summary: str,
    ) -> dict:
        record = self.get_or_create_record(patient)
        execution_info = nurse.execute_prescription(
            patient_id=patient.patient_id,
            prescription_id=prescription.prescription_id,
            procedure_name=prescription.item_name,
        )
        prescription.mark_executed(nurse.employee_id)
        record.entry_logs.append(f"Выполнено назначение '{prescription.item_name}': {result_summary}")
        return execution_info

    # 3. Госпитализация
    def admit_patient(
        self,
        hospitalization_id: str,
        patient: Patient,
        ward: Ward,
        bed: Bed,
        attending_doctor: Doctor,
    ) -> Hospitalization:
        if not ward.has_available_bed() or not bed.assign_patient(patient.patient_id):
            raise InvalidTreatmentError("В палате нет свободных коек или выбранная койка занята")
        ward.occupy_bed()
        patient.status = PatientStatus.HOSPITALIZED
        hosp = Hospitalization(
            hospitalization_id=hospitalization_id,
            patient_id=patient.patient_id,
            ward_id=ward.ward_id,
            attending_doctor_id=attending_doctor.employee_id,
        )
        hosp.activate()
        self.hospitalizations.append(hosp)
        record = self.get_or_create_record(patient)
        record.entry_logs.append(f"Госпитализация {hosp.hospitalization_id} в палату {ward.ward_number}, койка {bed.bed_number}")
        return hosp

    def discharge_patient(
        self,
        hospitalization: Hospitalization,
        patient: Patient,
        ward: Ward,
        bed: Bed,
        doctor: Doctor,
        summary: str,
    ) -> DischargeRecord:
        hospitalization.discharge()
        bed.release_patient()
        ward.free_bed()
        patient.status = PatientStatus.DISCHARGED
        discharge_rec = DischargeRecord(
            record_id=f"DSC-{hospitalization.hospitalization_id}",
            hospitalization_id=hospitalization.hospitalization_id,
            doctor_id=doctor.employee_id,
            summary=summary,
        )
        record = self.get_or_create_record(patient)
        record.entry_logs.append(f"Выписка из стационара: {summary}")
        return discharge_rec

    # 4. Выставление счёта за лечение и оплата
    def issue_invoice_from_services(
        self,
        bill_id: str,
        invoice_id: str,
        patient: Patient,
        services: list[MedicalService],
        accountant: Accountant,
    ) -> PatientInvoice:
        if not services:
            raise InvalidPaymentError("Нельзя сформировать счёт без оказанных услуг")
        bill = MedicalBill(bill_id=bill_id, patient_id=patient.patient_id)
        for srv in services:
            bill.add_service(srv.service_id, srv.name, srv.cost)
        invoice = PatientInvoice(
            invoice_id=invoice_id,
            patient_id=patient.patient_id,
            bill_id=bill.bill_id,
            total_amount=bill.calculate_total(),
        )
        self.payment_ledger.register_invoice(invoice)
        accountant.process_invoice(invoice.invoice_id)
        return invoice

    def pay_invoice(
        self,
        invoice_id: str,
        payment_id: str,
        amount: Decimal,
        payer_name: str,
        accountant: Accountant,
    ):
        payment = self.payment_ledger.record_payment(
            invoice_id=invoice_id,
            payment_id=payment_id,
            amount=amount,
            payer_name=payer_name,
        )
        accountant.process_invoice(invoice_id)
        return payment

    # 5. Начисление зарплаты
    def create_and_pay_payroll(
        self,
        payroll_id: str,
        employee,
        period: str,
        department_head: DepartmentHead,
        accountant: Accountant,
        payout_amount: Decimal | None = None,
    ) -> Payroll:
        calculated = employee.calculate_amount()
        payroll = Payroll(
            payroll_id=payroll_id,
            employee_id=employee.employee_id,
            period=period,
            calculated_salary=calculated,
        )
        payroll.approve(department_head.employee_id)
        amount_to_pay = Decimal(str(payout_amount)) if payout_amount is not None else calculated
        employee.pay(amount_to_pay)
        payroll.mark_paid()
        accountant.process_payroll(payroll.payroll_id)
        self.payrolls.append(payroll)
        return payroll

    # 7. Выдача медицинской справки
    def issue_medical_certificate(
        self,
        certificate_id: str,
        patient: Patient,
        doctor: Doctor,
        cert_type: str,
        valid_until: date,
    ) -> MedicalCertificate:
        record = self.medical_records.get(patient.patient_id)
        if record is None or not record.diagnoses:
            raise InvalidTreatmentError("Невозможно выдать справку без проведённого обследования и записей в истории")
        cert = MedicalCertificate(
            certificate_id=certificate_id,
            patient_id=patient.patient_id,
            doctor_id=doctor.employee_id,
            cert_type=cert_type,
            valid_until=valid_until,
        )
        self.certificates.append(cert)
        record.entry_logs.append(f"Выдана медицинская справка {cert.certificate_id} ({cert.cert_type})")
        return cert
