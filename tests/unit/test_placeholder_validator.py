from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.validators.placeholder_validator import PlaceholderValidator


def test_placeholder_validator_blocks_todo() -> None:
    context = ValidationContext(
        data={"summary": "TODO define behavior"},
        source_path="inline",
        profile="standard",
        spec_type="api",
    )
    findings = PlaceholderValidator().validate(context)

    assert findings
    assert findings[0].code == "placeholder_detected"
    assert findings[0].blocking is True

