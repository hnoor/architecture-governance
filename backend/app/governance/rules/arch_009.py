from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


MAX_SERVICE_DEPENDENTS = 1


def check_arch_009(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-009: Shared Database Dependency

    A database may be directly depended on by no more than
    one service-layer component.
    """

    violations = []

    database_dependents: dict[str, list[str]] = {}

    for component in architecture.components:
        if component.has_tag("Database"):
            database_dependents[component.id] = []

    for relationship in architecture.relationships:

        source = architecture.get_component(
            relationship.source_id
        )

        target = architecture.get_component(
            relationship.target_id
        )

        if source is None or target is None:
            continue

        if not source.has_tag("Service Layer"):
            continue

        if not target.has_tag("Database"):
            continue

        if target.id not in database_dependents:
            continue

        database_dependents[target.id].append(
            source.id
        )

    for database_id, dependent_ids in database_dependents.items():

        # Count distinct service components only.
        distinct_dependents = list(
            dict.fromkeys(dependent_ids)
        )

        dependent_count = len(distinct_dependents)

        if dependent_count <= MAX_SERVICE_DEPENDENTS:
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

        dependent_names = []

        for component_id in distinct_dependents:
            component = architecture.get_component(
                component_id
            )

            if component is not None:
                dependent_names.append(component.name)

        services_description = ", ".join(
            dependent_names
        )

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-009",
                severity="HIGH",
                source_id=first_service.id,
                source_name=first_service.name,
                source_tags=first_service.tags,
                target_id=database.id,
                target_name=database.name,
                target_tags=database.tags,
                message=(
                    f"Database '{database.name}' is directly "
                    f"depended on by {dependent_count} service "
                    f"components. The maximum permitted number "
                    f"is {MAX_SERVICE_DEPENDENTS}. "
                    f"Services: {services_description}"
                ),
            )
        )

    return violations