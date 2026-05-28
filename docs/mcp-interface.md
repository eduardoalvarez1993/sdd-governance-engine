# MCP Interface

O MCP server expor a engine para IDEs, agentes e ferramentas como Claude Code.

## Ferramentas previstas

| Tool | Entrada | Saida |
|---|---|---|
| `validate_spec` | spec path ou conteudo | report estruturado |
| `calculate_quality_score` | spec path ou conteudo | scores |
| `detect_semantic_conflicts` | spec path ou conteudo | findings semanticos |
| `check_traceability` | spec path ou conteudo | gaps de cobertura |
| `generate_review_report` | spec path ou conteudo | markdown/json |
| `suggest_repairs` | spec + findings | sugestoes de alteracao |

## Contrato de resposta

```json
{
  "gate": "BLOCKED",
  "quality_score": 82,
  "confidence": {
    "deterministic_confidence": 88,
    "semantic_confidence": 84,
    "implementation_confidence": 80,
    "automation_confidence": 76
  },
  "findings": []
}
```

## Regra de seguranca

O MCP nao deve deixar o LLM decidir sozinho se uma spec critica esta aprovada. A ferramenta retorna a decisao da engine e o modelo apenas explica ou propõe reparos.

