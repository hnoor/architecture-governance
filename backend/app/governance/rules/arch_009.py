from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_MESSAGE = (
    "Database '{target.name}' is directly depended on by "
    "{actual_count} service components. The maximum permitted "
    "number is {max_count}."
    " Services: {services}"
)


def check_arch_009(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-009: Shared Database Dependency

    Rule ID, rule name, severity, source/target tags,
    threshold, relationship type, and violation message
    are loaded from YAML configuration.

    A database may be directly depended on by no more than
    the configured number of service-layer components.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-009",
    )

    rule_name = config.get(
        "name",
        "Shared Database Dependency",
    )

    severity = config.get(
        "severity",
        "HIGH",
    )

    rule_type = config.get(
        "type",
        "shared_database_dependency",
    )

    if rule_type != "shared_database_dependency":
        raise ValueError(
            "ARCH-009 type must be "
            "'shared_database_dependency'."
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
        "Database",
    )

    if not isinstance(source_tag, str):
        raise ValueError(
            "ARCH-009 source.tag must be a string."
        )

    if not isinstance(target_tag, str):
        raise ValueError(
            "ARCH-009 target.tag must be a string."
        )

    # ---------------------------------------------------------
    # Threshold configuration
    # ---------------------------------------------------------

    threshold_config = config.get(
        "threshold",
        {},
    )

    max_dependents = threshold_config.get(
        "max_service_dependents",
        1,
    )

    if not isinstance(max_dependents, int):
        raise ValueError(
            "ARCH-009 threshold.max_service_dependents "
            "must be an integer."
        )

    if max_dependents < 0:
        raise ValueError(
            "ARCH-009 threshold.max_service_dependents "
            "must not be negative."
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
            "ARCH-009 relationship.type must be 'dependency'."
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
            "ARCH-009 message must be a string."
        )

    # ---------------------------------------------------------
    # Collect database dependents
    # ---------------------------------------------------------

    database_dependents: dict[str, list[str]] = {}

    for component in architecture.components:

        if component.has_tag(
            target_tag
        ):
            database_dependents[
                component.id
            ] = []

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

        if target.id not in database_dependents:
            continue

        database_dependents[
            target.id
        ].append(
            source.id
        )

    violations: list[GovernanceViolation] = []

    # ---------------------------------------------------------
    # Evaluate databases
    # ---------------------------------------------------------

    for (
        database_id,
        dependent_ids,
    ) in database_dependents.items():

        # Count distinct service components only.
        distinct_dependents = list(
            dict.fromkeys(
                dependent_ids
            )
        )

        actual_count = len(
            distinct_dependents
        )

        if actual_count <= max_dependents:
            continue

        database = architecture.get_component(
            database_id
        )

        if database is None:
            continue

        first_service = architecture.get_component(
            distinct_dependents[0]
        )

        if first_service is None:
            continue

        dependent_names: list[str] = []

        for component_id in distinct_dependents:

            component = architecture.get_component(
                component_id
            )

            if component is not None:
                dependent_names.append(
                    component.name
                )

        services_description = ", ".join(
            dependent_names
        )

        message = message_template.format(
            source=first_service,
            target=database,
            actual_count=actual_count,
            max_count=max_dependents,
            services=services_description,
        )

        violations.append(
            GovernanceViolation(
                rule_id=rule_id,
                name=rule_name,
                severity=severity,

                source_id=first_service.id,
                source_name=first_service.name,
                source_tags=first_service.tags,

                target_id=database.id,
                target_name=database.name,
                target_tags=database.tags,

                message=message,
            )
        )

    return violations