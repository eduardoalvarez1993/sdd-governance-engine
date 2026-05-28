import argparse
import json
import sys
from pathlib import Path

from sdd_governance_engine.ai.prompt_builder import build_explain_prompt, build_repair_prompt
from sdd_governance_engine.ai.repair_suggestions import build_repair_suggestions
from sdd_governance_engine.core.runner import render_report, validate_spec
from sdd_governance_engine.models.report import GateDecision
from sdd_governance_engine.parser.yaml_parser import SpecParseError
from sdd_governance_engine.rules import explain_rule, get_rule_metadata


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sdd", description="SDD Governance Engine CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Validate an SDD spec")
    validate_parser.add_argument("path")
    validate_parser.add_argument("--profile", default=None)
    validate_parser.add_argument("--format", choices=["markdown", "json", "sarif"], default="markdown")
    validate_parser.add_argument("--output", default=None)
    validate_parser.add_argument("--report-dir", default=None)
    validate_parser.add_argument("--fail-on-warning", action="store_true")
    validate_parser.add_argument("--strict-exit-codes", action="store_true")

    score_parser = subparsers.add_parser("score", help="Calculate SDD quality score")
    score_parser.add_argument("path")
    score_parser.add_argument("--profile", default=None)
    score_parser.add_argument("--format", choices=["text", "json"], default="text")
    score_parser.add_argument("--strict-exit-codes", action="store_true")

    explain_parser = subparsers.add_parser("explain", help="Explain a rule from the catalog")
    explain_parser.add_argument("rule_code")
    explain_parser.add_argument("--format", choices=["markdown", "json"], default="markdown")

    repair_parser = subparsers.add_parser(
        "repair-prompt",
        help="Build an LLM-ready repair prompt for spec findings",
    )
    repair_parser.add_argument("path")
    repair_parser.add_argument("--profile", default=None)
    repair_parser.add_argument("--output", default=None)
    repair_parser.add_argument("--format", choices=["markdown", "json"], default="markdown")

    explain_findings_parser = subparsers.add_parser(
        "explain-findings",
        help="Build an LLM-ready plain-language explanation of spec findings",
    )
    explain_findings_parser.add_argument("path")
    explain_findings_parser.add_argument("--profile", default=None)
    explain_findings_parser.add_argument("--output", default=None)

    args = parser.parse_args(argv)

    if args.command == "validate":
        try:
            report = validate_spec(args.path, profile_override=args.profile)
        except SpecParseError as exc:
            print(f"SDD usage error: {exc}", file=sys.stderr)
            return 2

        rendered = render_report(report, args.format)

        if args.output and args.report_dir:
            print("Use either --output or --report-dir, not both.", file=sys.stderr)
            return 2

        if args.output or args.report_dir:
            output_path = _resolve_output_path(args.path, args.format, args.output, args.report_dir)
            _write_output(output_path, rendered)
        else:
            print(rendered)

        return _exit_code(
            report.gate,
            has_warnings=bool(report.findings),
            fail_on_warning=args.fail_on_warning,
            strict_exit_codes=args.strict_exit_codes,
        )

    if args.command == "score":
        try:
            report = validate_spec(args.path, profile_override=args.profile)
        except SpecParseError as exc:
            print(f"SDD usage error: {exc}", file=sys.stderr)
            return 2

        rendered = _render_score(report, args.format)
        print(rendered)
        return _exit_code(
            report.gate,
            has_warnings=bool(report.findings),
            fail_on_warning=False,
            strict_exit_codes=args.strict_exit_codes,
        )

    if args.command == "explain":
        try:
            if args.format == "json":
                metadata = get_rule_metadata(args.rule_code)
                print(json.dumps(_rule_to_dict(metadata), indent=2, ensure_ascii=False))
            else:
                print(explain_rule(args.rule_code))
        except KeyError:
            print(f"Unknown rule code: {args.rule_code}", file=sys.stderr)
            return 2
        return 0

    if args.command == "repair-prompt":
        try:
            report = validate_spec(args.path, profile_override=args.profile)
        except SpecParseError as exc:
            print(f"SDD usage error: {exc}", file=sys.stderr)
            return 2

        if args.format == "json":
            suggestions = build_repair_suggestions(report.findings)
            rendered = json.dumps(
                [s.to_dict() for s in suggestions], indent=2, ensure_ascii=False
            )
        else:
            rendered = build_repair_prompt(report)

        if args.output:
            _write_output(Path(args.output), rendered)
        else:
            print(rendered)
        return _exit_code(
            report.gate,
            has_warnings=bool(report.findings),
            fail_on_warning=False,
            strict_exit_codes=False,
        )

    if args.command == "explain-findings":
        try:
            report = validate_spec(args.path, profile_override=args.profile)
        except SpecParseError as exc:
            print(f"SDD usage error: {exc}", file=sys.stderr)
            return 2

        rendered = build_explain_prompt(report)
        if args.output:
            _write_output(Path(args.output), rendered)
        else:
            print(rendered)
        return 0

    return 2

