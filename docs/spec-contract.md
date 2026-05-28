# Contrato de Spec SDD

Uma spec SDD deve ser tratada como contrato operacional, nao como texto livre. O contrato abaixo define o minimo para validacao robusta.

## Campos raiz

| Campo | Obrigatorio | Descricao |
|---|---:|---|
| `id` | Sim | Identificador estavel da spec |
| `title` | Sim | Nome humano da especificacao |
| `version` | Sim | Versao da spec |
| `spec_type` | Sim | Tipo: api, event, infra, batch, ui, workflow, migration, integration |
| `validation_profile` | Sim | lightweight, standard, strict, enterprise |
| `owner` | Sim | Pessoa, time ou sistema dono |
| `status` | Sim | draft, review, approved, deprecated |
| `summary` | Sim | Descricao objetiva do objetivo |
| `scope` | Sim | Escopo incluso e excluso |
| `requirements` | Sim | Requisitos rastreaveis |
| `contracts` | Contextual | APIs, eventos, schemas, comandos ou telas |
| `flows` | Contextual | Fluxos, estados e transicoes |
| `dependencies` | Contextual | Sistemas, servicos, pacotes ou times externos |
| `nfrs` | Contextual | Requisitos nao funcionais aplicaveis |
| `edge_cases` | Standard+ | Casos limite |
| `examples` | Standard+ | Exemplos concretos validaveis |
| `gate_policy` | Sim | Regras bloqueantes |
| `traceability` | Strict+ | Mapeamento requisito -> artefato |
| `versioning` | Enterprise | Compatibilidade e breaking changes |

## Regras de escrita

- Evitar linguagem vaga.
- Declarar comportamento para sucesso, erro e ausencia de dados.
- Declarar dependencias e status.
- Definir contratos com tipos, obrigatoriedade e exemplos.
- Definir outputs esperados.
- Documentar edge cases relevantes ao perfil.
- Garantir que exemplos batem com enums, schemas e fluxos.

## Perfis de validacao

O perfil define quais regras do catalogo ficam habilitadas, quais secoes sao exigidas e quais thresholds de score/confidence sao aplicados.

| Perfil | Quando usar | Rigor esperado |
|---|---|---|
| `lightweight` | Discovery, spike, MVP inicial e specs ainda incompletas | Valida contrato raiz, placeholders e linguagem vaga sem exigir contratos detalhados por tipo |
| `standard` | Feature comum pronta para implementacao | Exige contratos, exemplos, dependencias, edge cases e regras basicas por `spec_type` |
| `strict` | Fluxos criticos, integracoes sensiveis e automacao por IA | Exige rastreabilidade, NFRs, fluxos e regras de consistencia/governanca mais fortes |
| `enterprise` | Compliance, financeiro, auth, auditoria e mudancas reguladas | Exige versionamento, rollback, auditoria, observabilidade e compliance |

Uma regra so deve ser aplicada quando seu `minimum_profile` no catalogo for menor ou igual ao perfil da spec. Isso evita que regras enterprise bloqueiem specs `standard` por acidente.

## Exemplo minimo

```yaml
id: SDD-PAYMENTS-001
title: Create Payment API
version: 1.0.0
spec_type: api
validation_profile: strict
owner: payments-platform
status: review
summary: Create an API endpoint to register card payments.
```
