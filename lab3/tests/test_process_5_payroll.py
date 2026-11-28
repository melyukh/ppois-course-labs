from decimal import Decimal


def test_employee_shifts_payroll_and_payout(workflow, cardiologist, head_doctor, accountant, today):
    cardiologist.add_shift(today, 8.0)
    cardiologist.add_shift(today, 8.0)
    cardiologist.add_bonus(Decimal("15000.00"))

    payroll = workflow.create_and_pay_payroll(
        payroll_id="PRL-1",
        employee=cardiologist,
        period="2026-11",
        department_head=head_doctor,
        accountant=accountant,
    )

    assert payroll.calculated_salary == Decimal("110000.00")
    assert payroll.is_approved() is True
    assert payroll.is_paid is True
    assert "PRL-1" in accountant.processed_payrolls
