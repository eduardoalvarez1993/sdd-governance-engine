from sdd_governance_engine.core.policies import get_policy
from sdd_governance_engine.governance.gate_policy import evaluate_gate
from sdd_governance_engine.models.finding import Finding, Impact, Severity
from sdd_governance_engine.models.report import Confidence, GateDecision
from sdd_governance_engine.rules import build_finding


def test_gate_blocks_blocking_finding() -> None:
    findings = [
        Finding(
            code="placeholder_detected",
            severity=Severity.HIGH,
            impact=Impact.HIGH,
            blocking=True,
            message="Placeholder detected.",
        )
    ]

    gate = evaluate_gate(
        findings=findings,
        quality_score=90,
        confidence=Confidence(90, 90, 90, 90),
        policy=get_policy("standard"),
    )

    assert gate == GateDecision.BLOCKED


def test_gate_approves_with_warnings_for_non_blocking_finding() -> None:
    findings = [
        build_finding(
            "ambiguous_term",
            message="Ambiguous term.",
            severity=Severity.MEDIUM,
            impact=Impact.MEDIUM,
        )
    ]

    gate = evaluate_gate(
        findings=findings,
        quality_score=96,
        confidence=Confidence(96, 100, 97, 97),
        policy=get_policy("standard"),
    )

    assert gate == GateDecision.APPROVED_WITH_WARNINGS


def test_gate_blocks_critical_structural_finding() -> None:
    findings = [
        build_finding(
            "invalid_spec_type",
            message="Invalid spec type.",
        )
    ]

    gate = evaluate_gate(
        findings=findings,
        quality_score=83,
        confidence=Confidence(100, 100, 83, 88),
        policy=get_policy("standard"),
    )

    assert gate == GateDecision.BLOCKED


def test_gate_blocks_when_score_or_confidence_is_below_threshold() -> None:
    gate = evaluate_gate(
        findings=[],
        quality_score=74,
        confidence=Confidence(100, 100, 100, 100),
        policy=get_policy("standard"),
    )

    assert gate == GateDecision.BLOCKED
