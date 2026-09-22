from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_MESSAGE = (
    "Service component '{source.name}' must not directly depend on "
    "service component '{target.name}'. Direct service-to-service "
    "dependencies are prohibited by the architecture policy."
)


def check_arch_010(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-010: Forbidden Direct Service-to-Service Dependency

    Rule ID, rule name, severity, source/target tags,
    relationship type, and violation message are loaded
    from YAML configuration.

    Direct calls without configuration continue to work using
    defaults matching ARCH-010.yml.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-010",
    )

    rule_name = config.get(
        "name",
        "Forbidden Direct Service-to-Service Dependency",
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
            "ARCH-010 type must be 'forbidden_dependency'."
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
        "Service Layer",
    )

    target_tag = target_config.get(
        "tag",
        "Service Layer",
    )

    if not isinstance(source_tag, str):
        raise ValueError(
            "ARCH-010 source.tag must be a string."
        )

    if not isinstance(target_tag, str):
        raise ValueError(
            "ARCH-010 target.tag must be a string."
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
            "ARCH-010 relationship.type must be 'dependency'."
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
            "ARCH-010 message must be a string."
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
                name=rule_name,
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