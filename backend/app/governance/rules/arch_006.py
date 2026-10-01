from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_MESSAGE = (
    "Component '{source.name}' is orphaned because it has no incoming "
    "or outgoing dependencies."
)


def check_arch_006(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-006: Orphan Component

    Rule metadata, dependency conditions, relationship type,
    and violation message are loaded from YAML configuration.

    A component is orphaned when it has the configured number
    of incoming and outgoing dependencies.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-006",
    )

    rule_name = config.get(
        "name",
        "Orphan Component",
    )

    severity = config.get(
        "severity",
        "LOW",
    )

    rule_type = config.get(
        "type",
        "orphan_component",
    )

    if rule_type != "orphan_component":
        raise ValueError(
            "ARCH-006 type must be 'orphan_component'."
        )

    #---------------------------------------------------------
    # Scope configuration
    #---------------------------------------------------------

    scope = config.get(
        "scope",
        {},
    )

    leaf_elements_only = scope.get(
        "leaf_elements_only",
        True,
    )

    if not isinstance(
        leaf_elements_only,
        bool,
    ):
        raise ValueError(
            "ARCH-006 scope.leaf_elements_only "
            "must be a boolean."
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
            "ARCH-006 relationship.type must be 'dependency'."
        )

    # ---------------------------------------------------------
    # Condition configuration
    # ---------------------------------------------------------

    condition = config.get(
        "condition",
        {},
    )

    expected_incoming = condition.get(
        "incoming_dependencies",
        0,
    )

    expected_outgoing = condition.get(
        "outgoing_dependencies",
        0,
    )

    if not isinstance(expected_incoming, int):
        raise ValueError(
            "ARCH-006 condition.incoming_dependencies "
            "must be an integer."
        )

    if not isinstance(expected_outgoing, int):
        raise ValueError(
            "ARCH-006 condition.outgoing_dependencies "
            "must be an integer."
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
            "ARCH-006 message must be a string."
        )

    # ---------------------------------------------------------
    # Count incoming and outgoing dependencies
    # ---------------------------------------------------------
    
    incoming_counts: dict[str, int] = {
        component.id: 0
        for component in architecture.components
    }

    outgoing_counts: dict[str, int] = {
        component.id: 0
        for component in architecture.components
    }

    parent_ids = {
        component.parent_id
        for component in architecture.components
        if component.parent_id is not None
    }

    for relationship in architecture.relationships:

        if relationship.source_id in outgoing_counts:
            outgoing_counts[
                relationship.source_id
            ] += 1

        if relationship.target_id in incoming_counts:
            incoming_counts[
                relationship.target_id
            ] += 1

    violations: list[GovernanceViolation] = []

    # ---------------------------------------------------------
    # Evaluate components
    # ---------------------------------------------------------

    for component in architecture.components:

        if (
            leaf_elements_only
            and component.id in parent_ids
        ):
            continue

        incoming = incoming_counts[
            component.id
        ]

        outgoing = outgoing_counts[
            component.id
        ]

        if (
            incoming != expected_incoming
            or outgoing != expected_outgoing
        ):
            continue

        # create violation...

        message = message_template.format(
            source=component,
        )

        violations.append(
            GovernanceViolation(
                rule_id=rule_id,
                name=rule_name,
                severity=severity,

                source_id=component.id,
                source_name=component.name,
                source_tags=component.tags,

                # ARCH-006 is a component-level rule.
                # The current GovernanceViolation model requires
                # target fields, so the orphan component is used
                # as both source and target.
                target_id=component.id,
                target_name=component.name,
                target_tags=component.tags,

                message=message,
            )
        )

    return violations