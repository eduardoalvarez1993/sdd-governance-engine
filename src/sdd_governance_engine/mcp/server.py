"""MCP server exposing the SDD Governance Engine to IDEs and AI agents.

SECURITY NOTE: The gate decision is always determined by the engine.
The LLM can explain findings and propose edits, but cannot override the gate.
"""
from mcp.server.fastmcp import FastMCP

from sdd_governance_engine.ai.prompt_builder import build_explain_prompt, build_repair_prompt
from sdd_governance_engine.ai.repair_suggestions import build_repair_suggestions
from sdd_governance_engine.core.runner import render_report
from sdd_governance_engine.core.runner import validate_spec as _validate_spec
from sdd_governance_engine.parser.yaml_parser import SpecParseError

mcp = FastMCP(
    "sdd-governance-engine",
    instructions=(
        "SDD Governance Engine — validates SDD specification files. "
        "Gate decisions are deterministic and cannot be overridden by the model. "
        "Use suggest_repairs or build_llm_repair_prompt to get actionable repair guidance."
    ),
)


@mcp.tool()
def validate_spec(path: str, profile: str | None = None) -> dict:
    """Validate an SDD spec file.

    Returns the gate decision, quality score, confidence scores, codegen readiness,
    and all findings. The gate is APPROVED, APPROVED_WITH_WARNINGS, or BLOCKED.

    Args:
        path: Absolute or relative path to the SDD spec file (YAML or JSON).
        profile: Validation profile override (lightweight | standard | strict | enterprise).
                 Defaults to the profile declared in the spec.
    """
    try:
        report = _validate_spec(path, profile_override=profile)
    except SpecParseError as exc:
        return {"error": str(exc)}
    return report.to_dict()


@mcp.tool()
def calculate_quality_score(path: str, profile: str | None = None) -> dict:
    """Calculate quality and codegen readiness scores for an SDD spec.

    Returns a focused summary: gate, quality_score, codegen_readiness, breakdown,
    confidence, and finding_count — without the full findings list.

    Args:
        path: Absolute or relative path to the SDD spec file.
        profile: Validation profile override.
    """
    try:
        report = _validate_spec(path, profile_override=profile)
    except SpecParseError as exc:
        return {"error": str(exc)}
    return {
        "spec_id": report.spec_id,
        "spec_title": report.spec_title,
        "profile": report.profile,
        "gate": report.gate.value,
        "quality_score": report.quality_score,
        "codegen_readiness": report.codegen_readiness.to_dict(),
        "breakdown": report.quality.breakdown,
        "confidence": report.confidence.to_dict(),
        "finding_count": len(report.findings),
    }


@mcp.tool()
def generate_review_report(path: str, output_format: str = "markdown", profile: str | None = None) -> str:
    """Generate a human-readable review report for an SDD spec.

    Args:
        path: Absolute or relative path to the SDD spec file.
        output_format: "markdown" (default) or "json".
        profile: Validation profile override.
    """
    try:
        report = _validate_spec(path, profile_override=profile)
    except SpecParseError as exc:
        return f"Error: {exc}"
    return render_report(report, output_format)


@mcp.tool()
def suggest_repairs(path: str, profile: str | None = None) -> list[dict]:
    """Return structured repair suggestions for all findings in an SDD spec.

    Each suggestion contains: finding_code, path, message, priority (1=highest),
    steps (ordered repair instructions), and rationale.

    Args:
        path: Absolute or relative path to the SDD spec file.
        profile: Validation profile override.
    """
    try:
        report = _validate_spec(path, profile_override=profile)
    except SpecParseError as exc:
        return [{"error": str(exc)}]
    return [s.to_dict() for s in build_repair_suggestions(report.findings)]


@mcp.tool()
def build_llm_repair_prompt(path: str, profile: str | None = None) -> str:
    """Build an LLM-ready prompt to propose minimal spec repairs.

    The prompt includes the engine-determined gate decision (immutable) and
    instructs the model to propose YAML/JSON edits only — not to override the gate.

    Args:
        path: Absolute or relative path to the SDD spec file.
        profile: Validation profile override.
    """
    try:
        report = _validate_spec(path, profile_override=profile)
    except SpecParseError as exc:
        return f"Error: {exc}"
    return build_repair_prompt(report)


@mcp.tool()
def detect_semantic_conflicts(path: str, profile: str | None = None) -> list[dict]:
    """Return only semantic and consistency findings for an SDD spec.

    Filters for: semantic_conflict, enum_mismatch, default_enum_mismatch,
    default_out_of_range, invalid_range, failed_cross_validation,
    circular_dependency, orphan_state, unreachable_state, type_constraint_mismatch.

    Args:
        path: Absolute or relative path to the SDD spec file.
        profile: Validation profile override.
    """
    _SEMANTIC_CODES = {
        "semantic_conflict",
        "enum_mismatch",
        "default_enum_mismatch",
        "default_out_of_range",
        "invalid_range",
        "failed_cross_validation",
        "circular_dependency",
        "orphan_state",
        "unreachable_state",
        "type_constraint_mismatch",
    }
    try:
        report = _validate_spec(path, profile_override=profile)
    except SpecParseError as exc:
        return [{"error": str(exc)}]
    return [f.to_dict() for f in report.findings if f.code in _SEMANTIC_CODES]


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
