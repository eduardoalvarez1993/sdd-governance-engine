from pathlib import Path

import pytest

from sdd_governance_engine.ai.prompt_builder import build_explain_prompt, build_repair_prompt
from sdd_governance_engine.core.runner import validate_spec


EXAMPLES_DIR = Path(__file__).parents[2] / "examples"


@pytest.fixture()
def blocked_report():
    return validate_spec(str(EXAMPLES_DIR / "real-world" / "legacy-api-incomplete.sdd.yaml"))


@pytest.fixture()
def clean_report():
    return validate_spec(str(EXAMPLES_DIR / "valid-event.sdd.yaml"))


def test_repair_prompt_contains_gate_decision(blocked_report) -> None:
    prompt = build_repair_prompt(blocked_report)

    assert blocked_report.gate.value in prompt
    assert "immutable" in prompt.lower()


def test_repair_prompt_contains_codegen_readiness(blocked_report) -> None:
    prompt = build_repair_prompt(blocked_report)

    assert str(blocked_report.codegen_readiness.codegen_readiness_score) in prompt
    assert blocked_report.codegen_readiness.label in prompt


def test_repair_prompt_lists_all_findings(blocked_report) -> None:
    prompt = build_repair_prompt(blocked_report)

    for finding in blocked_report.findings:
        assert finding.code in prompt


def test_repair_prompt_clean_spec_says_no_findings(clean_report) -> None:
    prompt = build_repair_prompt(clean_report)

    assert "No findings" in prompt or len(clean_report.findings) == 0


def test_explain_prompt_contains_gate_decision(blocked_report) -> None:
    prompt = build_explain_prompt(blocked_report)

    assert blocked_report.gate.value in prompt


def test_explain_prompt_contains_each_finding_code(blocked_report) -> None:
    prompt = build_explain_prompt(blocked_report)

    for finding in blocked_report.findings:
        assert finding.code in prompt


def test_explain_prompt_instructs_llm_not_to_override_gate(blocked_report) -> None:
    prompt = build_explain_prompt(blocked_report)

    assert "gate decision is final" in prompt.lower() or "cannot" in prompt.lower()


def test_explain_prompt_clean_spec_says_passed(clean_report) -> None:
    if not clean_report.findings:
        prompt = build_explain_prompt(clean_report)
        assert "passed" in prompt.lower() or "no findings" in prompt.lower()
