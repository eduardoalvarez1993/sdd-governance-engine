from dataclasses import dataclass
from enum import StrEnum

from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.score import CodegenReadinessScore, QualityScore


class GateDecision(StrEnum):
    APPROVED = "APPROVED"
    APPROVED_WITH_WARNINGS = "APPROVED_WITH_WARNINGS"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True)
class Confidence:
    deterministic_confidence: int
    semantic_confidence: int
    implementation_confidence: int
    automation_confidence: int

    def to_dict(self) -> dict:
        return {
            "deterministic_confidence": self.deterministic_confidence,
            "semantic_confidence": self.semantic_confidence,
            "implementation_confidence": self.implementation_confidence,
            "automation_confidence": self.automation_confidence,
        }


@dataclass(frozen=True)
class ValidationReport:
    spec_id: str
    spec_title: str
    profile: str
    gate: GateDecision
    quality: QualityScore
    confidence: Confidence
    findings: list[Finding]
    codegen_readiness: CodegenReadinessScore
    source_path: str = ""

    @property
    def quality_score(self) -> int:
        return self.quality.quality_score

    def to_dict(self) -> dict:
        return {
            "spec_id": self.spec_id,
            "spec_title": self.spec_title,
            "source_path": self.source_path,
            "profile": self.profile,
            "gate": self.gate.value,
            "quality_score": self.quality.quality_score,
            "breakdown": self.quality.breakdown,
            "penalties": [penalty.to_dict() for penalty in self.quality.penalties],
            "confidence": self.confidence.to_dict(),
            "codegen_readiness": self.codegen_readiness.to_dict(),
            "findings": [finding.to_dict() for finding in self.findings],
        }
