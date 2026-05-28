from copy import deepcopy

from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.validators.semantic_validator import (
    default_enum_mismatch,
    default_out_of_range,
    enum_mismatch,
    flow_step_not_declared,
    invalid_range,
    orphan_state,
    type_constraint_mismatch,
    unreachable_state,
)


def _context(data: dict, spec_type: str = "api") -> ValidationContext:
    return ValidationContext(
        data=data,
        source_path="inline",
        profile="strict",
        spec_type=spec_type,
    )


def _api_spec() -> dict:
    return {
        "spec_type": "api",
        "contracts": {
            "endpoint": {
                "request": {
                    "fields": {
                        "currency": {"type": "string", "enum": ["BRL"]},
                        "amount": {"type": "integer", "minimum": 1, "maximum": 1000},
                    }
                }
            }
        },
        "examples": [{"request": {"currency": "BRL", "amount": 100}}],
    }


def _workflow_spec() -> dict:
    return {
        "spec_type": "workflow",
        "contracts": {
            "workflow": {
                "steps": ["receive", "approve"],
                "states": ["pending", "approved"],
                "transitions": [{"from": "pending", "to": "approved"}],
            }
        },
        "flows": [{"steps": ["receive", "approve"]}],
    }


def test_enum_mismatch_positive_and_negative() -> None:
    clean = _api_spec()
    assert enum_mismatch(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["examples"][0]["request"]["currency"] = "USD"
    findings = enum_mismatch(_context(invalid))

    assert findings[0].code == "enum_mismatch"
    assert findings[0].path == "examples[0].request.currency"


def test_invalid_range_positive_and_negative() -> None:
    clean = _api_spec()
    assert invalid_range(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["request"]["fields"]["amount"]["minimum"] = 100
    invalid["contracts"]["endpoint"]["request"]["fields"]["amount"]["maximum"] = 10
    findings = invalid_range(_context(invalid))

    assert findings[0].code == "invalid_range"
    assert findings[0].path == "contracts.endpoint.request.fields.amount"


def test_flow_step_not_declared_positive_and_negative() -> None:
    clean = _workflow_spec()
    assert flow_step_not_declared(_context(clean, spec_type="workflow")) == []

    invalid = deepcopy(clean)
    invalid["flows"][0]["steps"].append("archive")
    findings = flow_step_not_declared(_context(invalid, spec_type="workflow"))

    assert findings[0].code == "flow_step_not_declared"
    assert findings[0].path == "flows[0].steps[2]"


def test_unreachable_state_positive_and_negative() -> None:
    clean = _workflow_spec()
    assert unreachable_state(_context(clean, spec_type="workflow")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["workflow"]["transitions"][0]["to"] = "archived"
    findings = unreachable_state(_context(invalid, spec_type="workflow"))

    assert findings[0].code == "unreachable_state"
    assert findings[0].path == "contracts.workflow.transitions[0].to"


def test_default_out_of_range_positive_and_negative() -> None:
    clean = _api_spec()
    assert default_out_of_range(_context(clean)) == []

    below = deepcopy(clean)
    below["contracts"]["endpoint"]["request"]["fields"]["amount"]["default"] = 0
    findings = default_out_of_range(_context(below))
    assert findings[0].code == "default_out_of_range"
    assert findings[0].path == "contracts.endpoint.request.fields.amount.default"
    assert "minimum" in findings[0].evidence

    above = deepcopy(clean)
    above["contracts"]["endpoint"]["request"]["fields"]["amount"]["default"] = 9999
    findings = default_out_of_range(_context(above))
    assert findings[0].code == "default_out_of_range"
    assert "maximum" in findings[0].evidence


def test_default_enum_mismatch_positive_and_negative() -> None:
    clean = _api_spec()
    assert default_enum_mismatch(_context(clean)) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["endpoint"]["request"]["fields"]["currency"]["default"] = "USD"
    findings = default_enum_mismatch(_context(invalid))

    assert findings[0].code == "default_enum_mismatch"
    assert findings[0].path == "contracts.endpoint.request.fields.currency.default"
    assert "USD" in findings[0].evidence


def test_orphan_state_positive_and_negative() -> None:
    clean = _workflow_spec()
    assert orphan_state(_context(clean, spec_type="workflow")) == []

    invalid = deepcopy(clean)
    invalid["contracts"]["workflow"]["states"].append("archived")
    findings = orphan_state(_context(invalid, spec_type="workflow"))

    assert findings[0].code == "orphan_state"
    assert findings[0].path == "contracts.workflow.states"
    assert findings[0].evidence == "archived"


def test_type_constraint_mismatch_positive_and_negative() -> None:
    clean = _api_spec()
    assert type_constraint_mismatch(_context(clean)) == []

    string_with_numeric = deepcopy(clean)
    string_with_numeric["contracts"]["endpoint"]["request"]["fields"]["currency"]["minimum"] = 1
    findings = type_constraint_mismatch(_context(string_with_numeric))
    assert findings[0].code == "type_constraint_mismatch"
    assert "currency" in findings[0].path
    assert "minimum" in findings[0].path

    integer_with_string = deepcopy(clean)
    integer_with_string["contracts"]["endpoint"]["request"]["fields"]["amount"]["min_length"] = 1
    findings = type_constraint_mismatch(_context(integer_with_string))
    assert findings[0].code == "type_constraint_mismatch"
    assert "amount" in findings[0].path
    assert "min_length" in findings[0].path
