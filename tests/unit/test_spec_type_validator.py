from copy import deepcopy

import pytest

from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.validators.spec_type_validator import (
    SpecTypeValidator,
    missing_batch_failure_handling,
    missing_batch_idempotency,
    missing_batch_input,
    missing_batch_output,
    missing_batch_reprocessing,
    missing_batch_schedule_window,
    missing_api_endpoint_method,
    missing_api_endpoint_path,
    missing_api_endpoint_responses,
    missing_api_error_response,
    missing_api_request_fields,
    missing_api_success_response,
    missing_event_consumers,
    missing_event_payload,
    missing_event_producer,
    missing_event_topic,
    missing_event_versioning,
    missing_infra_capacity,
    missing_infra_environment,
    missing_infra_rollback,
    missing_infra_security,
    missing_infra_target_resource,
    missing_integration_error_handling,
    missing_integration_io_contract,
    missing_integration_retry_strategy,
    missing_integration_source_system,
    missing_integration_target_system,
    missing_integration_timeout,
    missing_migration_compatibility,
    missing_migration_data_impact,
    missing_migration_execution_strategy,
    missing_migration_post_validation,
    missing_migration_rollback_plan,
    missing_ui_error_states,
    missing_ui_responsive_behavior,
    missing_ui_target,
    missing_ui_user_events,
    missing_ui_visual_states,
    missing_workflow_completion_criteria,
    missing_workflow_known_failures,
    missing_workflow_states,
    missing_workflow_steps,
    missing_workflow_transitions,
)


def _context(data: dict, spec_type: str = "api") -> ValidationContext:
    return ValidationContext(
        data=data,
        source_path="inline",
        profile="strict",
        spec_type=spec_type,
    )


def _base_api_spec() -> dict:
    return {
        "spec_type": "api",
        "contracts": {
            "endpoint": {
                "method": "POST",
                "path": "/v1/payments",
                "request": {
                    "required_fields": ["customer_id"],
                    "fields": {"customer_id": {"type": "string"}},
                },
                "responses": {
                    "201": {"description": "Created."},
                    "400": {"description": "Invalid request."},
                },
            }
        },
    }


def _base_event_spec() -> dict:
    return {
        "spec_type": "event",
        "contracts": {
            "event": {
                "topic": "payments.created.v1",
                "payload": {"payment_id": {"type": "string"}},
                "producer": "payment-api",
                "consumers": ["ledger-worker"],
                "versioning": {"compatibility": "backward"},
            }
        },
    }


def _base_migration_spec() -> dict:
    return {
        "spec_type": "migration",
        "contracts": {
            "migration": {
                "rollback_plan": ["restore previous nullable setting"],
                "data_impact": {"tables": ["payments"]},
                "compatibility": "backward compatible while app v1 is active",
                "execution_strategy": {"mode": "online", "batch_size": 500},
                "post_validation": ["count payments with null status"],
            }
        },
    }


def _base_ui_spec() -> dict:
    return {
        "spec_type": "ui",
        "contracts": {
            "ui": {
                "screen": "PaymentForm",
                "visual_states": ["empty", "loading", "ready", "disabled"],
                "user_events": ["submit", "cancel"],
                "error_states": ["validation_error", "gateway_unavailable"],
                "responsive_behavior": {"mobile": "single_column"},
            }
        },
    }


def _base_workflow_spec() -> dict:
    return {
        "spec_type": "workflow",
        "contracts": {
            "workflow": {
                "steps": ["receive_request", "approve_request"],
                "states": ["pending", "approved", "failed"],
                "transitions": [{"from": "pending", "to": "approved", "on": "approve"}],
                "known_failures": ["approval_timeout"],
                "completion_criteria": ["request is approved or failed"],
            }
        },
    }


def _base_integration_spec() -> dict:
    return {
        "spec_type": "integration",
        "contracts": {
            "integration": {
                "source_system": "payment-api",
                "target_system": "ledger-api",
                "io_contract": {"input": "payment", "output": "ledger_entry"},
                "retry_strategy": {"max_attempts": 3},
                "timeout": {"ms": 2000},
                "errors": ["timeout", "validation_error"],
            }
        },
    }


