from dataclasses import dataclass
from enum import StrEnum


class Severity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Impact(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass(frozen=True)
class Finding:
    code: str
    severity: Severity
    impact: Impact
    message: str
    blocking: bool = False
    path: str = ""
    evidence: str | None = None
    suggestion: str | None = None

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "severity": self.severity.value,
            "impact": self.impact.value,
            "blocking": self.blocking,
            "path": self.path,
            "message": self.message,
            "evidence": self.evidence,
            "suggestion": self.suggestion,
        }

