from sdd_governance_engine.ai.repair_suggestions import RepairSuggestion, build_repair_suggestions
from sdd_governance_engine.models.finding import Impact, Severity
from sdd_governance_engine.rules import build_finding


def test_no_findings_returns_empty_list() -> None:
    assert build_repair_suggestions([]) == []


def test_blocking_finding_gets_priority_one() -> None:
    finding = build_finding("placeholder_detected", message="Placeholder in spec.")

    suggestions = build_repair_suggestions([finding])

    assert len(suggestions) == 1
    assert suggestions[0].priority == 1
    assert suggestions[0].finding_code == "placeholder_detected"


def test_non_blocking_high_finding_gets_priority_two() -> None:
    finding = build_finding(
        "ambiguous_term",
        message="Vague term.",
        severity=Severity.HIGH,
        blocking=False,
    )

    suggestions = build_repair_suggestions([finding])

    assert suggestions[0].priority == 2


def test_steps_populated_from_catalog_repair_examples() -> None:
    finding = build_finding("default_enum_mismatch", message="Default not in enum.")

    suggestions = build_repair_suggestions([finding])

    assert suggestions[0].steps
    assert any("default" in step.lower() or "enum" in step.lower() for step in suggestions[0].steps)


def test_finding_suggestion_field_prepended_to_steps() -> None:
    finding = build_finding(
        "ambiguous_term",
        message="Vague.",
        suggestion="Replace 'some' with a concrete value.",
    )

    steps = build_repair_suggestions([finding])[0].steps

    assert steps[0] == "Replace 'some' with a concrete value."


def test_duplicate_code_and_path_deduplicated() -> None:
    f1 = build_finding("ambiguous_term", message="First.", path="scope")
    f2 = build_finding("ambiguous_term", message="Second.", path="scope")

    suggestions = build_repair_suggestions([f1, f2])

    assert len(suggestions) == 1


def test_different_paths_not_deduplicated() -> None:
    f1 = build_finding("ambiguous_term", message="In scope.", path="scope")
    f2 = build_finding("ambiguous_term", message="In summary.", path="summary")

    suggestions = build_repair_suggestions([f1, f2])

    assert len(suggestions) == 2


def test_sorted_by_priority_ascending() -> None:
    low = build_finding(
        "ambiguous_term", message="Low priority.", severity=Severity.LOW, blocking=False
    )
    critical = build_finding("placeholder_detected", message="Critical blocking.")

    suggestions = build_repair_suggestions([low, critical])

    assert suggestions[0].priority <= suggestions[1].priority


def test_to_dict_shape() -> None:
    finding = build_finding("placeholder_detected", message="Placeholder.")

    d = build_repair_suggestions([finding])[0].to_dict()

    assert "finding_code" in d
    assert "path" in d
    assert "message" in d
    assert "priority" in d
    assert "steps" in d
    assert "rationale" in d
    assert isinstance(d["steps"], list)
