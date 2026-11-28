from datetime import date

class Allergy:
    def __init__(self, allergen: str, severity: str, reaction: str = ""):
        self.allergen = allergen
        self.severity = severity
        self.reaction = reaction

    def __repr__(self) -> str:
        return f"<Allergy {self.allergen} ({self.severity})>"
