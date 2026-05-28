from collections.abc import Callable
from typing import Any

from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.validators.base import Validator


RuleFn = Callable[[ValidationContext], list[Finding]]


class SpecTypeValidator(Validator):
    def validate(self, context: ValidationContext) -> list[Finding]:
        rules = SPEC_TYPE_RULES.get(context.spec_type)
        if not rules:
            return []

        findings: list[Finding] = []
        for rule in rules:
            findings.extend(rule(context))
        return findings


def missing_api_endpoint_method(context: ValidationContext) -> list[Finding]:
    endpoint = _endpoint(context.data)
    if not endpoint or not _has_value(endpoint.get("method")):
        return [
            _api_finding(
                code="missing_api_endpoint_method",
                path="contracts.endpoint.method",
                message="API spec must declare the endpoint HTTP method.",
                suggestion="Add contracts.endpoint.method with a concrete HTTP method such as GET, POST, PUT, PATCH or DELETE.",
            )
        ]
    return []


def missing_api_endpoint_path(context: ValidationContext) -> list[Finding]:
    endpoint = _endpoint(context.data)
    if not endpoint or not _has_value(endpoint.get("path")):
        return [
            _api_finding(
                code="missing_api_endpoint_path",
                path="contracts.endpoint.path",
                message="API spec must declare the endpoint path.",
                suggestion="Add contracts.endpoint.path with the concrete route served by the API.",
            )
        ]
    return []


def missing_api_endpoint_responses(context: ValidationContext) -> list[Finding]:
    responses = _responses(context.data)
    if not responses:
        return [
            _api_finding(
                code="missing_api_endpoint_responses",
                path="contracts.endpoint.responses",
                message="API spec must declare endpoint responses.",
                suggestion="Add contracts.endpoint.responses with explicit success and error status codes.",
            )
        ]
    return []


def missing_api_success_response(context: ValidationContext) -> list[Finding]:
    responses = _responses(context.data)
    if responses and not any(_is_success_status(code) for code in responses):
        return [
            _api_finding(
                code="missing_api_success_response",
                path="contracts.endpoint.responses",
                message="API spec must declare at least one success status code.",
                suggestion="Add a 2xx response under contracts.endpoint.responses.",
            )
        ]
    return []


def missing_api_error_response(context: ValidationContext) -> list[Finding]:
    responses = _responses(context.data)
    if responses and not any(_is_error_status(code) for code in responses):
        return [
            _api_finding(
                code="missing_api_error_response",
                path="contracts.endpoint.responses",
                message="API spec must declare at least one error status code.",
                suggestion="Add an explicit 4xx or 5xx response under contracts.endpoint.responses.",
            )
        ]
    return []


def missing_api_request_fields(context: ValidationContext) -> list[Finding]:
    request = _request(context.data)
    required_fields = request.get("required_fields", [])
    fields = request.get("fields")

    if isinstance(required_fields, list) and required_fields and not _is_non_empty_mapping(fields):
        return [
            _api_finding(
                code="missing_api_request_fields",
                path="contracts.endpoint.request.fields",
                message="API spec with required request fields must declare request field definitions.",
                suggestion="Add contracts.endpoint.request.fields for every required field.",
            )
        ]
    return []


def missing_event_topic(context: ValidationContext) -> list[Finding]:
    event = _event(context.data)
    if not _has_value(event.get("topic")):
        return [
            _spec_type_finding(
                code="missing_event_topic",
                path="contracts.event.topic",
                message="Event spec must declare the event topic.",
                suggestion="Add contracts.event.topic with the concrete broker topic or channel name.",
            )
        ]
    return []


def missing_event_payload(context: ValidationContext) -> list[Finding]:
    event = _event(context.data)
    if not _is_non_empty_mapping(event.get("payload")):
        return [
            _spec_type_finding(
                code="missing_event_payload",
                path="contracts.event.payload",
                message="Event spec must declare payload fields.",
                suggestion="Add contracts.event.payload with field names and deterministic types.",
            )
        ]
    return []


