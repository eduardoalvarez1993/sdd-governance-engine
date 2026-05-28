from collections.abc import Callable
from typing import Any

from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.rules import KNOWN_RULE_CODES, build_finding
from sdd_governance_engine.validators.base import Validator


RuleFn = Callable[[ValidationContext], list[Finding]]


class CrossValidation(Validator):
    rules: tuple[RuleFn, ...] = (
        lambda context: required_field_not_declared(context),
        lambda context: example_field_not_declared(context),
        lambda context: example_status_code_not_declared(context),
        lambda context: traceability_unknown_requirement(context),
        lambda context: unapproved_dependency(context),
        lambda context: unknown_blocking_rule(context),
    )

    def validate(self, context: ValidationContext) -> list[Finding]:
        findings: list[Finding] = []
        for rule in self.rules:
            findings.extend(rule(context))
        return findings


def required_field_not_declared(context: ValidationContext) -> list[Finding]:
    request = _endpoint_request(context.data)
    required_fields = request.get("required_fields", [])
    declared_fields = set(_request_fields(context.data))
    findings: list[Finding] = []

    if not isinstance(required_fields, list):
        return findings

    for index, field in enumerate(required_fields):
        if field not in declared_fields:
            findings.append(
                build_finding(
                    code="required_field_not_declared",
                    path=f"contracts.endpoint.request.required_fields[{index}]",
                    message="Required field is not declared in request fields.",
                    evidence=str(field),
                    suggestion="Declare the field under contracts.endpoint.request.fields or remove it from required_fields.",
                )
            )

    return findings


def example_field_not_declared(context: ValidationContext) -> list[Finding]:
    declared_fields = set(_request_fields(context.data))
    findings: list[Finding] = []

    for example_index, example in enumerate(_examples(context.data)):
        request = example.get("request", {})
        if not isinstance(request, dict):
            continue
        for field in request:
            if field not in declared_fields:
                findings.append(
                    build_finding(
                        code="example_field_not_declared",
                        path=f"examples[{example_index}].request.{field}",
                        message="Example uses a request field not declared in the contract.",
                        evidence=str(field),
                        suggestion="Add the field to contracts.endpoint.request.fields or remove it from the example.",
                    )
                )

    return findings


def example_status_code_not_declared(context: ValidationContext) -> list[Finding]:
    responses = _responses(context.data)
    response_codes = {str(code) for code in responses}
    findings: list[Finding] = []

    for example_index, example in enumerate(_examples(context.data)):
        if "expected_status_code" not in example:
            continue
        status_code = str(example["expected_status_code"])
        if status_code not in response_codes:
            findings.append(
                build_finding(
                    code="example_status_code_not_declared",
                    path=f"examples[{example_index}].expected_status_code",
                    message="Example expects a status code not declared in responses.",
                    evidence=status_code,
                    suggestion="Declare the status code under contracts.endpoint.responses or adjust the example.",
                )
            )

    return findings


def traceability_unknown_requirement(context: ValidationContext) -> list[Finding]:
    known_requirements = {
        requirement.get("id")
        for requirement in context.data.get("requirements", [])
        if isinstance(requirement, dict)
    }
    traceability = context.data.get("traceability", {})
    findings: list[Finding] = []

    if not isinstance(traceability, dict):
        return findings

    for requirement_id in traceability:
        if requirement_id not in known_requirements:
            findings.append(
                build_finding(
                    code="traceability_unknown_requirement",
                    path=f"traceability.{requirement_id}",
                    message="Traceability references a requirement that does not exist.",
                    evidence=str(requirement_id),
                    suggestion="Add the requirement to requirements or remove the traceability entry.",
                )
            )

    return findings


def unapproved_dependency(context: ValidationContext) -> list[Finding]:
    findings: list[Finding] = []

    for index, dependency in enumerate(context.data.get("dependencies", [])):
        if not isinstance(dependency, dict):
            continue
        status = str(dependency.get("status", "")).lower()
        if status != "approved":
            findings.append(
                build_finding(
                    code="unapproved_dependency",
                    path=f"dependencies[{index}].status",
                    message="Dependency used without approved status.",
                    evidence=f"{dependency.get('name', '<unnamed>')} status={dependency.get('status')}",
                    suggestion="Set dependency status to approved only after governance approval, or remove the dependency.",
                )
            )

    return findings


def unknown_blocking_rule(context: ValidationContext) -> list[Finding]:
    blocking_rules = context.data.get("gate_policy", {}).get("blocking", [])
    findings: list[Finding] = []

    if not isinstance(blocking_rules, list):
        return findings

    for index, rule_code in enumerate(blocking_rules):
        if rule_code not in KNOWN_RULE_CODES:
            findings.append(
                build_finding(
                    code="unknown_blocking_rule",
                    path=f"gate_policy.blocking[{index}]",
                    message="Gate policy references an unknown rule code.",
                    evidence=str(rule_code),
                    suggestion="Use a known rule code or add the rule to the engine catalog.",
                )
            )

    return findings


def _endpoint_request(data: dict[str, Any]) -> dict[str, Any]:
    request = data.get("contracts", {}).get("endpoint", {}).get("request", {})
    return request if isinstance(request, dict) else {}


def _request_fields(data: dict[str, Any]) -> dict[str, Any]:
    fields = _endpoint_request(data).get("fields", {})
    return fields if isinstance(fields, dict) else {}


def _responses(data: dict[str, Any]) -> dict[str, Any]:
    responses = data.get("contracts", {}).get("endpoint", {}).get("responses", {})
    return responses if isinstance(responses, dict) else {}


def _examples(data: dict[str, Any]) -> list[dict[str, Any]]:
    examples = data.get("examples", [])
    if not isinstance(examples, list):
        return []
    return [example for example in examples if isinstance(example, dict)]
