import json

from sdd_governance_engine.models.finding import Severity
from sdd_governance_engine.models.report import ValidationReport
from sdd_governance_engine.rules import RULE_CATALOG


def render_sarif(report: ValidationReport) -> str:
    return json.dumps(_build_sarif(report), indent=2, ensure_ascii=False)


def _build_sarif(report: ValidationReport) -> dict:
    rules = [_rule_to_sarif_rule(code) for code in sorted({finding.code for finding in report.findings})]
    results = [_finding_to_result(report, finding) for finding in report.findings]

    return {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "sdd-governance-engine",
                        "informationUri": "https://github.com/sdd-governance-engine",
                        "rules": rules,
                    }
                },
                "results": results,
                "properties": {
                    "spec_id": report.spec_id,
                    "spec_title": report.spec_title,
                    "profile": report.profile,
                    "gate": report.gate.value,
                    "quality_score": report.quality_score,
                },
            }
        ],
    }


def _rule_to_sarif_rule(code: str) -> dict:
    metadata = RULE_CATALOG.get(code)
    if metadata is None:
        return {
            "id": code,
            "name": code,
            "shortDescription": {"text": code},
        }

    return {
        "id": metadata.code,
        "name": metadata.code,
        "shortDescription": {"text": metadata.description},
        "fullDescription": {"text": metadata.rationale},
        "properties": {
            "default_severity": metadata.default_severity.value,
            "default_impact": metadata.default_impact.value,
            "default_blocking": metadata.default_blocking,
            "score_area": metadata.score_area,
            "spec_type": metadata.spec_type,
            "minimum_profile": metadata.minimum_profile,
        },
    }


def _finding_to_result(report: ValidationReport, finding) -> dict:
    result = {
        "ruleId": finding.code,
        "level": _severity_to_level(finding.severity),
        "message": {"text": finding.message},
        "locations": [
            {
                "physicalLocation": {
                    "artifactLocation": {"uri": report.source_path},
                    "region": {"startLine": 1},
                },
                "logicalLocations": [{"name": finding.path or "$"}],
            }
        ],
        "properties": {
            "severity": finding.severity.value,
            "impact": finding.impact.value,
            "blocking": finding.blocking,
            "path": finding.path,
            "evidence": finding.evidence,
            "suggestion": finding.suggestion,
        },
    }

    if finding.suggestion:
        result["fixes"] = [
            {
                "description": {"text": finding.suggestion},
                "artifactChanges": [],
            }
        ]

    return result


def _severity_to_level(severity: Severity) -> str:
    if severity == Severity.CRITICAL:
        return "error"
    if severity == Severity.HIGH:
        return "error"
    if severity == Severity.MEDIUM:
        return "warning"
    return "note"
