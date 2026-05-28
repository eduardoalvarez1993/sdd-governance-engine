# Formato de Relatorio

## Markdown

```md
## Relatorio de Revisao SDD

Gate: BLOCKED
Quality Score: 72/100

| Regra | Status | Severidade | Impacto | Evidencia |
|---|---|---|---|---|
| semantic_conflict | FAIL | HIGH | CRITICAL | idade_minima conflita com idade_permitida |

Confidence:
- deterministic_confidence: 68
- semantic_confidence: 74
- implementation_confidence: 70
- automation_confidence: 62
```

## JSON

```json
{
  "spec_id": "SDD-PAYMENT-API",
  "gate": "BLOCKED",
  "quality_score": 72,
  "findings": [
    {
      "code": "semantic_conflict",
      "severity": "HIGH",
      "impact": "CRITICAL",
      "blocking": true,
      "path": "rules.age",
      "message": "Conflicting age rules detected."
    }
  ]
}
```

## Finding

Campos obrigatorios:

- `code`;
- `severity`;
- `impact`;
- `blocking`;
- `path`;
- `message`;
- `evidence`;
- `suggestion`;

