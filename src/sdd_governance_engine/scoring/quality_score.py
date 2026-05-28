from sdd_governance_engine.models.finding import Impact, Severity
from sdd_governance_engine.models.report import Confidence
from sdd_governance_engine.models.score import QualityScore, ScorePenalty
from sdd_governance_engine.rules import get_score_area


BASE_BREAKDOWN = {
    "structure": 30,
    "determinism": 25,
    "consistency": 25,
    "governance": 20,
}

SEVERITY_PENALTY = {
    Severity.LOW: 1,
    Severity.MEDIUM: 3,
    Severity.HIGH: 5,
    Severity.CRITICAL: 10,
}

IMPACT_PENALTY = {
    Impact.LOW: 0,
    Impact.MEDIUM: 1,
    Impact.HIGH: 2,
    Impact.CRITICAL: 5,
}

BLOCKING_PENALTY = 2


def calculate_quality_score(findings: list) -> QualityScore:
    breakdown = dict(BASE_BREAKDOWN)
    penalties: list[ScorePenalty] = []

    for finding in findings:
        area = get_score_area(finding.code)
        severity_points = SEVERITY_PENALTY[finding.severity]
        impact_points = IMPACT_PENALTY[finding.impact]
        blocking_points = BLOCKING_PENALTY if finding.blocking else 0
        points = severity_points + impact_points + blocking_points
        breakdown[area] = max(0, breakdown[area] - points)
        penalties.append(
            ScorePenalty(
                code=finding.code,
                points=-points,
                area=area,
                severity_points=-severity_points,
                impact_points=-impact_points,
                blocking_points=-blocking_points,
                reason=(
                    f"{finding.message} "
                    f"(severity {finding.severity.value}: -{severity_points}, "
                    f"impact {finding.impact.value}: -{impact_points}, "
                    f"blocking: -{blocking_points})"
                ),
            )
        )

    return QualityScore(
        quality_score=sum(breakdown.values()),
        breakdown=breakdown,
        penalties=penalties,
    )


def calculate_confidence(findings: list) -> Confidence:
    deterministic = 100
    semantic = 100
    implementation = 100
    automation = 100

    for finding in findings:
        base = SEVERITY_PENALTY[finding.severity]
        impact = IMPACT_PENALTY[finding.impact]
        blocking = BLOCKING_PENALTY if finding.blocking else 0
        area = get_score_area(finding.code)

        if area == "determinism":
            deterministic -= base + impact + blocking
            implementation -= base
            automation -= base + blocking
        elif area == "structure":
            implementation -= base + impact + blocking
            automation -= base + blocking
        elif area == "governance":
            semantic -= base
            automation -= base + impact + blocking
        else:
            semantic -= base + impact + blocking
            automation -= base

    return Confidence(
        deterministic_confidence=max(0, deterministic),
        semantic_confidence=max(0, semantic),
        implementation_confidence=max(0, implementation),
        automation_confidence=max(0, automation),
    )



