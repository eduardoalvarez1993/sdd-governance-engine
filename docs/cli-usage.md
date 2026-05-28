# CLI Usage

Interface prevista para validacao local, CI e automacoes.

## Comandos

```bash
sdd validate path/to/spec.yaml
sdd score path/to/spec.yaml
sdd explain semantic_conflict
sdd repair-prompt path/to/spec.yaml
sdd explain-findings path/to/spec.yaml
```

Use `sdd --help` para listar comandos e `sdd <comando> --help` para ver as flags aceitas por cada comando.

## `sdd validate`

Executa pipeline completo.

Saidas:

- exit code `0`: aprovado;
- exit code `1`: bloqueado por gate;
- exit code `2`: erro de uso, parsing ou arquivo invalido;
- exit code `3`: aprovado com warnings quando `--strict-exit-codes` estiver habilitado.

Exemplo:

```bash
sdd validate examples/payment-api.sdd.yaml --profile strict --format markdown
sdd validate examples/payment-api.sdd.yaml --format json --report-dir reports
sdd validate examples/payment-api.sdd.yaml --format sarif --output reports/payment-api.sarif
```

`--output` grava em um arquivo especifico. `--report-dir` cria um arquivo com nome derivado da spec, por exemplo `payment-api.sdd.sdd-report.md`.

`--strict-exit-codes` diferencia specs aprovadas com warnings:

- `0`: aprovado sem findings;
- `1`: bloqueado por gate;
- `2`: erro de uso, parsing ou arquivo invalido;
- `3`: aprovado com warnings.

Sem `--strict-exit-codes`, specs aprovadas com warnings continuam retornando `0`, a menos que `--fail-on-warning` seja usado.

## `sdd score`

Calcula score, confidence e codegen readiness sem renderizar o relatorio completo.

```bash
sdd score examples/payment-api.sdd.yaml
sdd score examples/payment-api.sdd.yaml --format json
sdd score examples/payment-api.sdd.yaml --profile strict --strict-exit-codes
```

Saidas:

- `text`: resumo para leitura humana;
- `json`: payload estavel para CI e automacoes.

## `sdd explain`

Consulta o catalogo de regras.

```bash
sdd explain missing_api_endpoint_method
sdd explain missing_api_endpoint_method --format json
```

O comando mostra severidade, impacto, criterio de bloqueio, area de score, `spec_type`, perfil minimo, rationale e exemplos de reparo.

## `sdd repair-prompt`

Gera um prompt pronto para LLM com os findings da spec e instrucoes para propor edicoes minimas em YAML/JSON.

```bash
sdd repair-prompt examples/payment-api.sdd.yaml
sdd repair-prompt examples/payment-api.sdd.yaml --profile strict
sdd repair-prompt examples/payment-api.sdd.yaml --format json
sdd repair-prompt examples/payment-api.sdd.yaml --output reports/payment-api-repair-prompt.md
```

Principio importante: o prompt declara que o gate e decisao da engine. O LLM pode sugerir reparos, mas nao sobrescreve a decisao de governanca.

Saidas:

- `markdown`: prompt legivel para uso direto com LLM;
- `json`: payload estavel com prompt e sugestoes de reparo.

## `sdd explain-findings`

Gera um prompt de explicacao em linguagem simples para os findings da spec.

```bash
sdd explain-findings examples/payment-api.sdd.yaml
sdd explain-findings examples/payment-api.sdd.yaml --profile strict
sdd explain-findings examples/payment-api.sdd.yaml --output reports/payment-api-explain-findings.md
```

Use este comando quando quiser que um LLM explique os problemas encontrados sem pedir alteracoes automaticas.

## Formatos

- `markdown`: leitura humana em `sdd validate`.
- `json`: CI/CD e MCP em `sdd validate`, `sdd score`, `sdd explain` e `sdd repair-prompt`.
- `sarif`: code scanning em GitHub/GitLab em `sdd validate`.
- `text`: resumo humano em `sdd score`.

Artefatos recomendados para CI:

- Markdown para revisao humana.
- JSON para automacoes e dashboards.
- SARIF para code scanning e anotacoes em pull requests.

## Flags

| Flag | Descricao |
|---|---|
| `--profile` | Sobrescreve perfil declarado na spec em `validate`, `score`, `repair-prompt` e `explain-findings` |
| `--format` | Controla formato de saida em `validate`, `score`, `explain` e `repair-prompt` |
| `--output` | Caminho de saida em `validate`, `repair-prompt` e `explain-findings` |
| `--report-dir` | Diretorio para salvar relatorio com nome derivado da spec em `validate` |
| `--fail-on-warning` | Trata warnings como falha em `validate` |
| `--strict-exit-codes` | Retorna `3` para aprovado com warnings em `validate` e `score` |
