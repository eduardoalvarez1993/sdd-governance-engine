from copy import deepcopy

from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.validators.cross_validation import (
    example_field_not_declared,
    example_status_code_not_declared,
    required_field_not_declared,
    traceability_unknown_requirement,
    unknown_blocking_rule,
    unapproved_dependency,
)


def _context(data: dict) -> ValidationContext:
    return ValidationContext(
        data=data,
        source_path="inline",
        profile="strict",
        spec_type="api",
    )


def _base_spec() -> dict:
    return {
        "requirements": [{"id": "RQ-001", "description": "Do the thing.", "priority": "must"}],
        "contracts": {
            "endpoint": {
                "request": {
                    "required_fields": ["customer_id"],
                    "fields": {"customer_id": {"type": "string"}},
                },
                "responses": {"201": {"description": "Created."}},
            }
        },
        "dependencies": [{"name": "gateway", "status": "approved"}],
        "examples": [
            {
                "request": {"customer_id": "CUS-1"},
                "expected_status_code": 201,
            }
        ],
        "traceability": {"RQ-001": {"implemented_by": ["contracts.endpoint"]}},
        "gate_policy": {"blocking": ["placeholder_detected"]},
    }


def test_required_field_not_declared_positive_and_negative() -> None:
    clean = _base_spec()
    assert required_field_not_declared(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["request"]["required_fields"].append("amount")
    findings = required_field_not_declared(_context(invalid))

    assert findings[0].code == "required_field_not_declared"


def test_example_field_not_declared_positive_and_negative() -> None:
    clean = _base_spec()
    assert example_field_not_declared(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["examples"][0]["request"]["ghost_field"] = "x"
    findings = example_field_not_declared(_context(invalid))

    assert findings[0].code == "example_field_not_declared"


def test_example_status_code_not_declared_positive_and_negative() -> None:
    clean = _base_spec()
    assert example_status_code_not_declared(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["examples"][0]["expected_status_code"] = 202
    findings = example_status_code_not_declared(_context(invalid))

    assert findings[0].code == "example_status_code_not_declared"


def test_traceability_unknown_requirement_positive_and_negative() -> None:
    clean = _base_spec()
    assert traceability_unknown_requirement(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["traceability"]["RQ-404"] = {"implemented_by": ["contracts.endpoint"]}
    findings = traceability_unknown_requirement(_context(invalid))

    assert findings[0].code == "traceability_unknown_requirement"


def test_unapproved_dependency_positive_and_negative() -> None:
    clean = _base_spec()
    assert unapproved_dependency(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["dependencies"][0]["status"] = "pending"
    findings = unapproved_dependency(_context(invalid))

    assert findings[0].code == "unapproved_dependency"


def test_unknown_blocking_rule_positive_and_negative() -> None:
    clean = _base_spec()
    assert unknown_blocking_rule(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["gate_policy"]["blocking"].append("rule_that_does_not_exist")
    findings = unknown_blocking_rule(_context(invalid))

    assert findings[0].code == "unknown_blocking_rule"

