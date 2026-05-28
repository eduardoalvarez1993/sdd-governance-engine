from collections.abc import Callable
from typing import Any

from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.validators.base import Validator


RuleFn = Callable[[ValidationContext], list[Finding]]


class SemanticValidator(Validator):
    rules: tuple[RuleFn, ...] = (
        lambda context: enum_mismatch(context),
        lambda context: invalid_range(context),
        lambda context: flow_step_not_declared(context),
        lambda context: unreachable_state(context),
        lambda context: default_out_of_range(context),
        lambda context: default_enum_mismatch(context),
        lambda context: orphan_state(context),
        lambda context: type_constraint_mismatch(context),
    )

    def validate(self, context: ValidationContext) -> list[Finding]:
        findings: list[Finding] = []
        for rule in self.rules:
            findings.extend(rule(context))
        return findings


def enum_mismatch(context: ValidationContext) -> list[Finding]:
    fields = _endpoint_request_fields(context.data)
    findings: list[Finding] = []

    for example_index, example in enumerate(_examples(context.data)):
        request = example.get("request", {})
        if not isinstance(request, dict):
            continue
        for field_name, value in request.items():
            field_contract = fields.get(field_name)
            if not isinstance(field_contract, dict):
                continue
            enum_values = field_contract.get("enum")
            if isinstance(enum_values, list) and enum_values and value not in enum_values:
                findings.append(
                    build_finding(
                        code="enum_mismatch",
                        path=f"examples[{example_index}].request.{field_name}",
                        message="Example value is outside the field enum declared in the contract.",
                        evidence=f"{field_name}={value}",
                        suggestion=f"Use one of {enum_values} or update contracts.endpoint.request.fields.{field_name}.enum.",
                    )
                )

    return findings


def invalid_range(context: ValidationContext) -> list[Finding]:
    findings: list[Finding] = []

    for field_name, field_contract in _endpoint_request_fields(context.data).items():
        if not isinstance(field_contract, dict):
            continue
        minimum = _number_or_none(field_contract.get("minimum"))
        maximum = _number_or_none(field_contract.get("maximum"))
        if minimum is not None and maximum is not None and minimum > maximum:
            findings.append(
                build_finding(
                    code="invalid_range",
                    path=f"contracts.endpoint.request.fields.{field_name}",
                    message="Field declares an impossible numeric range.",
                    evidence=f"minimum={minimum}, maximum={maximum}",
                    suggestion="Make minimum less than or equal to maximum.",
                )
            )

    return findings


def flow_step_not_declared(context: ValidationContext) -> list[Finding]:
    declared_steps = set(_string_list(_contract(context.data, "workflow").get("steps")))
    if not declared_steps:
        return []

    findings: list[Finding] = []
    for flow_index, flow in enumerate(_flows(context.data)):
        for step_index, step in enumerate(_string_list(flow.get("steps"))):
            if step not in declared_steps:
                findings.append(
                    build_finding(
                        code="flow_step_not_declared",
                        path=f"flows[{flow_index}].steps[{step_index}]",
                        message="Flow references a step that is not declared in contracts.workflow.steps.",
                        evidence=step,
                        suggestion="Declare the step under contracts.workflow.steps or remove it from the flow.",
                    )
                )

    return findings


def unreachable_state(context: ValidationContext) -> list[Finding]:
    workflow = _contract(context.data, "workflow")
    states = set(_string_list(workflow.get("states")))
    if not states:
        return []

    findings: list[Finding] = []
    for index, transition in enumerate(_transitions(workflow)):
        for key in ("from", "to"):
            state = transition.get(key)
            if isinstance(state, str) and state not in states:
                findings.append(
                    build_finding(
                        code="unreachable_state",
                        path=f"contracts.workflow.transitions[{index}].{key}",
                        message="Workflow transition references a state not declared in contracts.workflow.states.",
                        evidence=state,
                        suggestion="Declare the state under contracts.workflow.states or adjust the transition.",
                    )
                )

    return findings


def default_out_of_range(context: ValidationContext) -> list[Finding]:
    findings: list[Finding] = []
    for field_name, field_contract in _endpoint_request_fields(context.data).items():
        if not isinstance(field_contract, dict):
            continue
        default = _number_or_none(field_contract.get("default"))
        if default is None:
            continue
        minimum = _number_or_none(field_contract.get("minimum"))
        maximum = _number_or_none(field_contract.get("maximum"))
        if minimum is not None and default < minimum:
            findings.append(
                build_finding(
                    code="default_out_of_range",
                    path=f"contracts.endpoint.request.fields.{field_name}.default",
                    message="Field default value is below the declared minimum.",
                    evidence=f"default={default}, minimum={minimum}",
                    suggestion=f"Set default to {minimum} or higher, or adjust the minimum.",
                )
            )
        elif maximum is not None and default > maximum:
            findings.append(
                build_finding(
                    code="default_out_of_range",
                    path=f"contracts.endpoint.request.fields.{field_name}.default",
                    message="Field default value exceeds the declared maximum.",
                    evidence=f"default={default}, maximum={maximum}",
                    suggestion=f"Set default to {maximum} or lower, or adjust the maximum.",
                )
            )
    return findings


