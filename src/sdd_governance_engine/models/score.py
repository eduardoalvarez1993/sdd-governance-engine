from dataclasses import dataclass


@dataclass(frozen=True)
class CodegenReadinessScore:
    codegen_readiness_score: int
    label: str  # READY | PARTIAL | INCOMPLETE | BLOCKED
    penalties: list["ScorePenalty"]

    def to_dict(self) -> dict:
        return {
            "codegen_readiness_score": self.codegen_readiness_score,
            "label": self.label,
            "penalties": [p.to_dict() for p in self.penalties],
        }


@dataclass(frozen=True)
class ScorePenalty:
    code: str
    points: int
    reason: str
    area: str = "consistency"
    severity_points: int = 0
    impact_points: int = 0
    blocking_points: int = 0

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "points": self.points,
            "area": self.area,
            "severity_points": self.severity_points,
            "impact_points": self.impact_points,
            "blocking_points": self.blocking_points,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class QualityScore:
    quality_score: int
    breakdown: dict[str, int]
    penalties: list[ScorePenalty]

    def to_dict(self) -> dict:
        return {
            "quality_score": self.quality_score,
            "breakdown": self.breakdown,
            "penalties": [penalty.to_dict() for penalty in self.penalties],
        }
