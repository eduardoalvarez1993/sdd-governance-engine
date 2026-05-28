from pathlib import Path

from sdd_governance_engine.core.runner import validate_spec
from sdd_governance_engine.models.report import GateDecision


def test_validate_spec_approves_clean_json_fixture() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "payment-api.sdd.json"

    report = validate_spec(str(fixture))

    assert report.gate == GateDecision.APPROVED
    assert report.quality_score == 100
    assert report.findings == []


def test_validate_spec_blocks_consistency_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-consistency.sdd.json"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert report.quality_score < 100
    assert report.quality.penalties
    assert "required_field_not_declared" in codes
    assert "example_field_not_declared" in codes
    assert "example_status_code_not_declared" in codes
    assert "traceability_unknown_requirement" in codes
    assert "unapproved_dependency" in codes
    assert "unknown_blocking_rule" in codes


def test_validate_spec_blocks_api_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-api-structure.sdd.json"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert report.quality_score < 100
    assert "missing_api_endpoint_method" in codes
    assert "missing_api_endpoint_path" in codes
    assert "missing_api_success_response" in codes
    assert "missing_api_request_fields" in codes


def test_validate_spec_respects_lightweight_enabled_rules() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-api-structure.sdd.json"

    report = validate_spec(str(fixture), profile_override="lightweight")
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.APPROVED
    assert "missing_api_endpoint_method" not in codes
    assert "missing_api_endpoint_path" not in codes
    assert "missing_api_success_response" not in codes
    assert "required_field_not_declared" not in codes


def test_validate_spec_approves_v12c_valid_fixtures() -> None:
    examples_dir = Path(__file__).parents[2] / "examples"

    for filename in ("valid-event.sdd.yaml", "valid-migration.sdd.yaml", "valid-ui.sdd.yaml"):
        report = validate_spec(str(examples_dir / filename))

        assert report.gate == GateDecision.APPROVED
        assert report.findings == []


def test_validate_spec_blocks_event_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-event.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_event_topic" in codes
    assert "missing_event_payload" in codes
    assert "missing_event_producer" in codes
    assert "missing_event_consumers" in codes
    assert "missing_event_versioning" in codes


def test_validate_spec_blocks_migration_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-migration.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_migration_rollback_plan" in codes
    assert "missing_migration_data_impact" in codes
    assert "missing_migration_compatibility" in codes
    assert "missing_migration_execution_strategy" in codes
    assert "missing_migration_post_validation" in codes


def test_validate_spec_blocks_ui_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-ui.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_ui_target" in codes
    assert "missing_ui_visual_states" in codes
    assert "missing_ui_user_events" in codes
    assert "missing_ui_error_states" in codes
    assert "missing_ui_responsive_behavior" in codes


def test_validate_spec_approves_v12d_valid_fixtures() -> None:
    examples_dir = Path(__file__).parents[2] / "examples"

    for filename in (
        "valid-workflow.sdd.yaml",
        "valid-integration.sdd.yaml",
        "valid-infra.sdd.yaml",
        "valid-batch.sdd.yaml",
    ):
        report = validate_spec(str(examples_dir / filename))

        assert report.gate == GateDecision.APPROVED
        assert report.findings == []


def test_validate_spec_blocks_workflow_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-workflow.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_workflow_steps" in codes
    assert "missing_workflow_states" in codes
    assert "missing_workflow_transitions" in codes
    assert "missing_workflow_known_failures" in codes
    assert "missing_workflow_completion_criteria" in codes


def test_validate_spec_blocks_integration_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-integration.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_integration_source_system" in codes
    assert "missing_integration_target_system" in codes
    assert "missing_integration_io_contract" in codes
    assert "missing_integration_retry_strategy" in codes
    assert "missing_integration_timeout" in codes
    assert "missing_integration_error_handling" in codes


def test_validate_spec_blocks_infra_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-infra.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_infra_target_resource" in codes
    assert "missing_infra_environment" in codes
    assert "missing_infra_security" in codes
    assert "missing_infra_capacity" in codes
    assert "missing_infra_rollback" in codes


def test_validate_spec_blocks_batch_structure_errors() -> None:
    fixture = Path(__file__).parents[2] / "examples" / "invalid-batch.sdd.yaml"

    report = validate_spec(str(fixture))
    codes = {finding.code for finding in report.findings}

    assert report.gate == GateDecision.BLOCKED
    assert "missing_batch_schedule_window" in codes
    assert "missing_batch_input" in codes
    assert "missing_batch_output" in codes
    assert "missing_batch_idempotency" in codes
    assert "missing_batch_reprocessing" in codes
    assert "missing_batch_failure_handling" in codes

