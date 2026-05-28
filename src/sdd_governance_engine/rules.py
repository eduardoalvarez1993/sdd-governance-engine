from dataclasses import dataclass, field

from sdd_governance_engine.models.finding import Finding, Impact, Severity


VALIDATION_PROFILES = ("lightweight", "standard", "strict", "enterprise")
LIGHTWEIGHT_RULES = {
    "ambiguous_term",
    "invalid_spec_type",
    "invalid_validation_profile",
    "missing_required_field",
    "placeholder_detected",
}
STRICT_RULES = {
    "default_enum_mismatch",
    "default_out_of_range",
    "enum_mismatch",
    "flow_step_not_declared",
    "invalid_range",
    "orphan_state",
    "semantic_conflict",
    "traceability_unknown_requirement",
    "unapproved_dependency",
    "unreachable_state",
}
ENTERPRISE_RULES = {
    "breaking_change_undeclared",
    "coverage_gap",
    "dependency_version_missing",
    "orphan_contract",
    "rollback_missing",
}


@dataclass(frozen=True)
class RuleMetadata:
    code: str
    description: str
    default_severity: Severity
    default_impact: Impact
    default_blocking: bool
    score_area: str
    spec_type: str | None = None
    minimum_profile: str = "standard"
    rationale: str = ""
    repair_examples: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.minimum_profile == "standard":
            if self.code in LIGHTWEIGHT_RULES:
                object.__setattr__(self, "minimum_profile", "lightweight")
            elif self.code in STRICT_RULES:
                object.__setattr__(self, "minimum_profile", "strict")
            elif self.code in ENTERPRISE_RULES:
                object.__setattr__(self, "minimum_profile", "enterprise")
        if self.minimum_profile not in VALIDATION_PROFILES:
            raise ValueError(f"Invalid minimum_profile for {self.code}: {self.minimum_profile}")
        if not self.rationale:
            object.__setattr__(
                self,
                "rationale",
                f"{self.description} This keeps validation deterministic and auditable.",
            )
        if not self.repair_examples:
            object.__setattr__(self, "repair_examples", (f"Review and fix `{self.code}` evidence.",))


