from typing import Any

from sdd_governance_engine.models.finding import Severity
from sdd_governance_engine.models.report import Confidence, GateDecision


def evaluate_gate(
    findings: list,
    quality_score: int,
    confidence: Confidence,
    policy: dict[str, Any],
) -> GateDecision:
    blocking_codes = set(policy.get("blocking_rules", []))
    has_blocking_finding = any(finding.blocking or finding.code in blocking_codes for finding in findings)
    has_critical = any(finding.severity == Severity.CRITICAL for finding in findings)

    thresholds = policy.get("thresholds", {})
    quality_threshold = int(thresholds.get("quality_score", 75))
    confidence_threshold = int(thresholds.get("confidence_score", 75))
    min_confidence = min(confidence.to_dict().values())

    if has_blocking_finding or has_critical:
        return GateDecision.BLOCKED
    if quality_score < quality_threshold or min_confidence < confidence_threshold:
        return GateDecision.BLOCKED
    if findings:
        return GateDecision.APPROVED_WITH_WARNINGS
    return GateDecision.APPROVED

