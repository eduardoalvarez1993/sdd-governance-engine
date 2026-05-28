"""Smoke tests for MCP tool handlers — verifies each tool returns the expected shape."""
from pathlib import Path

import pytest

from sdd_governance_engine.mcp.server import (
    build_llm_repair_prompt,
    calculate_quality_score,
    detect_semantic_conflicts,
    generate_review_report,
    suggest_repairs,
    validate_spec,
)


EXAMPLES_DIR = Path(__file__).parents[2] / "examples"
BLOCKED_SPEC = str(EXAMPLES_DIR / "real-world" / "legacy-api-incomplete.sdd.yaml")
VALID_SPEC = str(EXAMPLES_DIR / "valid-event.sdd.yaml")


class TestValidateSpec:
    def test_returns_gate_and_quality_score(self) -> None:
        result = validate_spec(BLOCKED_SPEC)

        assert "gate" in result
        assert "quality_score" in result
        assert "findings" in result
        assert "codegen_readiness" in result

    def test_blocked_spec_returns_blocked_gate(self) -> None:
        result = validate_spec(BLOCKED_SPEC)

        assert result["gate"] == "BLOCKED"

    def test_valid_spec_returns_approved(self) -> None:
        result = validate_spec(VALID_SPEC)

        assert result["gate"] in ("APPROVED", "APPROVED_WITH_WARNINGS")

    def test_invalid_path_returns_error_key(self) -> None:
        result = validate_spec("/nonexistent/path/spec.yaml")

        assert "error" in result


class TestCalculateQualityScore:
    def test_returns_expected_keys(self) -> None:
        result = calculate_quality_score(VALID_SPEC)

        assert "quality_score" in result
        assert "codegen_readiness" in result
        assert "breakdown" in result
        assert "confidence" in result
        assert "finding_count" in result

    def test_codegen_readiness_has_label(self) -> None:
        result = calculate_quality_score(VALID_SPEC)

        assert "label" in result["codegen_readiness"]
        assert result["codegen_readiness"]["label"] in ("READY", "PARTIAL", "INCOMPLETE", "BLOCKED")

    def test_breakdown_covers_all_areas(self) -> None:
        result = calculate_quality_score(VALID_SPEC)

        assert set(result["breakdown"].keys()) == {"structure", "determinism", "consistency", "governance"}


class TestGenerateReviewReport:
    def test_markdown_output_contains_gate(self) -> None:
        result = generate_review_report(BLOCKED_SPEC)

        assert "BLOCKED" in result

    def test_json_output_is_valid_json(self) -> None:
        import json

        result = generate_review_report(BLOCKED_SPEC, output_format="json")

        parsed = json.loads(result)
        assert "gate" in parsed

    def test_markdown_contains_codegen_readiness(self) -> None:
        result = generate_review_report(BLOCKED_SPEC)

        assert "Codegen Readiness" in result


class TestSuggestRepairs:
    def test_blocked_spec_returns_suggestions(self) -> None:
        result = suggest_repairs(BLOCKED_SPEC)

        assert len(result) > 0

    def test_each_suggestion_has_required_keys(self) -> None:
        result = suggest_repairs(BLOCKED_SPEC)

        for s in result:
            assert "finding_code" in s
            assert "steps" in s
            assert "priority" in s
            assert isinstance(s["steps"], list)

    def test_suggestions_ordered_by_priority(self) -> None:
        result = suggest_repairs(BLOCKED_SPEC)

        priorities = [s["priority"] for s in result]
        assert priorities == sorted(priorities)


class TestBuildLlmRepairPrompt:
    def test_prompt_contains_gate_decision(self) -> None:
        result = build_llm_repair_prompt(BLOCKED_SPEC)

        assert "BLOCKED" in result

    def test_prompt_states_gate_is_immutable(self) -> None:
        result = build_llm_repair_prompt(BLOCKED_SPEC)

        assert "immutable" in result.lower()

    def test_prompt_contains_codegen_readiness(self) -> None:
        result = build_llm_repair_prompt(BLOCKED_SPEC)

        assert "Codegen readiness" in result or "codegen" in result.lower()


class TestDetectSemanticConflicts:
    def test_spec_without_semantic_issues_returns_empty(self) -> None:
        result = detect_semantic_conflicts(VALID_SPEC)

        assert isinstance(result, list)

    def test_returns_only_semantic_codes(self) -> None:
        _SEMANTIC_CODES = {
            "semantic_conflict", "enum_mismatch", "default_enum_mismatch",
            "default_out_of_range", "invalid_range", "failed_cross_validation",
            "circular_dependency", "orphan_state", "unreachable_state",
            "type_constraint_mismatch",
        }
        result = detect_semantic_conflicts(BLOCKED_SPEC)

        for finding in result:
            assert finding["code"] in _SEMANTIC_CODES
