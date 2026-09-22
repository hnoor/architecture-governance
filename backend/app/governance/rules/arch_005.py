from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_MESSAGE = (
    "API component '{source.name}' must not directly depend on "
    "database '{target.name}'. Database access must occur through "
    "an application or service layer."
)


def check_arch_005(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-005: API to Database Dependency Prohibited

    Rule metadata, governed source/target tags, relationship type,
    and violation message are loaded from YAML configuration.

    Direct calls without configuration continue to work using
    defaults matching ARCH-005.yml.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-005",
    )
    name = config.get(
        "name",
        "API to Database Dependency Prohibited",
    )
    
    severity = config.get(
        "severity",
        "HIGH",
    )

    rule_type = config.get(
        "type",
        "forbidden_dependency",
    )

    if rule_type != "forbidden_dependency":
        raise ValueError(
            "ARCH-005 type must be 'forbidden_dependency'."
        )

    # ---------------------------------------------------------
    # Source / target configuration
    # ---------------------------------------------------------

    source_config = config.get(
        "source",
        {},
    )

    target_config = config.get(
        "target",
        {},
    )

    source_tag = source_config.get(
        "tag",
        "API Layer",
    )

    target_tag = target_config.get(
        "tag",
        "Database",
    )

    if not isinstance(source_tag, str):
        raise ValueError(
            "ARCH-005 source.tag must be a string."
        )

    if not isinstance(target_tag, str):
        raise ValueError(
            "ARCH-005 target.tag must be a string."
        )

    # ---------------------------------------------------------
    # Relationship configuration
    # ---------------------------------------------------------

    relationship_config = config.get(
        "relationship",
        {},
    )

    relationship_type = relationship_config.get(
        "type",
        "dependency",
    )

    if relationship_type != "dependency":
        raise ValueError(
            "ARCH-005 relationship.type must be 'dependency'."
        )

    # ---------------------------------------------------------
    # Message configuration
    # ---------------------------------------------------------

    message_template = config.get(
        "message",
        DEFAULT_MESSAGE,
    )

    if not isinstance(message_template, str):
        raise ValueError(
            "ARCH-005 message must be a string."
        )

    violations: list[GovernanceViolation] = []

    # ---------------------------------------------------------
    # Evaluate relationships
    # ---------------------------------------------------------

    for relationship in architecture.relationships:

        source = architecture.get_component(
            relationship.source_id
        )

        target = architecture.get_component(
            relationship.target_id
        )

        if source is None or target is None:
            continue

        if not source.has_tag(
            source_tag
        ):
            continue

        if not target.has_tag(
            target_tag
        ):
            continue

        message = message_template.format(
            source=source,
            target=target,
        )

        violations.append(
            GovernanceViolation(
                rule_id=rule_id,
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