from pathlib import Path

from sdd_governance_engine.core.policies import get_policy, is_rule_enabled
from sdd_governance_engine.governance.gate_policy import evaluate_gate
from sdd_governance_engine.models.report import ValidationReport
from sdd_governance_engine.models.spec import ValidationContext
from sdd_governance_engine.parser.yaml_parser import parse_spec
from sdd_governance_engine.reports.json_report import render_json
from sdd_governance_engine.reports.markdown_report import render_markdown
from sdd_governance_engine.reports.sarif_report import render_sarif
from sdd_governance_engine.scoring.codegen_readiness import calculate_codegen_readiness
from sdd_governance_engine.scoring.quality_score import calculate_confidence, calculate_quality_score
from sdd_governance_engine.validators.ambiguity_validator import AmbiguityValidator
from sdd_governance_engine.validators.cross_validation import CrossValidation
from sdd_governance_engine.validators.placeholder_validator import PlaceholderValidator
from sdd_governance_engine.validators.semantic_validator import SemanticValidator
from sdd_governance_engine.validators.spec_type_validator import SpecTypeValidator
from sdd_governance_engine.validators.structure_validator import StructureValidator


def validate_spec(path: str, profile_override: str | None = None) -> ValidationReport:
    data = parse_spec(path)
    profile = profile_override or str(data.get("validation_profile", "standard"))
    policy = get_policy(profile)
    context = ValidationContext(
        data=data,
        source_path=str(Path(path)),
        profile=profile,
        spec_type=str(data.get("spec_type", "")),
        policy=policy,
    )

    validators = [
        StructureValidator(),
        PlaceholderValidator(),
        AmbiguityValidator(),
        SpecTypeValidator(),
        CrossValidation(),
        SemanticValidator(),
    ]

    findings = []
    for validator in validators:
        findings.extend(
            finding
            for finding in validator.validate(context)
            if is_rule_enabled(policy, finding.code)
        )

    quality = calculate_quality_score(findings)
    confidence = calculate_confidence(findings)
    gate = evaluate_gate(findings, quality.quality_score, confidence, policy)
    codegen_readiness = calculate_codegen_readiness(findings)

    return ValidationReport(
        spec_id=context.spec_id,
        spec_title=context.spec_title,
        profile=context.profile,
        gate=gate,
        quality=quality,
        confidence=confidence,
        findings=findings,
        codegen_readiness=codegen_readiness,
        source_path=context.source_path,
    )


def render_report(report: ValidationReport, output_format: str) -> str:
    if output_format == "json":
        return render_json(report)
    if output_format == "sarif":
        return render_sarif(report)
    return render_markdown(report)