def missing_event_producer(context: ValidationContext) -> list[Finding]:
    event = _event(context.data)
    if not _has_value(event.get("producer")):
        return [
            _spec_type_finding(
                code="missing_event_producer",
                path="contracts.event.producer",
                message="Event spec must declare the producing system.",
                suggestion="Add contracts.event.producer with the service or component that publishes the event.",
            )
        ]
    return []


def missing_event_consumers(context: ValidationContext) -> list[Finding]:
    event = _event(context.data)
    if not _has_value(event.get("consumers")):
        return [
            _spec_type_finding(
                code="missing_event_consumers",
                path="contracts.event.consumers",
                message="Event spec must declare expected consumers.",
                suggestion="Add contracts.event.consumers with at least one consuming system or an explicit empty-consumer decision.",
            )
        ]
    return []


def missing_event_versioning(context: ValidationContext) -> list[Finding]:
    event = _event(context.data)
    if not _has_value(event.get("versioning")):
        return [
            _spec_type_finding(
                code="missing_event_versioning",
                path="contracts.event.versioning",
                message="Event spec must declare an event versioning rule.",
                suggestion="Add contracts.event.versioning with compatibility and evolution rules.",
            )
        ]
    return []


def missing_migration_rollback_plan(context: ValidationContext) -> list[Finding]:
    migration = _migration(context.data)
    if not _has_value(migration.get("rollback_plan")):
        return [
            _spec_type_finding(
                code="missing_migration_rollback_plan",
                path="contracts.migration.rollback_plan",
                message="Migration spec must declare a rollback plan.",
                suggestion="Add contracts.migration.rollback_plan with deterministic reversal steps or an explicit no-rollback rationale.",
            )
        ]
    return []


def missing_migration_data_impact(context: ValidationContext) -> list[Finding]:
    migration = _migration(context.data)
    if not _has_value(migration.get("data_impact")):
        return [
            _spec_type_finding(
                code="missing_migration_data_impact",
                path="contracts.migration.data_impact",
                message="Migration spec must declare data impact.",
                suggestion="Add contracts.migration.data_impact describing affected tables, fields or records.",
            )
        ]
    return []


def missing_migration_compatibility(context: ValidationContext) -> list[Finding]:
    migration = _migration(context.data)
    if not _has_value(migration.get("compatibility")):
        return [
            _spec_type_finding(
                code="missing_migration_compatibility",
                path="contracts.migration.compatibility",
                message="Migration spec must declare compatibility constraints.",
                suggestion="Add contracts.migration.compatibility with backward/forward compatibility expectations.",
            )
        ]
    return []


def missing_migration_execution_strategy(context: ValidationContext) -> list[Finding]:
    migration = _migration(context.data)
    if not _has_value(migration.get("execution_strategy")):
        return [
            _spec_type_finding(
                code="missing_migration_execution_strategy",
                path="contracts.migration.execution_strategy",
                message="Migration spec must declare an execution strategy.",
                suggestion="Add contracts.migration.execution_strategy with ordering, batching, locks or rollout details.",
            )
        ]
    return []


def missing_migration_post_validation(context: ValidationContext) -> list[Finding]:
    migration = _migration(context.data)
    if not _has_value(migration.get("post_validation")):
        return [
            _spec_type_finding(
                code="missing_migration_post_validation",
                path="contracts.migration.post_validation",
                message="Migration spec must declare post-migration validation.",
                suggestion="Add contracts.migration.post_validation with checks that prove the migration completed correctly.",
            )
        ]
    return []


def missing_ui_target(context: ValidationContext) -> list[Finding]:
    ui = _ui(context.data)
    if not (_has_value(ui.get("screen")) or _has_value(ui.get("component"))):
        return [
            _spec_type_finding(
                code="missing_ui_target",
                path="contracts.ui",
                message="UI spec must declare a target screen or component.",
                suggestion="Add contracts.ui.screen or contracts.ui.component with the concrete UI target.",
            )
        ]
    return []


