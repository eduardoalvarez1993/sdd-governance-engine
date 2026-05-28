from collections.abc import Iterator

from sdd_governance_engine.models.finding import Finding, Severity
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.validators.base import Validator


AMBIGUOUS_TERMS = {
    "etc": "Replace open-ended lists with explicit items.",
    "e assim por diante": "Replace open-ended continuation with explicit cases.",
    "talvez": "Replace uncertain language with a deterministic rule.",
    "geralmente": "Define the exact condition.",
    "apropriado": "Define measurable acceptance criteria.",
    "conforme necessario": "Define when the behavior is required.",
    "quando possivel": "Define fallback behavior when it is not possible.",
    "deve tentar": "Define retry count, timeout and failure behavior.",
    "preferencialmente": "Define whether the behavior is required or optional.",
    "idealmente": "Define the required behavior.",
    "rapidamente": "Define latency or timeout numbers.",
    "otimizado": "Define measurable performance criteria.",
}


class AmbiguityValidator(Validator):
    def validate(self, context: ValidationContext) -> list[Finding]:
        findings: list[Finding] = []

        for path, text in _walk_strings(context.data):
            normalized = _normalize(text)
            for term, suggestion in AMBIGUOUS_TERMS.items():
                if term in normalized:
                    severity = Severity.HIGH if context.profile in {"strict", "enterprise"} else Severity.MEDIUM
                    findings.append(
                        build_finding(
                            code="ambiguous_term",
                            severity=severity,
                            path=path,
                            message=f"Ambiguous term detected: {term}",
                            evidence=text,
                            suggestion=suggestion,
                        )
                    )

        return findings


def _walk_strings(value: object, path: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            yield from _walk_strings(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_strings(child, f"{path}[{index}]")


def _normalize(value: str) -> str:
    replacements = {"á": "a", "à": "a", "ã": "a", "â": "a", "é": "e", "ê": "e", "í": "i", "ó": "o", "ô": "o", "õ": "o", "ú": "u", "ç": "c"}
    normalized = value.lower()
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)
    return normalized