def default_enum_mismatch(context: ValidationContext) -> list[Finding]:
    findings: list[Finding] = []
    for field_name, field_contract in _endpoint_request_fields(context.data).items():
        if not isinstance(field_contract, dict):
            continue
        default = field_contract.get("default")
        if default is None:
            continue
        enum_values = field_contract.get("enum")
        if isinstance(enum_values, list) and enum_values and default not in enum_values:
            findings.append(
                build_finding(
                    code="default_enum_mismatch",
                    path=f"contracts.endpoint.request.fields.{field_name}.default",
                    message="Field default value is not in the declared enum.",
                    evidence=f"default={default!r}, enum={enum_values}",
                    suggestion=f"Use one of {enum_values} as the default, or update the enum.",
                )
            )
    return findings


def orphan_state(context: ValidationContext) -> list[Finding]:
    workflow = _contract(context.data, "workflow")
    states = set(_string_list(workflow.get("states")))
    transitions = _transitions(workflow)
    if not states or not transitions:
        return []

    referenced: set[str] = set()
    for transition in transitions:
        for key in ("from", "to"):
            state = transition.get(key)
            if isinstance(state, str):
                referenced.add(state)

    findings: list[Finding] = []
    for state in sorted(states - referenced):
        findings.append(
            build_finding(
                code="orphan_state",
                path="contracts.workflow.states",
                message=f"State '{state}' is declared but does not appear in any transition.",
                evidence=state,
                suggestion="Add at least one transition with this state as 'from' or 'to', or remove it from states.",
            )
        )
    return findings


def type_constraint_mismatch(context: ValidationContext) -> list[Finding]:
    findings: list[Finding] = []
    numeric_constraints = ("minimum", "maximum")
    string_constraints = ("min_length", "max_length")

    for field_name, field_contract in _endpoint_request_fields(context.data).items():
        if not isinstance(field_contract, dict):
            continue
        field_type = field_contract.get("type")
        if not isinstance(field_type, str):
            continue

        if field_type == "string":
            for constraint in numeric_constraints:
                if constraint in field_contract:
                    findings.append(
                        build_finding(
                            code="type_constraint_mismatch",
                            path=f"contracts.endpoint.request.fields.{field_name}.{constraint}",
                            message=f"String field uses numeric constraint '{constraint}'.",
                            evidence=f"type=string, {constraint}={field_contract[constraint]}",
                            suggestion=f"Use 'min_length' or 'max_length' for string fields instead of '{constraint}'.",
                        )
                    )
        elif field_type in ("integer", "number"):
            for constraint in string_constraints:
                if constraint in field_contract:
                    findings.append(
                        build_finding(
                            code="type_constraint_mismatch",
                            path=f"contracts.endpoint.request.fields.{field_name}.{constraint}",
                            message=f"Numeric field uses string constraint '{constraint}'.",
                            evidence=f"type={field_type}, {constraint}={field_contract[constraint]}",
                            suggestion=f"Use 'minimum' or 'maximum' for numeric fields instead of '{constraint}'.",
                        )
                    )
    return findings


def _endpoint_request_fields(data: dict[str, Any]) -> dict[str, Any]:
    fields = data.get("contracts", {}).get("endpoint", {}).get("request", {}).get("fields", {})
    return fields if isinstance(fields, dict) else {}


def _examples(data: dict[str, Any]) -> list[dict[str, Any]]:
    examples = data.get("examples", [])
    if not isinstance(examples, list):
        return []
    return [example for example in examples if isinstance(example, dict)]


def _flows(data: dict[str, Any]) -> list[dict[str, Any]]:
    flows = data.get("flows", [])
    if not isinstance(flows, list):
        return []
    return [flow for flow in flows if isinstance(flow, dict)]


def _contract(data: dict[str, Any], name: str) -> dict[str, Any]:
    contracts = data.get("contracts", {})
    if not isinstance(contracts, dict):
        return {}
    contract = contracts.get(name, {})
    return contract if isinstance(contract, dict) else {}


def _transitions(workflow: dict[str, Any]) -> list[dict[str, Any]]:
    transitions = workflow.get("transitions", [])
    if not isinstance(transitions, list):
        return []
    return [transition for transition in transitions if isinstance(transition, dict)]


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _number_or_none(value: object) -> int | float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return value
    return None
