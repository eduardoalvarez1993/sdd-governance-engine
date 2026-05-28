# Modelo de Scoring

O score deve ser explicavel, ponderado por perfil e sempre acompanhado dos findings que causaram perda de pontos.

## Quality Score

Total: 100 pontos.

| Area | Peso | Exemplos |
|---|---:|---|
| Estrutura e completude | 30 | campos obrigatorios, secoes, dependencias |
| Clareza e determinismo | 25 | ambiguidade, exemplos, comportamento esperado |
| Semantica e consistencia | 25 | contradicoes, enums, fluxos, ranges |
| Governanca e readiness | 20 | rastreabilidade, gate policy, codegen readiness |

Cada finding desconta pontos de uma unica area, definida pelo Rule Catalog.

Componentes de penalidade:

| Componente | LOW | MEDIUM | HIGH | CRITICAL |
|---|---:|---:|---:|---:|
| Severidade | -1 | -3 | -5 | -10 |
| Impacto | 0 | -1 | -2 | -5 |

Findings bloqueantes adicionam `-2` pontos. O relatorio de score expõe `area`, `severity_points`, `impact_points` e `blocking_points` para tornar a conta auditavel.

## Confidence Scores

| Score | Pergunta |
|---|---|
| `deterministic_confidence` | Ha risco de duas implementacoes divergirem? |
| `semantic_confidence` | As regras sao logicamente coerentes? |
| `implementation_confidence` | Um time conseguiria implementar sem perguntas abertas? |
| `automation_confidence` | Um agente de IA poderia gerar codigo com seguranca? |

A confidence e calibrada pela area da regra:

- `structure`: reduz principalmente implementation e automation.
- `determinism`: reduz deterministic, implementation e automation.
- `consistency`: reduz semantic e automation.
- `governance`: reduz semantic e automation.

## Thresholds recomendados

| Perfil | Quality minimo | Confidence minimo |
|---|---:|---:|
| lightweight | 60 | 60 |
| standard | 75 | 75 |
| strict | 85 | 85 |
| enterprise | 90 | 90 |

## Gate final

```text
APPROVED:
  sem findings bloqueantes
  quality >= threshold
  confidence >= threshold

APPROVED_WITH_WARNINGS:
  sem findings bloqueantes
  scores aceitaveis
  existem findings nao criticos

BLOCKED:
  qualquer finding bloqueante
  qualquer finding CRITICAL
  ou score abaixo do threshold
```
