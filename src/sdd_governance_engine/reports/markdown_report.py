from sdd_governance_engine.models.report import ValidationReport


def render_markdown(report: ValidationReport) -> str:
    rows = [
        "| Regra | Severidade | Impacto | Bloqueia | Caminho | Observacao |",
        "|---|---|---|---:|---|---|",
    ]

    if report.findings:
        for finding in report.findings:
            rows.append(
                "| "
                f"{finding.code} | "
                f"{finding.severity.value} | "
                f"{finding.impact.value} | "
                f"{'sim' if finding.blocking else 'nao'} | "
                f"{finding.path or '-'} | "
                f"{finding.message} |"
            )
    else:
        rows.append("| nenhum | - | - | nao | - | Nenhum finding encontrado |")

    penalties = [
        "| Regra | Area | Pontos | Severidade | Impacto | Bloqueio | Motivo |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    if report.quality.penalties:
        for penalty in report.quality.penalties:
            penalties.append(
                "| "
                f"{penalty.code} | "
                f"{penalty.area} | "
                f"{penalty.points} | "
                f"{penalty.severity_points} | "
                f"{penalty.impact_points} | "
                f"{penalty.blocking_points} | "
                f"{penalty.reason} |"
            )
    else:
        penalties.append("| nenhuma | - | 0 | 0 | 0 | 0 | Nenhuma penalidade aplicada |")

    confidence = report.confidence
    cr = report.codegen_readiness
    return "\n".join(
        [
            "## Relatorio de Revisao SDD",
            "",
            f"Spec: {report.spec_id} - {report.spec_title}",
            f"Perfil: {report.profile}",
            f"Gate: {report.gate.value}",
            f"Quality Score: {report.quality_score}/100",
            f"Codegen Readiness: {cr.codegen_readiness_score}/100 ({cr.label})",
            "",
            "Breakdown:",
            f"- structure: {report.quality.breakdown['structure']}/30",
            f"- determinism: {report.quality.breakdown['determinism']}/25",
            f"- consistency: {report.quality.breakdown['consistency']}/25",
            f"- governance: {report.quality.breakdown['governance']}/20",
            "",
            *rows,
            "",
            "Penalties:",
            *penalties,
            "",
            "Confidence:",
            f"- deterministic_confidence: {confidence.deterministic_confidence}",
            f"- semantic_confidence: {confidence.semantic_confidence}",
            f"- implementation_confidence: {confidence.implementation_confidence}",
            f"- automation_confidence: {confidence.automation_confidence}",
        ]
    )
