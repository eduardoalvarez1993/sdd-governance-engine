from abc import ABC, abstractmethod

from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.spec import ValidationContext


class Validator(ABC):
    @abstractmethod
    def validate(self, context: ValidationContext) -> list[Finding]:
        """Return findings without deciding the final gate."""
