from sdd_governance_engine.models.finding import Impact, Severity
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.scoring.codegen_readiness import calculate_codegen_readiness


def test_clean_spec_is_fully_ready() -> None:
    score = calculate_codegen_readiness([])

    assert score.codegen_readiness_score == 100
    assert score.label == "READY"
    assert score.penalties == []


def test_placeholder_applies_penalty() -> None:
    finding = build_finding("placeholder_detected", message="Placeholder in spec.")

    score = calculate_codegen_readiness([finding])

    assert score.codegen_readiness_score < 100
    assert score.label != "READY"
    assert len(score.penalties) == 1
    assert score.penalties[0].code == "placeholder_detected"


def test_ambiguous_term_applies_medium_penalty() -> None:
    finding = build_finding(
        "ambiguous_term",
        message="Vague term.",
        severity=Severity.MEDIUM,
        impact=Impact.MEDIUM,
    )

    score = calculate_codegen_readiness([finding])

    # ambiguous_term is HIGH code, medium severity → 5 pts penalty (no blocking)
    assert score.codegen_readiness_score == 95
    assert score.penalties[0].severity_points == -5
    assert score.penalties[0].blocking_points == 0


def test_governance_only_finding_does_not_affect_codegen() -> None:
    finding = build_finding("missing_traceability", message="No traceability mapping.")

    score = calculate_codegen_readiness([finding])

    assert score.codegen_readiness_score == 100
    assert score.penalties == []


def test_multiple_findings_accumulate_penalties() -> None:
    findings = [
        build_finding("placeholder_detected", message="Placeholder."),
        build_finding("ambiguous_error_handling", message="Ambiguous errors."),
        build_finding("missing_required_field", message="Missing id field.", path="id"),
    ]

    score = calculate_codegen_readiness(findings)

    assert score.codegen_readiness_score < 70
    assert score.label in ("INCOMPLETE", "BLOCKED")
    assert len(score.penalties) == 3


def test_label_boundaries() -> None:
    def _make_score(n: int):
        findings = [
            build_finding("ambiguous_term", message="x", severity=Severity.LOW)
            for _ in range(n)
        ]
        return calculate_codegen_readiness(findings)

    assert _make_score(0).label == "READY"
    # Each LOW ambiguous_term finding costs 2 pts
    # 6 findings → 12 pts penalty → score 88 → PARTIAL
    assert _make_score(6).label == "PARTIAL"


def test_to_dict_shape() -> None:
    score = calculate_codegen_readiness([])

    d = score.to_dict()
    assert d["codegen_readiness_score"] == 100
    assert d["label"] == "READY"
    assert d["penalties"] == []
