from dataclasses import dataclass
from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation

@dataclass
class Violation:
    """
    Represents an ARCH-001 governance violation.
    """

    source_id: str
    source_name: str
    source_tags: list[str]

    target_id: str
    target_name: str
    target_tags: list[str]

    message: str


def check_arch_001(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-001

    Web applications must not have a direct dependency
    on databases.

    Source:
        webApp

    Target:
        database
    """
    config = config or {}
    id = (
        config
        .get("rule_id", "ARCH-001")
    )
   
    severity = (
        config
        .get("severity", "HIGH")
    )

    name = (
        config
        .get("name", "UI to Database Dependency Prohibited")
    )
  
    source_tag = (
        config
        .get("source", {})
        .get("tag", "UI Layer")
    )

    target_tag = (
        config
        .get("target", {})
        .get("tag", "Database")
    )

    message_template = config.get(
        "message",
        (
            "UI component '{source.name}' must not directly depend on "
            "database '{target.name}'."
        ),
    )

    
    violations: list[GovernanceViolation] = []

    for relationship in architecture.relationships:

        source = architecture.get_component(
            relationship.source_id
        )

        target = architecture.get_component(
            relationship.target_id
        )

        if source is None or target is None:
            continue

        # Check source semantic type.
        if not source.has_tag(source_tag):
            continue

        # Check target semantic type.
        if not target.has_tag(target_tag):
            continue

        message = message_template.format(
                source=source,
                target=target,
            )
        
        violations.append(
            GovernanceViolation(
                rule_id=id,
                name=name,
                severity=severity,

                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,

                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,

                message=message,
            )
        )

    return violations