def missing_ui_visual_states(context: ValidationContext) -> list[Finding]:
    ui = _ui(context.data)
    if not _has_value(ui.get("visual_states")):
        return [
            _spec_type_finding(
                code="missing_ui_visual_states",
                path="contracts.ui.visual_states",
                message="UI spec must declare visual states.",
                suggestion="Add contracts.ui.visual_states such as empty, loading, ready and disabled states.",
            )
        ]
    return []


def missing_ui_user_events(context: ValidationContext) -> list[Finding]:
    ui = _ui(context.data)
    if not _has_value(ui.get("user_events")):
        return [
            _spec_type_finding(
                code="missing_ui_user_events",
                path="contracts.ui.user_events",
                message="UI spec must declare user events.",
                suggestion="Add contracts.ui.user_events with concrete actions such as submit, cancel or retry.",
            )
        ]
    return []


def missing_ui_error_states(context: ValidationContext) -> list[Finding]:
    ui = _ui(context.data)
    if not _has_value(ui.get("error_states")):
        return [
            _spec_type_finding(
                code="missing_ui_error_states",
                path="contracts.ui.error_states",
                message="UI spec must declare error states.",
                suggestion="Add contracts.ui.error_states with deterministic messages or recovery behavior.",
            )
        ]
    return []


def missing_ui_responsive_behavior(context: ValidationContext) -> list[Finding]:
    ui = _ui(context.data)
    if not _has_value(ui.get("responsive_behavior")):
        return [
            _spec_type_finding(
                code="missing_ui_responsive_behavior",
                path="contracts.ui.responsive_behavior",
                message="UI spec must declare responsive behavior.",
                suggestion="Add contracts.ui.responsive_behavior for applicable viewport or layout behavior.",
            )
        ]
    return []


def missing_workflow_steps(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="workflow",
        field_name="steps",
        code="missing_workflow_steps",
        message="Workflow spec must declare steps.",
        suggestion="Add contracts.workflow.steps with the ordered workflow steps.",
    )


def missing_workflow_states(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="workflow",
        field_name="states",
        code="missing_workflow_states",
        message="Workflow spec must declare states.",
        suggestion="Add contracts.workflow.states with the possible workflow states.",
    )


def missing_workflow_transitions(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="workflow",
        field_name="transitions",
        code="missing_workflow_transitions",
        message="Workflow spec must declare transitions.",
        suggestion="Add contracts.workflow.transitions with deterministic state or step transitions.",
    )


def missing_workflow_known_failures(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="workflow",
        field_name="known_failures",
        code="missing_workflow_known_failures",
        message="Workflow spec must declare known failures.",
        suggestion="Add contracts.workflow.known_failures with expected failure modes and handling.",
    )


def missing_workflow_completion_criteria(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="workflow",
        field_name="completion_criteria",
        code="missing_workflow_completion_criteria",
        message="Workflow spec must declare completion criteria.",
        suggestion="Add contracts.workflow.completion_criteria with deterministic success criteria.",
    )


def missing_integration_source_system(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="integration",
        field_name="source_system",
        code="missing_integration_source_system",
        message="Integration spec must declare the source system.",
        suggestion="Add contracts.integration.source_system with the system that initiates or sends data.",
    )


def missing_integration_target_system(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="integration",
        field_name="target_system",
        code="missing_integration_target_system",
        message="Integration spec must declare the target system.",
        suggestion="Add contracts.integration.target_system with the receiving system.",
    )


def missing_integration_io_contract(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="integration",
        field_name="io_contract",
        code="missing_integration_io_contract",
        message="Integration spec must declare an input/output contract.",
        suggestion="Add contracts.integration.io_contract with deterministic input and output shapes.",
    )


def missing_integration_retry_strategy(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="integration",
        field_name="retry_strategy",
        code="missing_integration_retry_strategy",
        message="Integration spec must declare a retry strategy.",
        suggestion="Add contracts.integration.retry_strategy with attempts, backoff and retryable errors.",
    )