RULE_CATALOG: dict[str, RuleMetadata] = {
    "ambiguous_error_handling": RuleMetadata(
        code="ambiguous_error_handling",
        description="Error handling is not deterministic.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="determinism",
    ),
    "ambiguous_term": RuleMetadata(
        code="ambiguous_term",
        description="Spec contains vague or open-ended language.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.MEDIUM,
        default_blocking=False,
        score_area="determinism",
    ),
    "breaking_change_undeclared": RuleMetadata(
        code="breaking_change_undeclared",
        description="Breaking change is not explicitly declared.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="governance",
    ),
    "circular_dependency": RuleMetadata(
        code="circular_dependency",
        description="Dependency graph contains a cycle.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
    ),
    "coverage_gap": RuleMetadata(
        code="coverage_gap",
        description="Requirement does not have enough coverage evidence.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
    ),
    "default_enum_mismatch": RuleMetadata(
        code="default_enum_mismatch",
        description="Field default value is not in the declared enum.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
        rationale="A default that violates its own enum constraint makes the spec self-contradictory and will generate invalid data at runtime.",
        repair_examples=("Set the default to one of the declared enum values, or remove the default.",),
    ),
    "default_out_of_range": RuleMetadata(
        code="default_out_of_range",
        description="Field default value falls outside the declared minimum/maximum range.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
        rationale="A default that violates its own range constraint is a self-contradictory spec — the field can never be valid at its default.",
        repair_examples=("Adjust the default to be within [minimum, maximum], or correct the range bounds.",),
    ),
    "dependency_version_missing": RuleMetadata(
        code="dependency_version_missing",
        description="Dependency does not declare a minimum version.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.MEDIUM,
        default_blocking=False,
        score_area="governance",
    ),
    "deterministic_failure": RuleMetadata(
        code="deterministic_failure",
        description="Spec can lead to divergent implementations.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="determinism",
    ),
    "enum_mismatch": RuleMetadata(
        code="enum_mismatch",
        description="Value does not match a declared enum.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "example_field_not_declared": RuleMetadata(
        code="example_field_not_declared",
        description="Example uses a request field not declared in the contract.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "example_status_code_not_declared": RuleMetadata(
        code="example_status_code_not_declared",
        description="Example expects a status code not declared in responses.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "failed_cross_validation": RuleMetadata(
        code="failed_cross_validation",
        description="Spec failed a cross-validation rule.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "flow_step_not_declared": RuleMetadata(
        code="flow_step_not_declared",
        description="Flow references a step that is not declared in the workflow contract.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "generic_example_detected": RuleMetadata(
        code="generic_example_detected",
        description="Example is generic and does not prove operational behavior.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.MEDIUM,
        default_blocking=True,
        score_area="determinism",
    ),
    "invalid_range": RuleMetadata(
        code="invalid_range",
        description="Declared range is impossible or contradictory.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "invalid_requirement": RuleMetadata(
        code="invalid_requirement",
        description="Requirement has an invalid structure.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
    ),
    "invalid_spec_type": RuleMetadata(
        code="invalid_spec_type",
        description="Spec type is not supported.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="structure",
    ),
    "invalid_validation_profile": RuleMetadata(
        code="invalid_validation_profile",
        description="Validation profile is not supported.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="structure",
    ),
    "missing_api_endpoint_method": RuleMetadata(
        code="missing_api_endpoint_method",
        description="API spec does not declare the endpoint HTTP method.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="api",
    ),
    "missing_api_endpoint_path": RuleMetadata(
        code="missing_api_endpoint_path",
        description="API spec does not declare the endpoint path.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="api",
    ),
    "missing_api_endpoint_responses": RuleMetadata(
        code="missing_api_endpoint_responses",
        description="API spec does not declare endpoint responses.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="api",
    ),
    "missing_api_error_response": RuleMetadata(
        code="missing_api_error_response",
        description="API spec does not declare an error status code.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="api",
    ),
    "missing_api_request_fields": RuleMetadata(
        code="missing_api_request_fields",
        description="API spec has required request fields without field definitions.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="api",
    ),
    "missing_api_success_response": RuleMetadata(
        code="missing_api_success_response",
        description="API spec does not declare a success status code.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="api",
    ),
    "missing_batch_failure_handling": RuleMetadata(
        code="missing_batch_failure_handling",
        description="Batch spec does not declare failure handling.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="batch",
    ),
    "missing_batch_idempotency": RuleMetadata(
        code="missing_batch_idempotency",
        description="Batch spec does not declare idempotency behavior.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="batch",
    ),
    "missing_batch_input": RuleMetadata(
        code="missing_batch_input",
        description="Batch spec does not declare input.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="batch",
    ),
    "missing_batch_output": RuleMetadata(
        code="missing_batch_output",
        description="Batch spec does not declare output.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="batch",
    ),
    "missing_batch_reprocessing": RuleMetadata(
        code="missing_batch_reprocessing",
        description="Batch spec does not declare reprocessing behavior.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="batch",
    ),
    "missing_batch_schedule_window": RuleMetadata(
        code="missing_batch_schedule_window",
        description="Batch spec does not declare an execution window.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="batch",
    ),
    "missing_event_consumers": RuleMetadata(
        code="missing_event_consumers",
        description="Event spec does not declare consumers.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="event",
    ),
    "missing_event_payload": RuleMetadata(
        code="missing_event_payload",
        description="Event spec does not declare payload fields.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="event",
    ),
    "missing_event_producer": RuleMetadata(
        code="missing_event_producer",
        description="Event spec does not declare a producer.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="event",
    ),
    "missing_event_topic": RuleMetadata(
        code="missing_event_topic",
        description="Event spec does not declare a topic.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="event",
    ),
    "missing_event_versioning": RuleMetadata(
        code="missing_event_versioning",
        description="Event spec does not declare a versioning rule.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="event",
    ),
    "missing_infra_capacity": RuleMetadata(
        code="missing_infra_capacity",
        description="Infra spec does not declare capacity requirements.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="infra",
    ),
    "missing_infra_environment": RuleMetadata(
        code="missing_infra_environment",
        description="Infra spec does not declare target environment.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="infra",
    ),
    "missing_infra_rollback": RuleMetadata(
        code="missing_infra_rollback",
        description="Infra spec does not declare rollback or reversal behavior.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="governance",
        spec_type="infra",
    ),
    "missing_infra_security": RuleMetadata(
        code="missing_infra_security",
        description="Infra spec does not declare security requirements.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="infra",
    ),
    "missing_infra_target_resource": RuleMetadata(
        code="missing_infra_target_resource",
        description="Infra spec does not declare the target resource.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="infra",
    ),
    "missing_integration_error_handling": RuleMetadata(
        code="missing_integration_error_handling",
        description="Integration spec does not declare expected errors.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="integration",
    ),
    "missing_integration_io_contract": RuleMetadata(
        code="missing_integration_io_contract",
        description="Integration spec does not declare input/output contract.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="integration",
    ),
    "missing_integration_retry_strategy": RuleMetadata(
        code="missing_integration_retry_strategy",
        description="Integration spec does not declare retry strategy.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="integration",
    ),
    "missing_integration_source_system": RuleMetadata(
        code="missing_integration_source_system",
        description="Integration spec does not declare source system.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="integration",
    ),
    "missing_integration_target_system": RuleMetadata(
        code="missing_integration_target_system",
        description="Integration spec does not declare target system.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="integration",
    ),
    "missing_integration_timeout": RuleMetadata(
        code="missing_integration_timeout",
        description="Integration spec does not declare timeout.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="integration",
    ),
    "missing_migration_compatibility": RuleMetadata(
        code="missing_migration_compatibility",
        description="Migration spec does not declare compatibility constraints.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="migration",
    ),
    "missing_migration_data_impact": RuleMetadata(
        code="missing_migration_data_impact",
        description="Migration spec does not declare data impact.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="migration",
    ),
    "missing_migration_execution_strategy": RuleMetadata(
        code="missing_migration_execution_strategy",
        description="Migration spec does not declare an execution strategy.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="migration",
    ),
    "missing_migration_post_validation": RuleMetadata(
        code="missing_migration_post_validation",
        description="Migration spec does not declare post-migration validation.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="migration",
    ),
    "missing_migration_rollback_plan": RuleMetadata(
        code="missing_migration_rollback_plan",
        description="Migration spec does not declare a rollback plan.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="governance",
        spec_type="migration",
    ),
    "missing_ui_error_states": RuleMetadata(
        code="missing_ui_error_states",
        description="UI spec does not declare error states.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="ui",
    ),
    "missing_ui_responsive_behavior": RuleMetadata(
        code="missing_ui_responsive_behavior",
        description="UI spec does not declare responsive behavior.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.MEDIUM,
        default_blocking=False,
        score_area="structure",
        spec_type="ui",
    ),
    "missing_ui_target": RuleMetadata(
        code="missing_ui_target",
        description="UI spec does not declare a target screen or component.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="ui",
    ),
    "missing_ui_user_events": RuleMetadata(
        code="missing_ui_user_events",
        description="UI spec does not declare user events.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="ui",
    ),
    "missing_ui_visual_states": RuleMetadata(
        code="missing_ui_visual_states",
        description="UI spec does not declare visual states.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="ui",
    ),
    "missing_workflow_completion_criteria": RuleMetadata(
        code="missing_workflow_completion_criteria",
        description="Workflow spec does not declare completion criteria.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="workflow",
    ),
    "missing_workflow_known_failures": RuleMetadata(
        code="missing_workflow_known_failures",
        description="Workflow spec does not declare known failures.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
        spec_type="workflow",
    ),
    "missing_workflow_states": RuleMetadata(
        code="missing_workflow_states",
        description="Workflow spec does not declare states.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="workflow",
    ),
    "missing_workflow_steps": RuleMetadata(
        code="missing_workflow_steps",
        description="Workflow spec does not declare steps.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="workflow",
    ),
    "missing_workflow_transitions": RuleMetadata(
        code="missing_workflow_transitions",
        description="Workflow spec does not declare transitions.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
        spec_type="workflow",
    ),
    "missing_dependency": RuleMetadata(
        code="missing_dependency",
        description="Used dependency is not declared.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
    ),
    "missing_required_field": RuleMetadata(
        code="missing_required_field",
        description="Required top-level field is missing or empty.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
    ),
    "missing_traceability": RuleMetadata(
        code="missing_traceability",
        description="Requirement is missing traceability mapping.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.HIGH,
        default_blocking=False,
        score_area="governance",
    ),
    "orphan_contract": RuleMetadata(
        code="orphan_contract",
        description="Contract does not map back to a requirement.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.HIGH,
        default_blocking=False,
        score_area="governance",
    ),
    "orphan_state": RuleMetadata(
        code="orphan_state",
        description="Workflow state is declared but appears in no transition.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
        spec_type="workflow",
        rationale="A state with no transitions is unreachable and untestable — two developers would implement incompatible handling for it.",
        repair_examples=("Add at least one transition with this state as 'from' or 'to', or remove it from states.",),
    ),
    "placeholder_detected": RuleMetadata(
        code="placeholder_detected",
        description="Spec contains placeholder content.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="structure",
    ),
    "required_field_not_declared": RuleMetadata(
        code="required_field_not_declared",
        description="Required request field is not declared in request fields.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
    "rollback_missing": RuleMetadata(
        code="rollback_missing",
        description="Rollback or reversal plan is missing.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="governance",
    ),
    "semantic_conflict": RuleMetadata(
        code="semantic_conflict",
        description="Spec contains contradictory rules.",
        default_severity=Severity.CRITICAL,
        default_impact=Impact.CRITICAL,
        default_blocking=True,
        score_area="consistency",
    ),
    "traceability_unknown_requirement": RuleMetadata(
        code="traceability_unknown_requirement",
        description="Traceability references a requirement that does not exist.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
    ),
    "type_constraint_mismatch": RuleMetadata(
        code="type_constraint_mismatch",
        description="Field type and declared constraints are incompatible.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
        rationale="A string field with numeric constraints (minimum/maximum) or a numeric field with string constraints (min_length/max_length) indicates a copy-paste error or misunderstanding that will cause runtime validation failures.",
        repair_examples=(
            "For string fields use 'min_length'/'max_length'. For numeric fields use 'minimum'/'maximum'.",
        ),
    ),
    "unknown_blocking_rule": RuleMetadata(
        code="unknown_blocking_rule",
        description="Gate policy references an unknown blocking rule.",
        default_severity=Severity.MEDIUM,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
    ),
    "unapproved_dependency": RuleMetadata(
        code="unapproved_dependency",
        description="Dependency is used without approved status.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="governance",
    ),
    "unreachable_state": RuleMetadata(
        code="unreachable_state",
        description="State is declared but cannot be reached.",
        default_severity=Severity.HIGH,
        default_impact=Impact.HIGH,
        default_blocking=True,
        score_area="consistency",
    ),
}

KNOWN_RULE_CODES = set(RULE_CATALOG)


def get_rule_metadata(code: str) -> RuleMetadata:
    return RULE_CATALOG[code]


def get_score_area(code: str, default: str = "consistency") -> str:
    metadata = RULE_CATALOG.get(code)
    return metadata.score_area if metadata else default


def get_rules_for_profile(profile: str) -> dict[str, RuleMetadata]:
    if profile not in VALIDATION_PROFILES:
        raise ValueError(f"Unknown validation profile: {profile}")
    max_index = VALIDATION_PROFILES.index(profile)
    return {
        code: metadata
        for code, metadata in RULE_CATALOG.items()
        if VALIDATION_PROFILES.index(metadata.minimum_profile) <= max_index
    }


def explain_rule(code: str) -> str:
    metadata = get_rule_metadata(code)
    spec_type = metadata.spec_type or "any"
    repair_examples = "\n".join(f"- {example}" for example in metadata.repair_examples)
    return "\n".join(
        [
            f"# {metadata.code}",
            "",
            metadata.description,
            "",
            f"- severity: {metadata.default_severity.value}",
            f"- impact: {metadata.default_impact.value}",
            f"- blocking: {str(metadata.default_blocking).lower()}",
            f"- score_area: {metadata.score_area}",
            f"- spec_type: {spec_type}",
            f"- minimum_profile: {metadata.minimum_profile}",
            "",
            "## Rationale",
            "",
            metadata.rationale,
            "",
            "## Repair examples",
            "",
            repair_examples,
        ]
    )


def build_finding(
    code: str,
    message: str,
    *,
    severity: Severity | None = None,
    impact: Impact | None = None,
    blocking: bool | None = None,
    path: str = "",
    evidence: str | None = None,
    suggestion: str | None = None,
) -> Finding:
    metadata = get_rule_metadata(code)
    return Finding(
        code=code,
        severity=severity or metadata.default_severity,
        impact=impact or metadata.default_impact,
        blocking=metadata.default_blocking if blocking is None else blocking,
        path=path,
        message=message,
        evidence=evidence,
        suggestion=suggestion,
    )
