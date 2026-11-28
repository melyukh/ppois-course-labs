from datetime import date

class InsurancePolicy:
    def __init__(self, policy_number: str, insurer_name: str, valid_until: date, coverage_limit: float = 100000.0):
        self.policy_number = policy_number
        self.insurer_name = insurer_name
        self.valid_until = valid_until
        self.coverage_limit = coverage_limit

    def is_valid(self, on_date: date | None = None) -> bool:
        check_date = on_date or date.today()
        return self.valid_until >= check_date
