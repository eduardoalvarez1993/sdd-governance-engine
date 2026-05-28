# SDD Governance Engine - Implementation Plan

Este plano registra onde chegamos e quais sao os proximos passos acordados para evoluir a engine sem pular para semantica profunda cedo demais.

## Principio de implementacao

> Nao tentar parecer inteligente. Provar inconsistencias simples, objetivas e repetiveis.

A engine deve amadurecer como uma camada deterministica primeiro. A IA, semantic engine profunda, MCP e dashboard entram depois que o nucleo de validacao estiver confiavel.

## Diagnostico atual

O projeto ja passou da fase de validar conceito.

Ele provou bem o valor em:

- `api`;
- `ui`;
- `event`;
- `migration`;
- `workflow`;
- `integration`;
- `infra`;
- `batch`.

Com a V1.2d concluida, a engine provou generalizacao inicial em orquestracao, infraestrutura, sistemas distribuidos e pipelines. O proximo risco nao e mais cobertura de tipos basicos; e maturidade de produto.

Antes de iniciar semantic engine profunda, NLP, embeddings ou LLM validation, a engine precisa consolidar tres pilares:

1. Rule Catalog formal como fonte de verdade.
2. CLI operacional forte para uso diario e CI.
3. Score/governance calibrado com evidencias das fixtures reais.

O diferencial do produto e alta confianca. A evolucao deve preservar isso.

## Roadmap priorizado

| Prioridade | Item | Objetivo |
|---|---|---|
| P0 | Rule Catalog solido | Transformar o catalogo na fonte de verdade de regras, scoring, policies, docs e explicacoes. |
| P1 | CLI operacional forte | Melhorar uso local, CI, output, explain, exit codes e erros de arquivo/parser. |
| P1 | Melhorar score/governance | Refinar severidade, impacto, blocking e breakdown com base nas fixtures reais. |
| P2 | Policies por perfil | Fazer perfis `lightweight`, `standard`, `strict` e `enterprise` dependerem claramente do catalogo. |
| P2 | SARIF + CI | Integrar findings com pipelines e ferramentas de code scanning. |
| P3 | Semantic Engine minimo | Introduzir coerencia logica objetiva, sem inferencia subjetiva. |
| P4 | MCP | Expor a engine para agentes e IDEs depois do nucleo estar confiavel. |
| P5 | Dashboard | Evoluir para plataforma apenas depois da experiencia operacional estar madura. |

## Status atual

| Fase | Nome | Status |
|---|---|---|
| V1 | Deterministic Foundation | Concluida |
| V1.1 | Deterministic Consistency Layer | Concluida |
| V1.2a | Spec-Type Rules: API | Concluida |
| V1.2b | Rule Catalog minimo | Concluida |
| V1.2c | Spec-Type Rules: Migration/Event/UI | Concluida |
| V1.2d | Spec-Type Rules: Workflow/Integration/Infra/Batch | Concluida |
| V1.3 | Fixtures Reais por Tipo | Concluida |
| V1.4 | Rule Catalog Formal | Concluida |
| V1.5 | CLI Operacional | Concluida |
| V1.6 | Score e Governance | Concluida |
| V1.7 | Policies por Perfil | Concluida |
| V1.8 | SARIF e CI | Concluida |
| V2 | Semantic Engine | Concluida |
| V3 | AI Readiness | Concluida |
| V4 | Integracoes e MCP | Parcialmente concluida — MCP entregue |
| V5 | Plataforma Enterprise | Nao iniciada |

## V1 - Deterministic Foundation

Status: concluida.

Objetivo: sair do blueprint e ter uma engine executavel via CLI.

Entregue:

- parser JSON/YAML;
- modelos internos minimos;
- `ValidationContext`;
- `Finding`;
- `ValidationReport`;
- `GateDecision`;
- `structure_validator`;
- `placeholder_validator`;
- `ambiguity_validator` simples e explicito;
- `gate_policy`;
- `quality_score` inicial;
- reports Markdown e JSON;
- CLI `sdd validate`;
- testes iniciais.

Comando validado:

```bash
sdd validate examples/payment-api.sdd.yaml
```

## V1.1 - Deterministic Consistency Layer

Status: concluida.

Objetivo: transformar a engine de checklist para validador de consistencia objetiva.

Entregue em `validators/cross_validation.py`:

- `example_field_not_declared`;
- `traceability_unknown_requirement`;
- `unapproved_dependency`;
- `unknown_blocking_rule`;
- `required_field_not_declared`;
- `example_status_code_not_declared`.

Padrao de finding:

