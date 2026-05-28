from sdd_governance_engine.models.finding import Finding
from sdd_governance_engine.models.spec import SpecType, ValidationContext, ValidationProfile
from sdd_governance_engine.rules import build_finding
from sdd_governance_engine.validators.base import Validator


class StructureValidator(Validator):
    def validate(self, context: ValidationContext) -> list[Finding]:
        findings: list[Finding] = []
        data = context.data

        for field in context.policy.get("required_sections", []):
            if _is_empty(data.get(field)):
                findings.append(
                    build_finding(
                        code="missing_required_field",
                        path=field,
                        message=f"Required field is missing or empty: {field}",
                        suggestion=f"Add a concrete value for `{field}`.",
                    )
                )

        if data.get("validation_profile") not in {profile.value for profile in ValidationProfile}:
            findings.append(
                build_finding(
                    code="invalid_validation_profile",
                    path="validation_profile",
                    message="Validation profile is not supported.",
                    evidence=str(data.get("validation_profile")),
                    suggestion="Use one of: lightweight, standard, strict, enterprise.",
                )
            )

        if data.get("spec_type") not in {spec_type.value for spec_type in SpecType}:
            findings.append(
                build_finding(
                    code="invalid_spec_type",
                    path="spec_type",
                    message="Spec type is not supported.",
                    evidence=str(data.get("spec_type")),
                    suggestion="Use one of: api, event, infra, batch, ui, workflow, migration, integration.",
                )
            )

        requirements = data.get("requirements")
        if isinstance(requirements, list):
            for index, requirement in enumerate(requirements):
                if not isinstance(requirement, dict):
                    findings.append(_invalid_requirement(index, "Requirement must be an object."))
                    continue
                for required_key in ("id", "description", "priority"):
                    if _is_empty(requirement.get(required_key)):
                        findings.append(
                            _invalid_requirement(
                                index,
                                f"Requirement is missing `{required_key}`.",
                                path=f"requirements[{index}].{required_key}",
                            )
                        )

        return findings


def _is_empty(value: object) -> bool:
    return value is None or value == "" or value == [] or value == {}


def _invalid_requirement(index: int, message: str, path: str | None = None) -> Finding:
    return build_finding(
        code="invalid_requirement",
        path=path or f"requirements[{index}]",
        message=message,
        suggestion="Each requirement must declare id, description and priority.",
    )
