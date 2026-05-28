from pathlib import Path

import pytest

from sdd_governance_engine.core.runner import validate_spec
from sdd_governance_engine.models.report import GateDecision
from sdd_governance_engine.parser.yaml_parser import parse_spec


REAL_WORLD_DIR = Path(__file__).parents[2] / "examples" / "real-world"


@pytest.mark.parametrize(
    ("filename", "expected_codes"),
    [
        (
            "legacy-api-incomplete.sdd.yaml",
            {
                "missing_api_success_response",
                "required_field_not_declared",
                "example_field_not_declared",
                "example_status_code_not_declared",
            },
        ),
        ("event-versioning-gap.sdd.yaml", {"missing_event_versioning"}),
        (
            "workflow-step-gap.sdd.yaml",
            {
                "missing_workflow_transitions",
                "missing_workflow_known_failures",
                "missing_workflow_completion_criteria",
            },
        ),
        (
            "integration-runtime-gap.sdd.yaml",
            {
                "missing_integration_retry_strategy",
                "missing_integration_timeout",
                "missing_integration_error_handling",
            },
        ),
        ("infra-no-rollback.sdd.yaml", {"missing_infra_capacity", "missing_infra_rollback"}),
        (
            "batch-no-idempotency.sdd.yaml",
            {
                "missing_batch_idempotency",
                "missing_batch_reprocessing",
                "missing_batch_failure_handling",
            },
        ),
        (
            "partial-squad-spec.sdd.yaml",
            {
                "missing_ui_user_events",
                "missing_ui_error_states",
                "missing_ui_responsive_behavior",
            },
        ),
    ],
)
def test_real_world_invalid_fixtures_block_with_actionable_findings(
    filename: str,
    expected_codes: set[str],
) -> None:
    report = validate_spec(str(REAL_WORLD_DIR / filename))
    findings_by_code = {finding.code: finding for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert expected_codes <= set(findings_by_code)

    for code in expected_codes:
        finding = findings_by_code[code]
        assert finding.path
        assert finding.suggestion


def test_real_world_malformed_yaml_fixture_is_not_parseable() -> None:
    fixture = REAL_WORLD_DIR / "malformed-enterprise-yaml.sdd.yaml"

    with pytest.raises(Exception):
        parse_spec(str(fixture))
