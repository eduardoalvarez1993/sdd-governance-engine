from sdd_governance_engine.models.finding import Impact, Severity
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.scoring.quality_score import calculate_confidence, calculate_quality_score


def test_score_penalty_explains_area_and_components() -> None:
    finding = build_finding("missing_api_endpoint_method", message="Missing method.")

    quality = calculate_quality_score([finding])
    penalty = quality.penalties[0]

    assert quality.breakdown["structure"] == 21
    assert penalty.area == "structure"
    assert penalty.points == -9
    assert penalty.severity_points == -5
    assert penalty.impact_points == -2
    assert penalty.blocking_points == -2
    assert "severity HIGH: -5" in penalty.reason


def test_warning_penalty_does_not_apply_blocking_points() -> None:
    finding = build_finding(
        "ambiguous_term",
        message="Ambiguous term.",
        severity=Severity.MEDIUM,
        impact=Impact.MEDIUM,
    )

    penalty = calculate_quality_score([finding]).penalties[0]

    assert penalty.area == "determinism"
    assert penalty.points == -4
    assert penalty.blocking_points == 0


def test_confidence_uses_rule_score_area() -> None:
    structure_finding = build_finding("missing_required_field", message="Missing field.")
    governance_finding = build_finding("traceability_unknown_requirement", message="Unknown req.")

    structure_confidence = calculate_confidence([structure_finding])
    governance_confidence = calculate_confidence([governance_finding])

    assert structure_confidence.implementation_confidence < 100
    assert structure_confidence.semantic_confidence == 100
    assert governance_confidence.automation_confidence < 100
    assert governance_confidence.implementation_confidence == 100