- `code`;
- `severity`;
- `impact`;
- `blocking`;
- `path`;
- `message`;
- `evidence`;
- `suggestion`.

Tambem entregue:

- score auditavel;
- `breakdown` por area;
- `penalties` com codigo, pontos e motivo;
- CLI com `--output`;
- CLI com `--fail-on-warning`;
- fixture invalida `examples/invalid-consistency.sdd.json`;
- testes positivos e negativos por regra.

Validacao:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
12 passed
```

## V1.2 - Spec-Type Rules

Status: V1.2a, V1.2b, V1.2c e V1.2d concluidas.

Sequencia ajustada:

- V1.2a: implementar regras de `spec_type` para `api` como piloto;
- V1.2b: criar um Rule Catalog minimo antes de expandir os demais tipos;
- V1.2c: replicar o padrao para `migration`, `event` e `ui`;
- V1.2d: expandir para `workflow`, `integration`, `infra` e `batch`.

Objetivo: fazer o `structure_validator` e validacoes basicas respeitarem `spec_type` sem ainda entrar em semantica profunda.

Tipos alvo iniciais:

- `api`;
- `event`;
- `ui`;
- `migration`;
- `workflow`;
- `integration`;
- `infra`;
- `batch`.

Regras propostas por tipo:

### `api`

Exigir:

- `contracts.endpoint.method`;
- `contracts.endpoint.path`;
- `contracts.endpoint.responses`;
- ao menos um status code de sucesso;
- ao menos um status code de erro;
- `request.fields` quando houver `request.required_fields`.

### `event`

Exigir:

- `contracts.event.topic`;
- `contracts.event.payload`;
- `contracts.event.producer`;
- `contracts.event.consumers`;
- regra de versionamento do evento.

### `ui`

Exigir:

- componente ou tela alvo;
- estados visuais;
- eventos de usuario;
- estados de erro;
- comportamento responsivo quando aplicavel.

### `migration`

Exigir:

- plano de rollback;
- impacto de dados;
- compatibilidade;
- estrategia de execucao;
- validacao pos-migracao.

### `workflow`

Exigir:

- steps;
- estados;
- transicoes;
- falhas conhecidas;
- criterio de conclusao.

### `integration`

Exigir:

- sistema origem;
- sistema destino;
- contrato de entrada/saida;
- estrategia de retry;
- timeout;
- erros esperados.

### `infra`

Exigir:

- recurso alvo;
- ambiente;
- seguranca;
- capacidade;
- rollback ou reversao.

### `batch`

Exigir:

- janela de execucao;
- entrada;
- saida;
- idempotencia;
- reprocessamento;
- tratamento de falhas.

Entregue V1.2a - API:

- `validators/spec_type_validator.py`;
- mapa inicial de regras para `api`;
- findings especificos, por exemplo `missing_api_endpoint_method`;
- fixture valida e invalida para API;
- testes unitarios positivos e negativos para API.

Validacao V1.2a:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
20 passed
```

Entregue V1.2b - Rule Catalog minimo:

- catalogo inicial de regras em codigo em `src/sdd_governance_engine/rules.py`;
- cada regra com `code`, `description`, `default_severity`, `default_impact`, `default_blocking`, `score_area` e `spec_type` opcional;
- validators consultando o catalogo para metadados padrao via `build_finding`;
- scoring usando o catalogo para resolver `score_area`;
- `KNOWN_RULE_CODES` derivado do catalogo.

Validacao V1.2b:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
23 passed
```

Entregue V1.2c - Migration/Event/UI:

- regras de `spec_type` para `event`;
- regras de `spec_type` para `migration`;
- regras de `spec_type` para `ui`;
- fixtures validas e invalidas para `event`, `migration` e `ui`;
- testes unitarios positivos e negativos por regra;
- testes de integracao cobrindo fixtures validas e invalidas.

Validacao V1.2c:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
42 passed
```

Entregue V1.2d - Workflow/Integration/Infra/Batch:

- regras de `spec_type` para `workflow`;
- regras de `spec_type` para `integration`;
- regras de `spec_type` para `infra`;
- regras de `spec_type` para `batch`;
- fixtures validas e invalidas por tipo;
- testes unitarios positivos e negativos por regra;
- testes de integracao cobrindo fixtures validas e invalidas;
- regras novas cadastradas primeiro no catalogo;
- helper compartilhado para regras simples de campo obrigatorio por contrato, reduzindo duplicacao.

