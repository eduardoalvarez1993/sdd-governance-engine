# Roadmap

## V1 - MVP Deterministico ✅ Entregue

Foco:

- parser YAML;
- modelos internos;
- validators de estrutura, placeholder e ambiguidade;
- perfis de validacao;
- gate policy;
- quality score basico;
- reports Markdown e JSON;
- CLI `sdd validate`.

## V2 - Semantic Engine ✅ Entregue

Foco:

- AST;
- contradiction detector;
- enum resolver;
- range validator;
- dependency graph;
- flow analyzer;
- cross validation avancado.

## V3 - AI Readiness ✅ Entregue

Foco:

- confidence model;
- codegen readiness;
- repair suggestions;
- prompt builder;
- explicacoes assistidas por LLM;
- subagents especializados.

### Implementado

**`codegen_readiness_score`**

- `scoring/codegen_readiness.py` — `calculate_codegen_readiness(findings)`.
- Score 0–100 com label `READY / PARTIAL / INCOMPLETE / BLOCKED`.
- Penaliza findings que introduzem ambiguidade ou incompletude para geracao de codigo
  (placeholders, termos ambiguos, campos ausentes, exemplos genericos, conflitos semanticos).
- Campo `codegen_readiness: CodegenReadinessScore` adicionado a `ValidationReport` e a todos os outputs.

**Sugestoes de reparo**

- `ai/repair_suggestions.py` — `build_repair_suggestions(findings) -> list[RepairSuggestion]`.
- Cada sugestao contem: `finding_code`, `path`, `message`, `priority` (1=critico), `steps`, `rationale`.
- Steps populados a partir de `Finding.suggestion` + `RuleMetadata.repair_examples`.
- Deduplicacao por `(code, path)`; ordenacao por prioridade.

**Prompt builder**

- `ai/prompt_builder.py` — `build_repair_prompt(report)` e `build_explain_prompt(report)`.
- Principio de design: gate sempre declarado como decisao da engine (imutavel).
  O LLM propoe edits e explica findings — nao governa o gate.
- `build_repair_prompt`: instrui o modelo a propor edits YAML/JSON minimos para resolver findings.
- `build_explain_prompt`: instrui o modelo a explicar findings em linguagem simples.

**CLI**

- `sdd repair-prompt <path> [--profile P] [--format markdown|json] [--output FILE]`
- `sdd explain-findings <path> [--profile P] [--output FILE]`
- `sdd score` agora exibe `Codegen Readiness: XX/100 (LABEL)`.

**Testes**

- `tests/unit/test_codegen_readiness.py` — 7 casos (score, label, penalidades, to_dict).
- `tests/unit/test_repair_suggestions.py` — 9 casos (prioridade, steps, deduplicacao, ordenacao).
- `tests/unit/test_prompt_builder.py` — 8 casos (gate imutavel, codegen readiness, findings, instrucoes).

## V4 - Integracoes ✅ Parcialmente Entregue

Foco:

- MCP server; ✅
- GitHub Actions;
- GitLab CI;
- SARIF; ✅ (entregue em V1/V2)
- Jira;
- Slack/Teams;
- API HTTP.

### Implementado

**MCP server**

- `mcp/server.py` — FastMCP com 6 tools.
- Entry point `sdd-mcp` adicionado ao `pyproject.toml`.
- Registrar no Claude Code: `claude mcp add sdd-governance-engine -- sdd-mcp`.
- Dependencia `mcp>=1.0.0` adicionada ao projeto.

| Tool | Entrada | Saida |
|---|---|---|
| `validate_spec` | path, profile? | report completo (gate, scores, findings, codegen_readiness) |
| `calculate_quality_score` | path, profile? | scores focados sem findings |
| `generate_review_report` | path, format?, profile? | markdown ou JSON |
| `suggest_repairs` | path, profile? | lista priorizada de RepairSuggestion |
| `build_llm_repair_prompt` | path, profile? | prompt pronto para LLM (gate imutavel) |
| `detect_semantic_conflicts` | path, profile? | apenas findings semanticos/consistencia |

**Regra de seguranca (MCP)**

O MCP server declara explicitamente nas instrucoes do servidor e no prompt gerado
que o gate e determinado pela engine — o modelo nao pode sobrescrever a decisao.

**Testes**

- `tests/unit/test_mcp_tools.py` — 18 casos cobrindo todos os 6 tools
  (shape de resposta, gate correto, ordernacao, codigos semanticos, erro em path invalido).

### Pendente (V4)

- GitHub Actions / GitLab CI — workflow YAML consumindo `sdd validate --format sarif`.
- Jira — webhook ao bloquear gate em pipeline.
- Slack/Teams — notificacao de gate BLOCKED.
- API HTTP — servidor REST standalone (FastAPI ou similar).

## V5 - Plataforma Enterprise

Foco:

- dashboard;
- historico de revisoes;
- gestao de politicas;
- auditoria;
- diff semantico;
- drift detection entre spec e runtime;
- compliance por dominio.
