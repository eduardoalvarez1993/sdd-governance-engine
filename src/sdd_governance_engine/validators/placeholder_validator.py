from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.validators.base import Validator


class PlaceholderValidator(Validator):
    placeholders = (
        "TODO",
        "TBD",
        "lorem ipsum",
        "preencher depois",
        "exemplo generico",
        "definir depois",
    )

    def validate(self, context: ValidationContext) -> list[Finding]:
        text = str(context.data).lower()
        findings: list[Finding] = []

        for placeholder in self.placeholders:
            if placeholder.lower() in text:
                findings.append(
                    build_finding(
                        code="placeholder_detected",
                        message=f"Placeholder detected: {placeholder}",
                        evidence=placeholder,
                        suggestion="Replace placeholder content with a concrete, testable definition.",
                    )
                )

        return findings
