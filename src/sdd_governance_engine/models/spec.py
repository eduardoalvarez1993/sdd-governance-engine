from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class ValidationProfile(StrEnum):
    LIGHTWEIGHT = "lightweight"
    STANDARD = "standard"
    STRICT = "strict"
    ENTERPRISE = "enterprise"


class SpecType(StrEnum):
    API = "api"
    EVENT = "event"
    INFRA = "infra"
    BATCH = "batch"
    UI = "ui"
    WORKFLOW = "workflow"
    MIGRATION = "migration"
    INTEGRATION = "integration"


@dataclass(frozen=True)
class ValidationContext:
    data: dict[str, Any]
    source_path: str
    profile: str
    spec_type: str
    policy: dict[str, Any] = field(default_factory=dict)

    @property
    def spec_id(self) -> str:
        return str(self.data.get("id", "UNKNOWN"))

    @property
    def spec_title(self) -> str:
        return str(self.data.get("title", "Untitled SDD Spec"))