def _write_output(output_path: Path, rendered: str) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as output_file:
        output_file.write(rendered)
        output_file.write("\n")


def _resolve_output_path(
    input_path: str,
    output_format: str,
    output: str | None,
    report_dir: str | None,
) -> Path:
    if output:
        return Path(output)
    suffix = {"json": "json", "sarif": "sarif"}.get(output_format, "md")
    stem = Path(input_path).stem
    return Path(report_dir or ".") / f"{stem}.sdd-report.{suffix}"


def _exit_code(
    gate: GateDecision,
    *,
    has_warnings: bool,
    fail_on_warning: bool,
    strict_exit_codes: bool,
) -> int:
    if gate == GateDecision.BLOCKED:
        return 1
    if fail_on_warning and has_warnings:
        return 1
    if strict_exit_codes and gate == GateDecision.APPROVED_WITH_WARNINGS:
        return 3
    return 0


def _render_score(report, output_format: str) -> str:
    payload = {
        "spec_id": report.spec_id,
        "spec_title": report.spec_title,
        "profile": report.profile,
        "gate": report.gate.value,
        "quality_score": report.quality_score,
        "codegen_readiness": report.codegen_readiness.to_dict(),
        "breakdown": report.quality.breakdown,
        "confidence": report.confidence.to_dict(),
        "penalties": [penalty.to_dict() for penalty in report.quality.penalties],
        "finding_count": len(report.findings),
    }
    if output_format == "json":
        return json.dumps(payload, indent=2, ensure_ascii=False)

    penalties = ["Penalties:"]
    if report.quality.penalties:
        for penalty in report.quality.penalties:
            penalties.append(
                "- "
                f"{penalty.code} ({penalty.area}): {penalty.points} "
                f"[severity {penalty.severity_points}, "
                f"impact {penalty.impact_points}, "
                f"blocking {penalty.blocking_points}]"
            )
    else:
        penalties.append("- none")

    cr = report.codegen_readiness
    return "\n".join(
        [
            f"Spec: {report.spec_id} - {report.spec_title}",
            f"Gate: {report.gate.value}",
            f"Quality Score: {report.quality_score}/100",
            f"Codegen Readiness: {cr.codegen_readiness_score}/100 ({cr.label})",
            "Breakdown:",
            f"- structure: {report.quality.breakdown['structure']}/30",
            f"- determinism: {report.quality.breakdown['determinism']}/25",
            f"- consistency: {report.quality.breakdown['consistency']}/25",
            f"- governance: {report.quality.breakdown['governance']}/20",
            f"Findings: {len(report.findings)}",
            *penalties,
        ]
    )


def _rule_to_dict(metadata) -> dict:
    return {
        "code": metadata.code,
        "description": metadata.description,
        "default_severity": metadata.default_severity.value,
        "default_impact": metadata.default_impact.value,
        "default_blocking": metadata.default_blocking,
        "score_area": metadata.score_area,
        "spec_type": metadata.spec_type,
        "minimum_profile": metadata.minimum_profile,
        "rationale": metadata.rationale,
        "repair_examples": list(metadata.repair_examples),
    }


if __name__ == "__main__":
    sys.exit(main())