Validacao V1.2d:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
69 passed
```

V1.2d foi usada para observar se o desenho atual generaliza. Sinais que continuam sendo alerta nas proximas fases:

- duplicacao excessiva entre regras;
- `if` crescente e dificil de manter;
- regra acoplada a formato especifico demais;
- metadados de regra fora do catalogo;
- path inconsistente nos findings;
- fixture que passa por acaso em vez de provar comportamento claro.

Se esses sinais aparecerem nas fixtures reais ou no catalogo formal, a prioridade passa a ser ajustar o desenho antes de adicionar novas camadas.

## V1.3 - Fixtures Reais por Tipo

Status: concluida.

Objetivo: criar uma suite pequena, objetiva e confiavel de specs parecidas com trabalho real.

Motivacao:

- revelar edge cases;
- mostrar ruido;
- testar DX;
- expor falso positivo;
- validar severidade;
- validar se os paths dos findings ajudam uma pessoa real.

Fixtures entregues em `examples/real-world`:

- `legacy-api-incomplete.sdd.yaml`: API legada com contrato incompleto;
- `event-versioning-gap.sdd.yaml`: evento sem regra de versionamento;
- `workflow-step-gap.sdd.yaml`: workflow com transicoes, falhas e criterio de conclusao ausentes;
- `integration-runtime-gap.sdd.yaml`: integracao sem retry, timeout e erros esperados;
- `infra-no-rollback.sdd.yaml`: infra sem capacidade e rollback;
- `batch-no-idempotency.sdd.yaml`: batch sem idempotencia, reprocessamento e tratamento de falhas;
- `partial-squad-spec.sdd.yaml`: spec parcial de squad com comportamento UI incompleto;
- `malformed-enterprise-yaml.sdd.yaml`: YAML mal formado para exercitar parser/CLI.

Cada fixture invalida deve provar poucos erros por vez, para nao criar testes confusos.

Tambem entregue:

- testes de integracao para fixtures reais;
- asserts de `code`, `path` e `suggestion` para validar DX dos findings;
- teste de fixture YAML mal formada.

Validacao V1.3:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
77 passed
```

## V1.4 - Rule Catalog Formal

Status: concluida.

Objetivo: transformar o catalogo na fonte de verdade da engine.

Problema tratado:

- `rules.py`;
- docs;
- policies;
- scoring;
- validators;

podiam divergir com o tempo.

Direcao entregue:

- validator consulta catalogo;
- scoring consulta catalogo;
- policies sao testadas contra o catalogo;
- docs sao testadas contra o catalogo para regras de `spec_type`;
- CLI `explain` consulta catalogo;
- futuro MCP consulta catalogo.

Entregue:

- catalogo unico de regras em codigo;
- cada regra com:
  - code;
  - description;
  - default severity;
  - default impact;
  - default blocking;
  - area de score;
  - spec_type opcional;
  - perfil minimo;
  - rationale;
  - exemplos de reparo;
- policies testadas contra esse catalogo;
- scoring usando esse catalogo;
- CLI `sdd explain <rule_code>` usando esse catalogo;
- testes que falham se docs de `spec_type` ou policies divergirem do catalogo.

Validacao V1.4:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
84 passed
```

## V1.5 - CLI Operacional

Status: concluida.

Objetivo: transformar a engine de interessante para utilizavel diariamente.

Entregue:

- comando `sdd score`;
- comando `sdd explain` completo para uso operacional com output Markdown e JSON;
- mensagens amigaveis para erro de YAML/JSON;
- `--report-dir`;
- `--strict-exit-codes`;
- melhor saida quando arquivo nao existe;
- documentar exit codes;
- documentacao de uso da CLI;
- findings com path exato e sugestao acionavel;
- output pensado para leitura humana e automacao.

Criterios de qualidade:

- erro de parser deve explicar arquivo, linha/coluna quando disponivel e proximo passo;
- arquivo inexistente deve retornar mensagem clara e exit code de uso;
- `sdd explain <rule_code>` deve buscar metadados no catalogo;
- output JSON deve ser estavel para CI;
- Markdown deve ser legivel em review humano.

Validacao V1.5:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
92 passed
```

## V1.6 - Score e Governance

Status: concluida.

Objetivo: ajustar severidade, impacto, blocking e breakdown usando evidencias das fixtures reais.

Entregue:

- calibracao de penalidades por area usando `score_area` do catalogo;
- penalidades auditaveis com componentes de severidade, impacto e bloqueio;
- confidence calibrada por area da regra;
- relatorio Markdown e `sdd score` com score mais explicavel;
- testes que provam diferenca entre warning, erro bloqueante e erro estrutural.

