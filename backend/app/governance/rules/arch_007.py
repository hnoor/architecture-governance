from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_MESSAGE = (
    "External component '{source.name}' must not directly depend on "
    "internal component '{target.name}'. External access must enter "
    "the architecture through the API layer."
)


def check_arch_007(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-007: External Boundary Violation

    Rule metadata, source tag, allowed target tag, relationship type,
    and violation message are loaded from YAML configuration.

    External components may access the internal architecture only
    through the configured API-layer target.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-007",
    )

    rule_name = config.get(
        "name",
        "External Boundary Violation",
    )

    severity = config.get(
        "severity",
        "HIGH",
    )

    rule_type = config.get(
        "type",
        "external_boundary",
    )

    if rule_type != "external_boundary":
        raise ValueError(
            "ARCH-007 type must be 'external_boundary'."
        )

    # ---------------------------------------------------------
    # Source configuration
    # ---------------------------------------------------------

    source_config = config.get(
        "source",
        {},
    )

    source_tag = source_config.get(
        "tag",
        "External",
    )

    if not isinstance(source_tag, str):
        raise ValueError(
            "ARCH-007 source.tag must be a string."
        )

    # ---------------------------------------------------------
    # Allowed target configuration
    # ---------------------------------------------------------

    allowed_target_config = config.get(
        "allowed_target",
        {},
    )

    allowed_target_tag = allowed_target_config.get(
        "tag",
        "API Layer",
    )

    if not isinstance(allowed_target_tag, str):
        raise ValueError(
            "ARCH-007 allowed_target.tag must be a string."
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
            "ARCH-007 relationship.type must be 'dependency'."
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
            "ARCH-007 message must be a string."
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

        # Rule applies only to configured external sources.
        if not source.has_tag(
            source_tag
        ):
            continue

        # External -> configured API boundary is permitted.
        if target.has_tag(
            allowed_target_tag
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