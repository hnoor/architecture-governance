from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


MAX_OUTGOING_DEPENDENCIES = 4


def check_arch_003(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:

    config = config or {}
    id = (
            config
            .get("id","ARCH-003")
        )
       
    
    name = (
            config
            .get("name", "Maximum Outgoing Dependencies")
    )

    threshold = config.get(
        "threshold",
        {}
    )

    max_dependencies = threshold.get(
        "max",MAX_OUTGOING_DEPENDENCIES,
    )

    severity = config.get(
        "severity",
        "MEDIUM",
    )

    message_template = config.get(
        "message",
        (
            "Component '{source}' has {actual_count} outgoing dependencies, the maximum permitted number is {max_count}."
        ),
    )

    violations = []

    outgoing_dependencies: dict[
        str,
        list[str],
    ] = {
        component.id: []
        for component in architecture.components
    }

    for relationship in architecture.relationships:

        if (
            relationship.source_id
            in outgoing_dependencies
            and architecture.get_component(
                relationship.target_id
            )
            is not None
        ):
            outgoing_dependencies[
                relationship.source_id
            ].append(
                relationship.target_id
            )

    for (
        component_id,
        target_ids,
    ) in outgoing_dependencies.items():

        dependency_count = len(
            target_ids
        )

        if dependency_count <= max_dependencies:
            continue

        source = architecture.get_component(
            component_id
        )

        if source is None:
            continue

        first_target = architecture.get_component(
            target_ids[0]
        )

        if first_target is None:
            continue

        message = message_template.format(
                        source=source.name,
                        actual_count=dependency_count,
                        max_count=max_dependencies,
                    )
        violations.append(
            GovernanceViolation(
                rule_id=id,
                name=name,
                severity=severity,
                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,
                target_id=first_target.id,
                target_name=first_target.name,
                target_tags=first_target.tags,
                message=message,
            )
        )

    return violations