Validacao V1.6:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
98 passed
```

## V1.7 - Policies por Perfil

Status: concluida.

Objetivo: fazer `lightweight`, `standard`, `strict` e `enterprise` dependerem claramente do catalogo.

Entregue:

- perfis resolvendo `enabled_rules` a partir de `minimum_profile` do catalogo;
- runner filtrando findings por regras habilitadas no perfil;
- teste de consistencia entre policy e catalogo;
- documentacao de quando usar cada perfil;
- garantia em teste de que `blocking_rules` pertencem as regras habilitadas do perfil;
- garantia em teste de que regras de perfil maior nao bloqueiam perfil menor por acidente.

Validacao V1.7:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
101 passed
```

## V1.8 - SARIF e CI

Status: concluida.

Objetivo: integrar findings com pipelines e ferramentas de code scanning.

Entregue:

- output SARIF;
- exemplo GitHub Actions;
- exemplo GitLab CI;
- documentacao de exit codes para pipeline;
- exemplos de artefatos JSON/Markdown/SARIF.

Validacao V1.8:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
104 passed
```

## V2 - Semantic Engine

Status: concluida.

Objetivo: validar coerencia logica, nao apenas consistencia estrutural.

Regra de seguranca mantida em todas as regras:

- sem inferencia subjetiva;
- sem LLM como juiz;
- sem embeddings/NLP como requisito para bloquear gate;
- regras logicas simples, testaveis e repetiveis.

Entregue em `validators/semantic_validator.py` (novas regras V2):

- `default_out_of_range`: campo com default abaixo do minimo ou acima do maximo declarado;
- `default_enum_mismatch`: campo com default fora do enum declarado;
- `orphan_state`: estado declarado em `contracts.workflow.states` que nao aparece em nenhuma transicao;
- `type_constraint_mismatch`: campo string com restricoes numericas (minimum/maximum) ou campo numerico com restricoes de string (min_length/max_length).

Regras existentes mantidas e testadas:

- `enum_mismatch`: valor de example.request fora do enum do campo;
- `invalid_range`: minimum > maximum em campo numerico;
- `flow_step_not_declared`: flow referencia step nao declarado no workflow;
- `unreachable_state`: transicao referencia estado nao declarado em states.

Fixtures novas:

- `examples/invalid-semantic-defaults.sdd.yaml`: default_out_of_range + default_enum_mismatch;
- `examples/invalid-workflow-orphan-state.sdd.yaml`: orphan_state;
- `examples/invalid-type-constraint.sdd.yaml`: type_constraint_mismatch.

Perfis atualizados:

- `standard.blocking_rules`: adicionado `type_constraint_mismatch`;
- `strict.blocking_rules`: adicionados `default_out_of_range`, `default_enum_mismatch`, `orphan_state`.

Validacao V2:

```bash
python -m pytest
```

Resultado atual conhecido:

```text
112 passed
```

## V3 - AI Readiness

Status: concluida.

Objetivo: avaliar seguranca para codegen e agentes de IA.

Regra estrategica mantida:

> A IA explica e sugere. A engine governa.

Entregue:

**`codegen_readiness_score`**

- `scoring/codegen_readiness.py` — `calculate_codegen_readiness(findings)`.
- Score 0–100 com label `READY / PARTIAL / INCOMPLETE / BLOCKED`.
- Penaliza findings que introduzem ambiguidade ou incompletude para geracao de codigo:
  placeholders, termos ambiguos, campos ausentes, exemplos genericos, conflitos semanticos.
- Campo `codegen_readiness: CodegenReadinessScore` adicionado a `ValidationReport`.
- Aparece em todos os outputs: Markdown, JSON, `sdd score`.

**Sugestoes de reparo**

- `ai/repair_suggestions.py` — `build_repair_suggestions(findings) -> list[RepairSuggestion]`.
- Cada sugestao: `finding_code`, `path`, `message`, `priority` (1=critico ate 4=baixo), `steps`, `rationale`.
- Steps compostos de `Finding.suggestion` + `RuleMetadata.repair_examples`.
- Deduplicacao por `(code, path)`. Ordenacao por prioridade.

**Prompt builder**

- `ai/prompt_builder.py` — `build_repair_prompt(report)` e `build_explain_prompt(report)`.
- `build_repair_prompt`: instrui o LLM a propor edits YAML/JSON minimos; gate declarado como imutavel.
- `build_explain_prompt`: instrui o LLM a explicar findings em linguagem simples sem alterar gate.

**CLI**

- `sdd repair-prompt <path> [--profile P] [--format markdown|json] [--output FILE]`.
- `sdd explain-findings <path> [--profile P] [--output FILE]`.
- `sdd score` exibe `Codegen Readiness: XX/100 (LABEL)`.

Validacao V3:

```bash
python -m pytest
```

Resultado:

```text
154 passed  (+24 em relacao a V2, +18 de V4/MCP incluidos)
```

Testes entregues:

- `tests/unit/test_codegen_readiness.py` — 7 casos.
- `tests/unit/test_repair_suggestions.py` — 9 casos.
- `tests/unit/test_prompt_builder.py` — 8 casos.

## V4 - Integracoes e MCP

Status: parcialmente concluida — MCP entregue.

Objetivo: expor a engine para agentes, IDEs e pipelines.

### MCP server

Entregue:

- `mcp/server.py` — FastMCP com 6 tools.
- Entry point `sdd-mcp` no `pyproject.toml`.
- Dependencia `mcp>=1.0.0` adicionada.
- Registro no Claude Code: `claude mcp add sdd-governance-engine -- sdd-mcp`.

| Tool | Entrada | Saida |
|---|---|---|
| `validate_spec` | path, profile? | report completo (gate, scores, findings, codegen_readiness) |
| `calculate_quality_score` | path, profile? | scores focados sem findings |
| `generate_review_report` | path, format?, profile? | Markdown ou JSON |
| `suggest_repairs` | path, profile? | lista priorizada de RepairSuggestion |
| `build_llm_repair_prompt` | path, profile? | prompt pronto (gate imutavel) |
| `detect_semantic_conflicts` | path, profile? | apenas findings semanticos/consistencia |

Testes entregues:

- `tests/unit/test_mcp_tools.py` — 18 casos cobrindo todos os 6 tools.

### Pendentes em V4

**GitHub Actions**

Arquivo a criar: `.github/workflows/sdd-validate.yml` (workflow_call reutilizavel).

Fluxo:
1. `pip install sdd-governance-engine`.
2. `sdd validate $spec --format sarif --output sdd-results.sarif`.
3. Upload SARIF via `github/codeql-action/upload-sarif`.
4. `sdd validate $spec` — exit code 1 bloqueia PR se gate BLOCKED.

Exit codes ja implementados no CLI: 0=APPROVED, 1=BLOCKED, 3=APPROVED_WITH_WARNINGS com `--strict-exit-codes`.

**GitLab CI**

Arquivo a criar: `integrations/gitlab/sdd-validate.gitlab-ci.yml`.
Mesmo fluxo do GitHub Actions; artefato publicado como `reports: sast:`.

**API HTTP**

Arquivos a criar: `api/__init__.py`, `api/app.py`, `api/routes.py`, `api/schemas.py`.
Entry point: `sdd-api = "sdd_governance_engine.api.app:main"`.
Stack: FastAPI + uvicorn (ja disponivel como dependencia transitiva do mcp).

Endpoints previstos:

| Metodo | Path | Retorno |
|---|---|---|
| POST | `/validate` | ValidationReport.to_dict() |
| POST | `/score` | scores focados |
| POST | `/repair` | lista de RepairSuggestion |
| POST | `/repair-prompt` | prompt string |
| POST | `/explain` | explain prompt string |

**Jira**

Arquivo a criar: `integrations/jira.py`.
Interface: `create_gate_issue(report, config) -> str`.
Chamado explicitamente pelo pipeline apos checar exit code — nao automatico pela engine.

**Slack / Teams**

Arquivos a criar: `integrations/slack.py`, `integrations/teams.py`.
Interface: `post_gate_notification(report, webhook_url) -> None`.

## V5 - Plataforma Enterprise

Status: nao iniciada. Nao iniciar antes de V4 estar completo.

Objetivo: evoluir de engine para plataforma.

Entregaveis futuros:

- dashboard (Next.js ou Streamlit);
- historico de revisoes com banco de dados (specs, revisions, findings);
- diff semantico entre revisoes;
- drift detection — comparar spec com OpenAPI gerado pelo framework;
- gestao de politicas customizadas;
- auditoria por spec e por usuario;
- compliance por dominio (perfis `fintech`, `healthcare`, `gdpr`).

## Sequencia recomendada — proximo passo

```
V4 restante (por impacto):
  1. GitHub Actions  — adocao imediata em pipelines existentes
  2. API HTTP        — desbloqueia qualquer toolchain sem MCP
  3. GitLab CI       — mesma logica, baixo esforco adicional
  4. Slack/Teams     — notificacao, menos de 1 dia
  5. Jira            — depende de credenciais, deixar por ultimo

V5 (em ordem):
  6. Historico de revisoes + banco
  7. Diff semantico
  8. Dashboard
  9. Drift detection
  10. Compliance por dominio
```