def _base_infra_spec() -> dict:
    return {
        "spec_type": "infra",
        "contracts": {
            "infra": {
                "target_resource": "payment-worker-queue",
                "environment": "production",
                "security": {"encryption": "required"},
                "capacity": {"max_messages": 100000},
                "rollback": ["restore previous queue policy"],
            }
        },
    }


def _base_batch_spec() -> dict:
    return {
        "spec_type": "batch",
        "contracts": {
            "batch": {
                "schedule_window": "01:00-03:00 UTC",
                "input": {"source": "payments"},
                "output": {"target": "payment_summary"},
                "idempotency": {"key": "processing_date"},
                "reprocessing": {"mode": "date_partition"},
                "failure_handling": {"partial_failure": "retry_failed_partition"},
            }
        },
    }


def test_spec_type_validator_skips_specs_without_registered_rules() -> None:
    data = {"spec_type": "custom", "contracts": {}}

    assert SpecTypeValidator().validate(_context(data, spec_type="custom")) == []


def test_missing_api_endpoint_method_positive_and_negative() -> None:
    clean = _base_api_spec()
    assert missing_api_endpoint_method(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"].pop("method")
    findings = missing_api_endpoint_method(_context(invalid))

    assert findings[0].code == "missing_api_endpoint_method"
    assert findings[0].blocking is True


def test_missing_api_endpoint_path_positive_and_negative() -> None:
    clean = _base_api_spec()
    assert missing_api_endpoint_path(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["path"] = ""
    findings = missing_api_endpoint_path(_context(invalid))

    assert findings[0].code == "missing_api_endpoint_path"


def test_missing_api_endpoint_responses_positive_and_negative() -> None:
    clean = _base_api_spec()
    assert missing_api_endpoint_responses(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["responses"] = {}
    findings = missing_api_endpoint_responses(_context(invalid))

    assert findings[0].code == "missing_api_endpoint_responses"


def test_missing_api_success_response_positive_and_negative() -> None:
    clean = _base_api_spec()
    assert missing_api_success_response(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["responses"] = {
        "400": {"description": "Invalid request."},
        "502": {"description": "Gateway unavailable."},
    }
    findings = missing_api_success_response(_context(invalid))

    assert findings[0].code == "missing_api_success_response"


def test_missing_api_error_response_positive_and_negative() -> None:
    clean = _base_api_spec()
    assert missing_api_error_response(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["responses"] = {
        "200": {"description": "OK."},
        "201": {"description": "Created."},
    }
    findings = missing_api_error_response(_context(invalid))

    assert findings[0].code == "missing_api_error_response"


def test_missing_api_request_fields_positive_and_negative() -> None:
    clean = _base_api_spec()
    assert missing_api_request_fields(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["request"].pop("fields")
    findings = missing_api_request_fields(_context(invalid))

    assert findings[0].code == "missing_api_request_fields"


def test_missing_event_topic_positive_and_negative() -> None:
    clean = _base_event_spec()
    assert missing_event_topic(_context(clean, spec_type="event")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["event"].pop("topic")
    findings = missing_event_topic(_context(invalid, spec_type="event"))

    assert findings[0].code == "missing_event_topic"


def test_missing_event_payload_positive_and_negative() -> None:
    clean = _base_event_spec()
    assert missing_event_payload(_context(clean, spec_type="event")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["event"]["payload"] = {}
    findings = missing_event_payload(_context(invalid, spec_type="event"))

    assert findings[0].code == "missing_event_payload"


def test_missing_event_producer_positive_and_negative() -> None:
    clean = _base_event_spec()
    assert missing_event_producer(_context(clean, spec_type="event")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["event"]["producer"] = ""
    findings = missing_event_producer(_context(invalid, spec_type="event"))

    assert findings[0].code == "missing_event_producer"


def test_missing_event_consumers_positive_and_negative() -> None:
    clean = _base_event_spec()
    assert missing_event_consumers(_context(clean, spec_type="event")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["event"]["consumers"] = []
    findings = missing_event_consumers(_context(invalid, spec_type="event"))

    assert findings[0].code == "missing_event_consumers"


def test_missing_event_versioning_positive_and_negative() -> None:
    clean = _base_event_spec()
    assert missing_event_versioning(_context(clean, spec_type="event")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["event"].pop("versioning")
    findings = missing_event_versioning(_context(invalid, spec_type="event"))

    assert findings[0].code == "missing_event_versioning"


def test_missing_migration_rollback_plan_positive_and_negative() -> None:
    clean = _base_migration_spec()
    assert missing_migration_rollback_plan(_context(clean, spec_type="migration")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["migration"]["rollback_plan"] = []
    findings = missing_migration_rollback_plan(_context(invalid, spec_type="migration"))

    assert findings[0].code == "missing_migration_rollback_plan"
    assert findings[0].blocking is True


def test_missing_migration_data_impact_positive_and_negative() -> None:
    clean = _base_migration_spec()
    assert missing_migration_data_impact(_context(clean, spec_type="migration")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["migration"].pop("data_impact")
    findings = missing_migration_data_impact(_context(invalid, spec_type="migration"))

    assert findings[0].code == "missing_migration_data_impact"


def test_missing_migration_compatibility_positive_and_negative() -> None:
    clean = _base_migration_spec()
    assert missing_migration_compatibility(_context(clean, spec_type="migration")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["migration"]["compatibility"] = ""
    findings = missing_migration_compatibility(_context(invalid, spec_type="migration"))

    assert findings[0].code == "missing_migration_compatibility"


def test_missing_migration_execution_strategy_positive_and_negative() -> None:
    clean = _base_migration_spec()
    assert missing_migration_execution_strategy(_context(clean, spec_type="migration")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["migration"]["execution_strategy"] = {}
    findings = missing_migration_execution_strategy(_context(invalid, spec_type="migration"))

    assert findings[0].code == "missing_migration_execution_strategy"


def test_missing_migration_post_validation_positive_and_negative() -> None:
    clean = _base_migration_spec()
    assert missing_migration_post_validation(_context(clean, spec_type="migration")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["migration"].pop("post_validation")
    findings = missing_migration_post_validation(_context(invalid, spec_type="migration"))

    assert findings[0].code == "missing_migration_post_validation"


def test_missing_ui_target_positive_and_negative() -> None:
    clean = _base_ui_spec()
    assert missing_ui_target(_context(clean, spec_type="ui")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["ui"].pop("screen")
    findings = missing_ui_target(_context(invalid, spec_type="ui"))

    assert findings[0].code == "missing_ui_target"


def test_missing_ui_visual_states_positive_and_negative() -> None:
    clean = _base_ui_spec()
    assert missing_ui_visual_states(_context(clean, spec_type="ui")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["ui"]["visual_states"] = []
    findings = missing_ui_visual_states(_context(invalid, spec_type="ui"))

    assert findings[0].code == "missing_ui_visual_states"


def test_missing_ui_user_events_positive_and_negative() -> None:
    clean = _base_ui_spec()
    assert missing_ui_user_events(_context(clean, spec_type="ui")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["ui"].pop("user_events")
    findings = missing_ui_user_events(_context(invalid, spec_type="ui"))

    assert findings[0].code == "missing_ui_user_events"


def test_missing_ui_error_states_positive_and_negative() -> None:
    clean = _base_ui_spec()
    assert missing_ui_error_states(_context(clean, spec_type="ui")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["ui"]["error_states"] = ""
    findings = missing_ui_error_states(_context(invalid, spec_type="ui"))

    assert findings[0].code == "missing_ui_error_states"


def test_missing_ui_responsive_behavior_positive_and_negative() -> None:
    clean = _base_ui_spec()
    assert missing_ui_responsive_behavior(_context(clean, spec_type="ui")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["ui"].pop("responsive_behavior")
    findings = missing_ui_responsive_behavior(_context(invalid, spec_type="ui"))

    assert findings[0].code == "missing_ui_responsive_behavior"
    assert findings[0].blocking is False


@pytest.mark.parametrize(
    ("rule", "spec_factory", "spec_type", "contract_name", "field_name", "code"),
    [
        (missing_workflow_steps, _base_workflow_spec, "workflow", "workflow", "steps", "missing_workflow_steps"),
        (missing_workflow_states, _base_workflow_spec, "workflow", "workflow", "states", "missing_workflow_states"),
        (
            missing_workflow_transitions,
            _base_workflow_spec,
            "workflow",
            "workflow",
            "transitions",
            "missing_workflow_transitions",
        ),
        (
            missing_workflow_known_failures,
            _base_workflow_spec,
            "workflow",
            "workflow",
            "known_failures",
            "missing_workflow_known_failures",
        ),
        (
            missing_workflow_completion_criteria,
            _base_workflow_spec,
            "workflow",
            "workflow",
            "completion_criteria",
            "missing_workflow_completion_criteria",
        ),
        (
            missing_integration_source_system,
            _base_integration_spec,
            "integration",
            "integration",
            "source_system",
            "missing_integration_source_system",
        ),
        (
            missing_integration_target_system,
            _base_integration_spec,
            "integration",
            "integration",
            "target_system",
            "missing_integration_target_system",
        ),
        (
            missing_integration_io_contract,
            _base_integration_spec,
            "integration",
            "integration",
            "io_contract",
            "missing_integration_io_contract",
        ),
        (
            missing_integration_retry_strategy,
            _base_integration_spec,
            "integration",
            "integration",
            "retry_strategy",
            "missing_integration_retry_strategy",
        ),
        (
            missing_integration_timeout,
            _base_integration_spec,
            "integration",
            "integration",
            "timeout",
            "missing_integration_timeout",
        ),
        (
            missing_integration_error_handling,
            _base_integration_spec,
            "integration",
            "integration",
            "errors",
            "missing_integration_error_handling",
        ),
        (missing_infra_target_resource, _base_infra_spec, "infra", "infra", "target_resource", "missing_infra_target_resource"),
        (missing_infra_environment, _base_infra_spec, "infra", "infra", "environment", "missing_infra_environment"),
        (missing_infra_security, _base_infra_spec, "infra", "infra", "security", "missing_infra_security"),
        (missing_infra_capacity, _base_infra_spec, "infra", "infra", "capacity", "missing_infra_capacity"),
        (missing_infra_rollback, _base_infra_spec, "infra", "infra", "rollback", "missing_infra_rollback"),
        (
            missing_batch_schedule_window,
            _base_batch_spec,
            "batch",
            "batch",
            "schedule_window",
            "missing_batch_schedule_window",
        ),
        (missing_batch_input, _base_batch_spec, "batch", "batch", "input", "missing_batch_input"),
        (missing_batch_output, _base_batch_spec, "batch", "batch", "output", "missing_batch_output"),
        (missing_batch_idempotency, _base_batch_spec, "batch", "batch", "idempotency", "missing_batch_idempotency"),
        (missing_batch_reprocessing, _base_batch_spec, "batch", "batch", "reprocessing", "missing_batch_reprocessing"),
        (
            missing_batch_failure_handling,
            _base_batch_spec,
            "batch",
            "batch",
            "failure_handling",
            "missing_batch_failure_handling",
        ),
    ],
)
def test_v12d_rules_positive_and_negative(
    rule,
    spec_factory,
    spec_type: str,
    contract_name: str,
    field_name: str,
    code: str,
) -> None:
    clean = spec_factory()
    assert rule(_context(clean, spec_type=spec_type)) == []

    invalid = deepcopy(clean)
    invalid["contracts"][contract_name][field_name] = {}
    findings = rule(_context(invalid, spec_type=spec_type))

    assert findings[0].code == code
    assert findings[0].path == f"contracts.{contract_name}.{field_name}"
