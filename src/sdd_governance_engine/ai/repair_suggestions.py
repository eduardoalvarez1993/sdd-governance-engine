"""Build structured repair suggestions from a list of findings."""
from dataclasses import dataclass

from sdd_governance_engine.models.finding import Finding, Severity
from sdd_governance_engine.rules import RULE_CATALOG


# (blocking, severity) → priority 1 (highest) to 4 (lowest)
_PRIORITY: dict[tuple[bool, str], int] = {
    (True, Severity.CRITICAL): 1,
    (True, Severity.HIGH): 1,
    (False, Severity.CRITICAL): 2,
    (True, Severity.MEDIUM): 2,
    (False, Severity.HIGH): 2,
    (True, Severity.LOW): 3,
    (False, Severity.MEDIUM): 3,
    (False, Severity.LOW): 4,
}


@dataclass(frozen=True)
class RepairSuggestion:
    finding_code: str
    path: str
    message: str
    priority: int  # 1 = critical/blocking → 4 = low
    steps: tuple[str, ...]
    rationale: str

    def to_dict(self) -> dict:
        return {
            "finding_code": self.finding_code,
            "path": self.path,
            "message": self.message,
            "priority": self.priority,
            "steps": list(self.steps),
            "rationale": self.rationale,
        }


def build_repair_suggestions(findings: list[Finding]) -> list[RepairSuggestion]:
    """Return repair suggestions sorted by priority (1 = highest)."""
    suggestions: list[RepairSuggestion] = []
    seen: set[tuple[str, str]] = set()

    for finding in findings:
        key = (finding.code, finding.path)
        if key in seen:
            continue
        seen.add(key)

        metadata = RULE_CATALOG.get(finding.code)
        priority = _PRIORITY.get((finding.blocking, finding.severity), 3)

        steps: list[str] = []
        if finding.suggestion:
            steps.append(finding.suggestion)
        if metadata:
            for example in metadata.repair_examples:
                if example not in steps:
                    steps.append(example)
        if not steps:
            location = finding.path or "spec root"
            steps = [f"Review and fix '{finding.code}' at '{location}'."]

        rationale = metadata.rationale if metadata else finding.message

        suggestions.append(
            RepairSuggestion(
                finding_code=finding.code,
                path=finding.path or "",
                message=finding.message,
                priority=priority,
                steps=tuple(steps),
                rationale=rationale,
            )
        )

    return sorted(suggestions, key=lambda s: s.priority)
