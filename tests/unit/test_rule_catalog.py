from pathlib import Path

from sdd_governance_engine.core.policies import PROFILE_POLICIES, get_policy
from sdd_governance_engine.models.finding import Impact, Severity
from sdd_governance_engine.rules import (
    KNOWN_RULE_CODES,
    RULE_CATALOG,
    VALIDATION_PROFILES,
    build_finding,
    explain_rule,
    get_rules_for_profile,
)
from sdd_governance_engine.scoring.quality_score import calculate_quality_score


def test_known_rule_codes_are_derived_from_catalog() -> None:
    assert KNOWN_RULE_CODES == set(RULE_CATALOG)


def test_build_finding_uses_catalog_defaults() -> None:
    finding = build_finding(
        "missing_api_endpoint_method",
        message="API spec must declare the endpoint HTTP method.",
    )

    assert finding.severity == Severity.HIGH
    assert finding.impact == Impact.HIGH
    assert finding.blocking is True


def test_scoring_uses_catalog_score_area() -> None:
    finding = build_finding("traceability_unknown_requirement", message="Unknown requirement.")

    score = calculate_quality_score([finding])

    assert score.breakdown["governance"] < 20
    assert score.breakdown["consistency"] == 25


def test_rule_catalog_metadata_is_formalized() -> None:
    for code, metadata in RULE_CATALOG.items():
        assert metadata.code == code
        assert metadata.minimum_profile in VALIDATION_PROFILES
        assert metadata.rationale
        assert metadata.repair_examples


def test_rules_for_profile_respects_minimum_profile_order() -> None:
    lightweight_rules = get_rules_for_profile("lightweight")
    strict_rules = get_rules_for_profile("strict")

    assert "missing_required_field" in lightweight_rules
    assert "missing_api_endpoint_method" not in lightweight_rules
    assert "missing_api_endpoint_method" in strict_rules
    assert "rollback_missing" not in strict_rules


def test_profile_policies_reference_known_catalog_rules() -> None:
    for policy in PROFILE_POLICIES.values():
        assert set(policy["blocking_rules"]) <= KNOWN_RULE_CODES


def test_profile_policies_enable_rules_from_catalog_profile_order() -> None:
    for profile in VALIDATION_PROFILES:
        policy = get_policy(profile)
        assert set(policy["enabled_rules"]) == set(get_rules_for_profile(profile))


def test_profile_blocking_rules_are_enabled_for_that_profile() -> None:
    for profile in VALIDATION_PROFILES:
        policy = get_policy(profile)
        assert set(policy["blocking_rules"]) <= set(policy["enabled_rules"])


def test_rule_catalog_docs_include_all_spec_type_rules() -> None:
    docs_path = Path(__file__).parents[2] / "docs" / "rule-catalog.md"
    docs = docs_path.read_text(encoding="utf-8")
    spec_type_rule_codes = {
        code
        for code, metadata in RULE_CATALOG.items()
        if metadata.spec_type is not None
    }

    for code in spec_type_rule_codes:
        assert f"`{code}`" in docs


def test_explain_rule_uses_catalog_metadata() -> None:
    explanation = explain_rule("missing_api_endpoint_method")

    assert "# missing_api_endpoint_method" in explanation
    assert "minimum_profile" in explanation
    assert "Repair examples" in explanation
