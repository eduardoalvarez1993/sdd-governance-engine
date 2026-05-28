# Catalogo de Regras

Cada regra deve ter codigo estavel, severidade padrao, impacto padrao, perfil minimo e criterio de bloqueio.

Fonte atual em codigo: `src/sdd_governance_engine/rules.py`.

O catalogo minimo da V1.2b centraliza:

- `code`;
- `description`;
- `default_severity`;
- `default_impact`;
- `default_blocking`;
- `score_area`;
- `spec_type` opcional;
- `minimum_profile`;
- `rationale`;
- `repair_examples`.

Os validators devem criar findings a partir do catalogo para evitar divergencia de metadados. O scoring tambem deve resolver a area de pontuacao a partir desse catalogo.

Na V1.4, o catalogo passou a ser tratado como contrato formal:

- toda regra deve declarar metadados suficientes para explicar a decisao;
- policies devem referenciar apenas codigos existentes no catalogo;
- docs devem listar as regras de `spec_type`;
- CLI `sdd explain <rule_code>` deve consultar o catalogo.

## Estrutura

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `missing_required_field` | Campo obrigatorio ausente | lightweight | Sim |
| `invalid_spec_type` | Tipo de spec nao suportado | lightweight | Sim |
| `invalid_validation_profile` | Perfil inexistente | lightweight | Sim |
| `empty_section` | Secao obrigatoria vazia | standard | Depende |

## Placeholders

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `placeholder_detected` | TODO, TBD, lorem ipsum ou equivalente | lightweight | Sim |
| `generic_example_detected` | Exemplo generico sem valor operacional | standard | Sim |
| `boilerplate_content_detected` | Conteudo copiado sem adaptacao | standard | Depende |

## Ambiguidade

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `ambiguous_term` | Termo vago em secao relevante | lightweight | Depende |
| `ambiguous_retry_policy` | Retry sem criterio exato | standard | Depende |
| `ambiguous_error_handling` | Erro sem resposta definida | standard | Sim |
| `deterministic_failure` | Possibilidade de implementacoes divergentes | standard | Sim |

## Semantica

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `semantic_conflict` | Regras contraditorias | strict | Sim |
| `enum_mismatch` | Valor fora de enum | strict | Sim |
| `invalid_range` | Range impossivel ou conflitante | strict | Sim |
| `unreachable_state` | Estado declarado mas inalcanavel | strict | Sim |
| `impossible_output` | Output nao derivavel dos inputs/fluxo | strict | Sim |

## Dependencias

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `missing_dependency` | Dependencia usada mas nao declarada | standard | Sim |
| `unapproved_dependency` | Dependencia sem status approved | strict | Sim |
| `circular_dependency` | Dependencia circular | strict | Sim |
| `dependency_version_missing` | Versao minima ausente | enterprise | Depende |

## Rastreabilidade

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `missing_traceability` | Requisito sem mapeamento | strict | Depende |
| `orphan_contract` | Contrato sem requisito associado | enterprise | Depende |
| `coverage_gap` | Requisito sem evidencia de cobertura | enterprise | Sim |

## Spec-Type Rules

| Codigo | Tipo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|---|
| `missing_api_endpoint_method` | api | Metodo HTTP ausente | standard | Sim |
| `missing_api_endpoint_path` | api | Path do endpoint ausente | standard | Sim |
| `missing_api_endpoint_responses` | api | Responses ausentes | standard | Sim |
| `missing_api_success_response` | api | Status code de sucesso ausente | standard | Sim |
| `missing_api_error_response` | api | Status code de erro ausente | standard | Sim |
| `missing_api_request_fields` | api | Campos obrigatorios sem definicao | standard | Sim |
| `missing_event_topic` | event | Topico do evento ausente | standard | Sim |
| `missing_event_payload` | event | Payload do evento ausente | standard | Sim |
| `missing_event_producer` | event | Producer do evento ausente | standard | Sim |
| `missing_event_consumers` | event | Consumers do evento ausentes | standard | Sim |
| `missing_event_versioning` | event | Regra de versionamento ausente | standard | Sim |
| `missing_migration_rollback_plan` | migration | Plano de rollback ausente | standard | Sim |
| `missing_migration_data_impact` | migration | Impacto de dados ausente | standard | Sim |
| `missing_migration_compatibility` | migration | Compatibilidade ausente | standard | Sim |
| `missing_migration_execution_strategy` | migration | Estrategia de execucao ausente | standard | Sim |
| `missing_migration_post_validation` | migration | Validacao pos-migracao ausente | standard | Sim |
| `missing_ui_target` | ui | Tela ou componente alvo ausente | standard | Sim |
| `missing_ui_visual_states` | ui | Estados visuais ausentes | standard | Sim |
| `missing_ui_user_events` | ui | Eventos de usuario ausentes | standard | Sim |
| `missing_ui_error_states` | ui | Estados de erro ausentes | standard | Sim |
| `missing_ui_responsive_behavior` | ui | Comportamento responsivo ausente | standard | Nao |
| `missing_workflow_steps` | workflow | Steps ausentes | standard | Sim |
| `missing_workflow_states` | workflow | Estados ausentes | standard | Sim |
| `missing_workflow_transitions` | workflow | Transicoes ausentes | standard | Sim |
| `missing_workflow_known_failures` | workflow | Falhas conhecidas ausentes | standard | Sim |
| `missing_workflow_completion_criteria` | workflow | Criterio de conclusao ausente | standard | Sim |
| `orphan_state` | workflow | Estado declarado sem nenhuma transicao | strict | Sim |
| `missing_integration_source_system` | integration | Sistema origem ausente | standard | Sim |
| `missing_integration_target_system` | integration | Sistema destino ausente | standard | Sim |
| `missing_integration_io_contract` | integration | Contrato de entrada/saida ausente | standard | Sim |
| `missing_integration_retry_strategy` | integration | Estrategia de retry ausente | standard | Sim |
| `missing_integration_timeout` | integration | Timeout ausente | standard | Sim |
| `missing_integration_error_handling` | integration | Erros esperados ausentes | standard | Sim |
| `missing_infra_target_resource` | infra | Recurso alvo ausente | standard | Sim |
| `missing_infra_environment` | infra | Ambiente ausente | standard | Sim |
| `missing_infra_security` | infra | Requisitos de seguranca ausentes | standard | Sim |
| `missing_infra_capacity` | infra | Requisitos de capacidade ausentes | standard | Sim |
| `missing_infra_rollback` | infra | Rollback ou reversao ausente | standard | Sim |
| `missing_batch_schedule_window` | batch | Janela de execucao ausente | standard | Sim |
| `missing_batch_input` | batch | Entrada ausente | standard | Sim |
| `missing_batch_output` | batch | Saida ausente | standard | Sim |
| `missing_batch_idempotency` | batch | Idempotencia ausente | standard | Sim |
| `missing_batch_reprocessing` | batch | Reprocessamento ausente | standard | Sim |
| `missing_batch_failure_handling` | batch | Tratamento de falhas ausente | standard | Sim |

## Evolucao

| Codigo | Descricao | Perfil minimo | Bloqueante |
|---|---|---|---|
| `breaking_change_undeclared` | Mudanca destrutiva nao declarada | enterprise | Sim |
| `rollback_missing` | Plano de reversao ausente | enterprise | Sim |
| `backward_compatibility_unknown` | Compatibilidade nao definida | enterprise | Sim |
