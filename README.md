# SDD Governance Engine

Camada de governanca para transformar especificacoes SDD em contratos determinicos, auditaveis e seguros para automacao por IA.

Este pacote nasce dos documentos `sdd-governance-engine-blueprint.md` e `sdd-review-v3.md`, mas organiza a visao em uma estrutura mais completa de produto: engine, CLI, MCP, politicas, schema de spec, catalogo de regras, exemplos e roadmap.

## Principio central

> Dois desenvolvedores diferentes implementariam isso exatamente da mesma forma?

Se a resposta for "nao", a spec deve falhar ou voltar para refinamento.

## Objetivos

- Validar completude estrutural.
- Reduzir ambiguidade e interpretacoes multiplas.
- Detectar contradicoes semanticas.
- Aplicar politicas de governanca por perfil.
- Calcular quality score e confidence score.
- Avaliar readiness para codegen e agentes de IA.
- Gerar findings padronizados para humanos, CI/CD e MCP.
- Sustentar evolucao para plataforma enterprise.

## Camadas

```text
Spec SDD
  -> Parser
  -> AST / Intermediate Representation
  -> Validators deterministicos
  -> Semantic Engine
  -> Governance Engine
  -> Scoring / Confidence
  -> Reports
  -> CLI / MCP / API / Multi-agent orchestration
```

## Perfis

| Perfil | Uso | Rigor |
|---|---|---|
| lightweight | MVP, discovery, prototipo | Baixo |
| standard | Feature comum | Medio |
| strict | Fluxos criticos | Alto |
| enterprise | Compliance, financeiro, auth, auditoria | Maximo |

## Artefatos principais

- [Arquitetura](docs/architecture.md)
- [Estrutura do Projeto](docs/project-structure.md)
- [Contrato de Spec SDD](docs/spec-contract.md)
- [Catalogo de Regras](docs/rule-catalog.md)
- [Modelo de Scoring](docs/scoring-model.md)
- [Roadmap](docs/roadmap.md)
- [Plano de Implementacao](docs/implementation-plan.md)
- [GitHub Actions](docs/ci-github-actions.md)
- [GitLab CI](docs/ci-gitlab.md)
- [Exemplo de Spec](examples/payment-api.sdd.yaml)
- [Schema YAML](schemas/sdd-spec.schema.yaml)

## Status atual

O projeto esta pausado apos a conclusao da base deterministica, da semantic engine, da camada de AI Readiness e da primeira entrega de V4 com MCP.

| Fase | Status | Entregue |
|---|---|---|
| V1 - Deterministic Foundation | Concluida | Parser, validators, governance, scoring inicial, reports e CLI |
| V1.1 - Consistency Layer | Concluida | Validacoes cruzadas objetivas e score auditavel |
| V1.2 - Spec-Type Rules | Concluida | Regras por `api`, `event`, `ui`, `migration`, `workflow`, `integration`, `infra` e `batch` |
| V1.3 - Fixtures Reais | Concluida | Fixtures realistas e testes de DX dos findings |
| V1.4 - Rule Catalog Formal | Concluida | Catalogo unico para regras, docs, policies, scoring e explain |
| V1.5 - CLI Operacional | Concluida | `validate`, `score`, `explain`, outputs e exit codes |
| V1.6 - Score e Governance | Concluida | Penalidades auditaveis, confidence e breakdown |
| V1.7 - Policies por Perfil | Concluida | Perfis derivados do catalogo |
| V1.8 - SARIF e CI | Concluida | Output SARIF e exemplos de CI |
| V2 - Semantic Engine | Concluida | Regras logicas objetivas e testaveis |
| V3 - AI Readiness | Concluida | Codegen readiness, repair suggestions e prompt builder |
| V4 - Integracoes e MCP | Parcialmente concluida | MCP entregue; API HTTP e integracoes externas pendentes |
| V5 - Plataforma Enterprise | Nao iniciada | Dashboard, historico, auditoria, diff e compliance |

## Entregas principais

### V1 deterministica

Primeiro corte funcional:

- parser para JSON e YAML via PyYAML;
- `structure_validator`;
- `placeholder_validator`;
- `ambiguity_validator`;
- `gate_policy`;
- `quality_score`;
- confidence score basico;
- reports Markdown e JSON;
- CLI `sdd validate`.

### V1.1 - Deterministic Consistency Layer

Camada de consistencia objetiva, sem semantica profunda e sem inferencia subjetiva.

Regras implementadas em `validators/cross_validation.py`:

- `example_field_not_declared`;
- `traceability_unknown_requirement`;
- `unapproved_dependency`;
- `unknown_blocking_rule`;
- `required_field_not_declared`;
- `example_status_code_not_declared`.

O quality score agora e auditavel:

- `quality_score`;
- `breakdown` por area;
- `penalties` com codigo, pontos e motivo.

### V2 - Semantic Engine

Validacoes de coerencia logica sem inferencia subjetiva:

- defaults fora de range ou fora de enum;
- restricoes incompativeis com o tipo do campo;
- estados orfaos ou inalcanaveis em workflows;
- ranges invalidos;
- examples que contradizem enums ou campos declarados.

### V3 - AI Readiness

Camada para apoiar codegen e agentes sem transferir a decisao de gate para o LLM:

- `codegen_readiness_score`;
- sugestoes de reparo priorizadas;
- prompt builder para reparo e explicacao;
- comandos `sdd repair-prompt` e `sdd explain-findings`.

### V4 - MCP

Primeira integracao de V4 entregue:

- MCP server em `sdd_governance_engine.mcp.server`;
- entry point `sdd-mcp`;
- tools para validar spec, calcular score, gerar report, sugerir reparos, montar prompt e detectar conflitos semanticos.

## Uso local

```bash
python -m pip install -e .
python -m pip install -e ".[dev]"
sdd validate examples/payment-api.sdd.yaml
sdd validate examples/payment-api.sdd.yaml --format json
sdd score examples/payment-api.sdd.yaml
sdd explain missing_api_endpoint_method
sdd repair-prompt examples/payment-api.sdd.yaml
sdd explain-findings examples/payment-api.sdd.yaml
python -m pytest
```

Exit codes:

- `0`: spec aprovada;
- `1`: spec bloqueada pelo gate;
- `2`: erro de uso, parsing ou arquivo invalido;
- `3`: spec aprovada com warnings quando `--strict-exit-codes` estiver habilitado.

## MCP

Depois de instalar o pacote em modo editavel, o servidor MCP pode ser iniciado com:

```bash
sdd-mcp
```

Registro sugerido no Claude Code:

```bash
claude mcp add sdd-governance-engine -- sdd-mcp
```

## Decisao arquitetural

A IA nao e a juiza final das regras criticas. Ela explica, sugere e ajuda a reparar. A engine deterministica governa, bloqueia gates e produz evidencias repetiveis.

```text
LLM interpreta e ajuda.
Engine valida e governa.
```
