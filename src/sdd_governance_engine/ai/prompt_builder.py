"""Build LLM-ready prompts from a ValidationReport.

DESIGN PRINCIPLE: The engine's gate decision is always final.
The LLM is an advisor — it can suggest edits and explain findings,
but it cannot change or override the gate.
"""
from sdd_governance_engine.ai.repair_suggestions import build_repair_suggestions
from sdd_governance_engine.models.report import ValidationReport


def build_repair_prompt(report: ValidationReport) -> str:
    """Build a structured prompt asking an LLM to propose minimal spec edits.

    The gate decision is included as an immutable fact. The LLM role is
    to propose YAML/JSON edits that would resolve the findings — the engine
    re-evaluates after edits are applied.
    """
    suggestions = build_repair_suggestions(report.findings)

    lines = [
        "# SDD Spec Repair Request",
        "",
        "## Context",
        f"Spec: {report.spec_id} — {report.spec_title}",
        f"Profile: {report.profile}",
        "",
        "## Gate Decision (engine-determined — immutable)",
        f"**{report.gate.value}**",
        f"Quality score: {report.quality_score}/100",
        (
            f"Codegen readiness: "
            f"{report.codegen_readiness.codegen_readiness_score}/100 "
            f"({report.codegen_readiness.label})"
        ),
        "",
        "## Your Role",
        "You are an SDD repair assistant. Propose **minimal edits** to the spec",
        "to resolve the findings below. You cannot override the gate decision.",
        "The engine re-evaluates after your edits are applied.",
    ]

    if not suggestions:
        lines += ["", "No findings to repair. Spec is clean."]
        return "\n".join(lines)

    lines += ["", "## Findings to Resolve"]

    for i, suggestion in enumerate(suggestions, 1):
        location = suggestion.path or "spec root"
        lines += [
            "",
            f"### [{i}] `{suggestion.finding_code}` — priority {suggestion.priority}",
            f"**Path:** `{location}`",
            f"**Issue:** {suggestion.message}",
            "**Repair steps:**",
        ]
        for step in suggestion.steps:
            lines.append(f"- {step}")
        lines += ["**Rationale:**", suggestion.rationale]

    lines += [
        "",
        "## Instructions",
        "1. For each finding, propose a specific YAML/JSON edit to the spec.",
        "2. Show only the affected section — not the full spec.",
        "3. Do not invent requirements; only clarify or complete existing ones.",
        "4. After all repairs, briefly explain why each edit resolves the finding.",
    ]

    return "\n".join(lines)


def build_explain_prompt(report: ValidationReport) -> str:
    """Build a prompt asking an LLM to explain findings in plain language.

    Intended for developers unfamiliar with SDD governance rules.
    The gate decision is stated as fact — the LLM explains, not adjudicates.
    """
    lines = [
        "# SDD Spec Review — Plain-Language Explanation",
        "",
        f"Spec: {report.spec_id} — {report.spec_title}",
        f"Profile: {report.profile}",
        f"Gate: **{report.gate.value}**",
        f"Quality score: {report.quality_score}/100",
        (
            f"Codegen readiness: "
            f"{report.codegen_readiness.codegen_readiness_score}/100 "
            f"({report.codegen_readiness.label})"
        ),
        "",
        "## Task",
        "Explain the findings below in plain language for a developer who is not",
        "familiar with SDD governance. For each finding explain:",
        "- what it means",
        "- why it matters for the implementation",
        "- what could go wrong if it were ignored",
        "",
        "## Findings",
    ]

    if not report.findings:
        lines += ["", "No findings. Spec passed all validation rules."]
    else:
        for finding in report.findings:
            location = finding.path or "spec root"
            lines += [
                "",
                f"### `{finding.code}`",
                f"Severity: {finding.severity.value} | Blocking: {'Yes' if finding.blocking else 'No'}",
                f"Path: `{location}`",
                f"Message: {finding.message}",
            ]
            if finding.evidence:
                lines.append(f"Evidence: {finding.evidence}")

    lines += [
        "",
        "## Instructions",
        "- Use plain language; avoid jargon.",
        "- Keep each explanation to 2–3 sentences.",
        "- The gate decision is final — do not suggest changing it.",
    ]

    return "\n".join(lines)
