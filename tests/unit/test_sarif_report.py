import json
from pathlib import Path

from sdd_governance_engine.core.runner import render_report, validate_spec


EXAMPLES_DIR = Path(__file__).parents[2] / "examples"


def test_sarif_report_contains_rules_results_and_spec_properties() -> None:
    report = validate_spec(str(EXAMPLES_DIR / "invalid-api-structure.sdd.json"))

    payload = json.loads(render_report(report, "sarif"))
    run = payload["runs"][0]
    result = run["results"][0]

    assert payload["version"] == "2.1.0"
    assert run["tool"]["driver"]["name"] == "sdd-governance-engine"
    assert run["tool"]["driver"]["rules"]
    assert run["properties"]["spec_id"] == "SDD-INVALID-API-STRUCTURE"
    assert result["ruleId"]
    assert result["locations"][0]["physicalLocation"]["artifactLocation"]["uri"].endswith(
        "invalid-api-structure.sdd.json"
    )
    assert "suggestion" in result["properties"]


def test_sarif_report_for_clean_spec_has_empty_results() -> None:
    report = validate_spec(str(EXAMPLES_DIR / "payment-api.sdd.yaml"))

    payload = json.loads(render_report(report, "sarif"))
    run = payload["runs"][0]

    assert run["results"] == []
    assert run["tool"]["driver"]["rules"] == []
