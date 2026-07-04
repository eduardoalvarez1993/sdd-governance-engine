import json

from sdd_governance_engine.models.report import ValidationReport


def render_json(report: ValidationReport) -> str:
    return json.dumps(report.to_dict(), indent=2, ensure_ascii=False)

