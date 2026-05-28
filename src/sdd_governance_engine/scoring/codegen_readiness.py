"""Codegen readiness scoring — how ready a spec is for AI code generation."""
from sdd_governance_engine.models.finding import Severity
from sdd_governance_engine.models.score import CodegenReadinessScore, ScorePenalty


# Findings that fully block codegen (ambiguity, contradictions, missing skeleton)
_CRITICAL_CODES = {
    "placeholder_detected",
    "ambiguous_error_handling",
    "deterministic_failure",
    "semantic_conflict",
    "circular_dependency",
}

# Findings that degrade codegen quality but don't fully block it
_HIGH_CODES = {
    "ambiguous_term",
    "generic_example_detected",
    "missing_required_field",
    "missing_api_endpoint_method",
    "missing_api_endpoint_path",
    "missing_api_endpoint_responses",
    "missing_api_success_response",
    "missing_api_error_response",
    "missing_api_request_fields",
    "enum_mismatch",
    "default_enum_mismatch",
    "default_out_of_range",
    "invalid_range",
    "type_constraint_mismatch",
    "required_field_not_declared",
    "example_field_not_declared",
    "example_status_code_not_declared",
    "missing_ui_user_events",
    "missing_ui_visual_states",
    "missing_ui_error_states",
    "missing_ui_target",
    "missing_workflow_steps",
    "missing_workflow_states",
    "missing_workflow_transitions",
    "missing_batch_input",
    "missing_batch_output",
    "missing_integration_io_contract",
    "missing_integration_source_system",
    "missing_integration_target_system",
}

_CODEGEN_CODES = _CRITICAL_CODES | _HIGH_CODES

_SEVERITY_PENALTY: dict[Severity, int] = {
    Severity.CRITICAL: 20,
    Severity.HIGH: 10,
    Severity.MEDIUM: 5,
    Severity.LOW: 2,
}

_BLOCKING_EXTRA = 5


def _label(score: int) -> str:
    if score >= 90:
        return "READY"
    if score >= 70:
        return "PARTIAL"
    if score >= 50:
        return "INCOMPLETE"
    return "BLOCKED"


def calculate_codegen_readiness(findings: list) -> CodegenReadinessScore:
    penalties: list[ScorePenalty] = []

    for finding in findings:
        if finding.code not in _CODEGEN_CODES:
            continue
        sev_pts = _SEVERITY_PENALTY[finding.severity]
        blk_pts = _BLOCKING_EXTRA if finding.blocking else 0
        total = sev_pts + blk_pts
        penalties.append(
            ScorePenalty(
                code=finding.code,
                points=-total,
                area="codegen",
                severity_points=-sev_pts,
                impact_points=0,
                blocking_points=-blk_pts,
                reason=f"{finding.message} (codegen -{total})",
            )
        )

    score = max(0, 100 + sum(p.points for p in penalties))
    return CodegenReadinessScore(
        codegen_readiness_score=score,
        label=_label(score),
        penalties=penalties,
    )