def missing_integration_timeout(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="integration",
        field_name="timeout",
        code="missing_integration_timeout",
        message="Integration spec must declare timeout.",
        suggestion="Add contracts.integration.timeout with a concrete timeout value or policy.",
    )


def missing_integration_error_handling(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="integration",
        field_name="errors",
        code="missing_integration_error_handling",
        message="Integration spec must declare expected errors.",
        suggestion="Add contracts.integration.errors with expected error cases and handling.",
    )


def missing_infra_target_resource(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="infra",
        field_name="target_resource",
        code="missing_infra_target_resource",
        message="Infra spec must declare the target resource.",
        suggestion="Add contracts.infra.target_resource with the concrete resource being created or changed.",
    )


def missing_infra_environment(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="infra",
        field_name="environment",
        code="missing_infra_environment",
        message="Infra spec must declare the target environment.",
        suggestion="Add contracts.infra.environment with the target environment such as dev, staging or production.",
    )


def missing_infra_security(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="infra",
        field_name="security",
        code="missing_infra_security",
        message="Infra spec must declare security requirements.",
        suggestion="Add contracts.infra.security with network, IAM, secret or encryption requirements.",
    )


def missing_infra_capacity(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="infra",
        field_name="capacity",
        code="missing_infra_capacity",
        message="Infra spec must declare capacity requirements.",
        suggestion="Add contracts.infra.capacity with size, scaling or throughput requirements.",
    )


def missing_infra_rollback(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="infra",
        field_name="rollback",
        code="missing_infra_rollback",
        message="Infra spec must declare rollback or reversal behavior.",
        suggestion="Add contracts.infra.rollback with deterministic reversal steps.",
    )


def missing_batch_schedule_window(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="batch",
        field_name="schedule_window",
        code="missing_batch_schedule_window",
        message="Batch spec must declare an execution window.",
        suggestion="Add contracts.batch.schedule_window with concrete start/end or cadence constraints.",
    )


def missing_batch_input(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="batch",
        field_name="input",
        code="missing_batch_input",
        message="Batch spec must declare input.",
        suggestion="Add contracts.batch.input with the source data, file, query or event selection.",
    )


def missing_batch_output(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="batch",
        field_name="output",
        code="missing_batch_output",
        message="Batch spec must declare output.",
        suggestion="Add contracts.batch.output with produced files, records, events or side effects.",
    )


def missing_batch_idempotency(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="batch",
        field_name="idempotency",
        code="missing_batch_idempotency",
        message="Batch spec must declare idempotency behavior.",
        suggestion="Add contracts.batch.idempotency with duplicate-run behavior and keys.",
    )


def missing_batch_reprocessing(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="batch",
        field_name="reprocessing",
        code="missing_batch_reprocessing",
        message="Batch spec must declare reprocessing behavior.",
        suggestion="Add contracts.batch.reprocessing with rerun scope, checkpoints or replay rules.",
    )


def missing_batch_failure_handling(context: ValidationContext) -> list[Finding]:
    return _missing_contract_value(
        context,
        contract_name="batch",
        field_name="failure_handling",
        code="missing_batch_failure_handling",
        message="Batch spec must declare failure handling.",
        suggestion="Add contracts.batch.failure_handling with partial failure, alerting and recovery behavior.",
    )


API_RULES: tuple[RuleFn, ...] = (
    missing_api_endpoint_method,
    missing_api_endpoint_path,
    missing_api_endpoint_responses,
    missing_api_success_response,
    missing_api_error_response,
    missing_api_request_fields,
)


EVENT_RULES: tuple[RuleFn, ...] = (
    missing_event_topic,
    missing_event_payload,
    missing_event_producer,
    missing_event_consumers,
    missing_event_versioning,
)


MIGRATION_RULES: tuple[RuleFn, ...] = (
    missing_migration_rollback_plan,
    missing_migration_data_impact,
    missing_migration_compatibility,
    missing_migration_execution_strategy,
    missing_migration_post_validation,
)


