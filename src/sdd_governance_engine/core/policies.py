from copy import deepcopy
from typing import Any

from sdd_governance_engine.rules import get_rules_for_profile


BASE_REQUIRED_SECTIONS = [
    "id",
    "title",
    "version",
    "spec_type",
    "validation_profile",
    "owner",
    "status",
    "summary",
    "scope",
    "requirements",
]


PROFILE_POLICIES: dict[str, dict[str, Any]] = {
    "lightweight": {
        "thresholds": {"quality_score": 60, "confidence_score": 60},
        "required_sections": BASE_REQUIRED_SECTIONS,
        "blocking_rules": [
            "missing_required_field",
            "invalid_spec_type",
            "invalid_validation_profile",
            "placeholder_detected",
        ],
    },
    "standard": {
        "thresholds": {"quality_score": 75, "confidence_score": 75},
        "required_sections": BASE_REQUIRED_SECTIONS
        + ["contracts", "dependencies", "edge_cases", "examples", "gate_policy"],
        "blocking_rules": [
            "missing_required_field",
            "placeholder_detected",
            "generic_example_detected",
            "missing_dependency",
            "deterministic_failure",
            "ambiguous_error_handling",
            "type_constraint_mismatch",
        ],
    },
    "strict": {
        "thresholds": {"quality_score": 85, "confidence_score": 85},
        "required_sections": BASE_REQUIRED_SECTIONS
        + [
            "contracts",
            "dependencies",
            "edge_cases",
            "examples",
            "gate_policy",
            "nfrs",
            "flows",
            "traceability",
        ],
        "blocking_rules": [
            "missing_required_field",
            "placeholder_detected",
            "missing_dependency",
            "deterministic_failure",
            "ambiguous_error_handling",
            "semantic_conflict",
            "enum_mismatch",
            "invalid_range",
            "unreachable_state",
            "failed_cross_validation",
            "default_out_of_range",
            "default_enum_mismatch",
            "orphan_state",
        ],
    },
    "enterprise": {
        "thresholds": {"quality_score": 90, "confidence_score": 90},
        "required_sections": BASE_REQUIRED_SECTIONS
        + [
            "contracts",
            "dependencies",
            "edge_cases",
            "examples",
            "gate_policy",
            "nfrs",
            "flows",
            "traceability",
            "versioning",
            "auditability",
            "observability",
            "rollback",
            "compliance",
        ],
        "blocking_rules": [
            "missing_required_field",
            "placeholder_detected",
            "missing_dependency",
            "deterministic_failure",
            "ambiguous_error_handling",
            "semantic_conflict",
            "failed_cross_validation",
            "breaking_change_undeclared",
            "rollback_missing",
            "coverage_gap",
        ],
    },
}


def get_policy(profile: str) -> dict[str, Any]:
    resolved_profile = profile if profile in PROFILE_POLICIES else "standard"
    policy = deepcopy(PROFILE_POLICIES[resolved_profile])
    policy["enabled_rules"] = sorted(get_rules_for_profile(resolved_profile))
    return policy


def is_rule_enabled(policy: dict[str, Any], rule_code: str) -> bool:
    enabled_rules = policy.get("enabled_rules")
    if enabled_rules is None:
        return True
    return rule_code in set(enabled_rules)
