# Estrutura Completa do Projeto

Esta e a estrutura-alvo para uma engine robusta. Ela pode ser implementada em fases, comecando pelo MVP deterministico.

```text
sdd-governance-engine/
  README.md
  pyproject.toml
  .gitignore

  docs/
    architecture.md
    project-structure.md
    spec-contract.md
    rule-catalog.md
    scoring-model.md
    roadmap.md
    mcp-interface.md
    cli-usage.md
    report-format.md
    rule-authoring.md

  schemas/
    sdd-spec.schema.yaml
    finding.schema.yaml
    report.schema.yaml

  policies/
    lightweight.yaml
    standard.yaml
    strict.yaml
    enterprise.yaml

  examples/
    payment-api.sdd.yaml
    invalid-ambiguous.sdd.yaml
    migration.sdd.yaml
    ui-component.sdd.yaml

  src/
    sdd_governance_engine/
      __init__.py

      core/
        context.py
        enums.py
        exceptions.py
        registry.py
        profiles.py
        spec_types.py

      models/
        spec.py
        finding.py
        report.py
        score.py
        gate.py
        dependency.py
        traceability.py

      parser/
        yaml_parser.py
        json_parser.py
        markdown_parser.py
        ast_builder.py
        spec_nodes.py
        normalizer.py

      validators/
        base.py
        structure_validator.py
        placeholder_validator.py
        ambiguity_validator.py
        deterministic_validator.py
        dependency_validator.py
        cross_validation.py
        nfr_validator.py
        traceability_validator.py
        versioning_validator.py

      semantic/
        semantic_context.py
        contradiction_detector.py
        enum_resolver.py
        range_validator.py
        flow_analyzer.py
        state_machine_validator.py
        dependency_graph.py
        reachability_checker.py
        domain_rule_checker.py

      governance/
        gate_policy.py
        approval_policy.py
        profile_policy.py
        severity_resolver.py
        impact_calculator.py
        audit_trail.py

      scoring/
        quality_score.py
        confidence_score.py
        automation_score.py
        weighted_score.py
        thresholds.py

      reports/
        markdown_report.py
        json_report.py
        sarif_report.py
        report_builder.py

      ai/
        prompt_builder.py
        repair_suggestions.py
        codegen_readiness.py
        llm_orchestrator.py

      cli/
        main.py
        validate.py
        score.py
        explain.py
        init.py

      mcp/
        server.py
        tools.py
        schemas.py

      integrations/
        github_actions.py
        gitlab_ci.py
        jira.py
        slack.py

  tests/
    unit/
      test_structure_validator.py
      test_placeholder_validator.py
      test_ambiguity_validator.py
      test_scoring.py
      test_gate_policy.py
    integration/
      test_validate_payment_api.py
      test_policy_profiles.py
    fixtures/
      valid_payment_api.yaml
      invalid_semantic_conflict.yaml
      invalid_placeholder.yaml
```

## Fase 1 recomendada

Implementar primeiro:

- `core`;
- `models`;
- `parser.yaml_parser`;
- validators de estrutura, placeholder e ambiguidade;
- `governance.gate_policy`;
- `scoring.quality_score`;
- reports Markdown e JSON;
- CLI `sdd validate`.

## Fase 2 recomendada

Adicionar:

- AST;
- semantic engine;
- dependency graph;
- cross validation avancado;
- rastreabilidade;
- confidence model.

## Fase 3 recomendada

Adicionar:

- MCP server;
- repair suggestions;
- codegen readiness;
- CI/CD;
- SARIF;
- dashboards.