UI_RULES: tuple[RuleFn, ...] = (
    missing_ui_target,
    missing_ui_visual_states,
    missing_ui_user_events,
    missing_ui_error_states,
    missing_ui_responsive_behavior,
)


WORKFLOW_RULES: tuple[RuleFn, ...] = (
    missing_workflow_steps,
    missing_workflow_states,
    missing_workflow_transitions,
    missing_workflow_known_failures,
    missing_workflow_completion_criteria,
)


INTEGRATION_RULES: tuple[RuleFn, ...] = (
    missing_integration_source_system,
    missing_integration_target_system,
    missing_integration_io_contract,
    missing_integration_retry_strategy,
    missing_integration_timeout,
    missing_integration_error_handling,
)


INFRA_RULES: tuple[RuleFn, ...] = (
    missing_infra_target_resource,
    missing_infra_environment,
    missing_infra_security,
    missing_infra_capacity,
    missing_infra_rollback,
)


BATCH_RULES: tuple[RuleFn, ...] = (
    missing_batch_schedule_window,
    missing_batch_input,
    missing_batch_output,
    missing_batch_idempotency,
    missing_batch_reprocessing,
    missing_batch_failure_handling,
)


SPEC_TYPE_RULES: dict[str, tuple[RuleFn, ...]] = {
    "api": API_RULES,
    "event": EVENT_RULES,
    "migration": MIGRATION_RULES,
    "ui": UI_RULES,
    "workflow": WORKFLOW_RULES,
    "integration": INTEGRATION_RULES,
    "infra": INFRA_RULES,
    "batch": BATCH_RULES,
}


def _api_finding(code: str, path: str, message: str, suggestion: str) -> Finding:
    return _spec_type_finding(code, path, message, suggestion)


def _spec_type_finding(code: str, path: str, message: str, suggestion: str) -> Finding:
    return build_finding(
        code=code,
        path=path,
        message=message,
        suggestion=suggestion,
    )


def _endpoint(data: dict[str, Any]) -> dict[str, Any]:
    contracts = data.get("contracts", {})
    if not isinstance(contracts, dict):
        return {}
    endpoint = contracts.get("endpoint", {})
    return endpoint if isinstance(endpoint, dict) else {}


def _request(data: dict[str, Any]) -> dict[str, Any]:
    request = _endpoint(data).get("request", {})
    return request if isinstance(request, dict) else {}


def _event(data: dict[str, Any]) -> dict[str, Any]:
    return _contract(data, "event")


def _migration(data: dict[str, Any]) -> dict[str, Any]:
    return _contract(data, "migration")


def _ui(data: dict[str, Any]) -> dict[str, Any]:
    return _contract(data, "ui")


def _missing_contract_value(
    context: ValidationContext,
    *,
    contract_name: str,
    field_name: str,
    code: str,
    message: str,
    suggestion: str,
) -> list[Finding]:
    contract = _contract(context.data, contract_name)
    if _has_value(contract.get(field_name)):
        return []
    return [
        _spec_type_finding(
            code=code,
            path=f"contracts.{contract_name}.{field_name}",
            message=message,
            suggestion=suggestion,
        )
    ]


def _contract(data: dict[str, Any], name: str) -> dict[str, Any]:
    contracts = data.get("contracts", {})
    if not isinstance(contracts, dict):
        return {}
    contract = contracts.get(name, {})
    return contract if isinstance(contract, dict) else {}


def _responses(data: dict[str, Any]) -> dict[str, Any]:
    responses = _endpoint(data).get("responses", {})
    return responses if isinstance(responses, dict) else {}


def _has_value(value: object) -> bool:
    return value is not None and value != "" and value != [] and value != {}


def _is_non_empty_mapping(value: object) -> bool:
    return isinstance(value, dict) and bool(value)


def _is_success_status(code: object) -> bool:
    try:
        return 200 <= int(str(code)) <= 299
    except ValueError:
        return False


def _is_error_status(code: object) -> bool:
    try:
        return 400 <= int(str(code)) <= 599
    except ValueError:
        return False
