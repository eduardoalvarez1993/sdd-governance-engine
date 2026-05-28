from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.validators.ambiguity_validator import AmbiguityValidator


def test_ambiguity_validator_detects_vague_terms() -> None:
    context = ValidationContext(
        data={"summary": "O endpoint deve responder rapidamente quando possivel."},
        source_path="inline",
        profile="strict",
        spec_type="api",
    )

    findings = AmbiguityValidator().validate(context)

    assert len(findings) == 2
    assert all(finding.code == "ambiguous_term" for finding in findings)

