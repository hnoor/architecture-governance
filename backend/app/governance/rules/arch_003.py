from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


MAX_OUTGOING_DEPENDENCIES = 4


def check_arch_003(architecture: Architecture) -> list[GovernanceViolation]:
    """
    ARCH-003: Maximum Outgoing Dependencies

    A component must not have more than four outgoing
    architectural dependencies.
    """

    violations = []

    outgoing_dependencies: dict[str, list[str]] = {
        component.id: []
        for component in architecture.components
    }

    # Count outgoing dependencies for each architecture component.
    for relationship in architecture.relationships:
        if (
            relationship.source_id in outgoing_dependencies
            and architecture.get_component(relationship.target_id) is not None
        ):
            outgoing_dependencies[relationship.source_id].append(
                relationship.target_id
            )

    for component_id, target_ids in outgoing_dependencies.items():

        dependency_count = len(target_ids)

        if dependency_count <= MAX_OUTGOING_DEPENDENCIES:
            continue

        source = architecture.get_component(component_id)

        if source is None:
            continue

        # The violation model currently requires a target.
        # Use the first outgoing dependency as representative evidence.
        first_target = architecture.get_component(target_ids[0])

        if first_target is None:
            continue

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-003",
                severity="MEDIUM",
                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,
                target_id=first_target.id,
                target_name=first_target.name,
                target_tags=first_target.tags,
                message=(
                    f"Component '{source.name}' has "
                    f"{dependency_count} outgoing dependencies. "
                    f"The maximum permitted number is "
                    f"{MAX_OUTGOING_DEPENDENCIES}."
                ),
            )
        )

    return violations