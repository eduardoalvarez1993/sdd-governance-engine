# Arquitetura do SDD Governance Engine

## Visao

O SDD Governance Engine e um specification compiler com governanca semantica. Ele recebe uma especificacao estruturada e produz uma decisao auditavel: aprovada, aprovada com alertas ou bloqueada.

## Pipeline

```text
1. Ingestion
2. Parsing
3. Normalization
4. AST / IR build
5. Structural validation
6. Semantic validation
7. Cross validation
8. Governance policy evaluation
9. Scoring and confidence
10. Report generation
11. Optional repair suggestions
```

## Componentes

### Parser Layer

Responsavel por ler YAML, JSON ou Markdown estruturado e produzir um objeto intermediario normalizado.

Modulos previstos:

- `yaml_parser`
- `json_parser`
- `markdown_parser`
- `frontmatter_reader`
- `ast_builder`
- `spec_nodes`

### Core Domain

Define entidades centrais usadas por toda a engine.

Entidades:

- `SpecDocument`
- `SpecSection`
- `Requirement`
- `Dependency`
- `Flow`
- `State`
- `Rule`
- `Finding`
- `ValidationReport`
- `GateDecision`
- `ConfidenceScore`

### Validation Layer

Executa validacoes isoladas e testaveis.

Familias:

- estrutura;
- placeholders;
- ambiguidade;
- determinismo;
- dependencias;
- cross validation;
- NFRs;
- rastreabilidade;
- versionamento;
- breaking changes.

### Semantic Engine

Valida coerencia logica, nao apenas presenca de campos.

Capacidades:

- contradicoes;
- enums incompatveis;
- ranges invalidos;
- estados inalcanaveis;
- fluxos impossiveis;
- dependencias circulares;
- outputs nao derivaveis;
- exemplos divergentes do contrato.

### Governance Engine

Aplica politicas de aprovacao.

Responsabilidades:

- resolver perfil de validacao;
- aplicar regras bloqueantes;
- calcular impacto;
- resolver severidade;
- decidir gate final;
- produzir trilha de auditoria.

### Scoring Engine

Gera pontuacoes numericas.

Scores:

- `quality_score`;
- `deterministic_confidence`;
- `semantic_confidence`;
- `implementation_confidence`;
- `automation_confidence`;
- `traceability_score`;
- `codegen_readiness_score`.

### AI Assistance Layer

Camada opcional, nao bloqueante por si so.

Usos:

- explicar findings;
- sugerir reparos;
- gerar diff proposto da spec;
- avaliar linguagem natural com mais contexto;
- preparar prompts especializados para subagents.

### Interfaces

- CLI para uso local e CI.
- JSON para integracoes.
- Markdown para humanos.
- MCP server para IDEs e agentes.
- API para plataforma enterprise.

## Decisoes de design

1. Validators nao decidem aprovacao final.
2. Regras criticas devem ser deterministicamente testaveis.
3. Findings devem ter codigo estavel.
4. Toda regra bloqueante deve apontar evidencia.
5. Perfis ajustam rigor, mas nao mudam o significado da regra.
6. A engine deve ser extensivel por dominio sem virar um conjunto de ifs soltos.
7. A IA pode sugerir, mas nao substituir a politica de gate.

