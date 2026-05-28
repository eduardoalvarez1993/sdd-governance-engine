from sdd_governance_engine.core.policies import get_policy
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.validators.structure_validator import StructureValidator


def test_structure_validator_requires_profile_fields() -> None:
    context = ValidationContext(
        data={"id": "SDD-1", "validation_profile": "standard", "spec_type": "api"},
        source_path="inline",
        profile="standard",
        spec_type="api",
        policy=get_policy("standard"),
    )

    findings = StructureValidator().validate(context)

    assert any(finding.code == "missing_required_field" for finding in findings)
    assert any(finding.path == "title" for finding in findings)

