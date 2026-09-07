from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


def check_arch_005(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-005: API to Database Dependency Prohibited

    API-layer components must not directly depend on
    database components.
    """

    violations = []

    for relationship in architecture.relationships:

        source = architecture.get_component(
            relationship.source_id
        )

        target = architecture.get_component(
            relationship.target_id
        )

        if source is None or target is None:
            continue

        if not source.has_tag("API Layer"):
            continue

        if not target.has_tag("Database"):
            continue

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-005",
                severity="HIGH",
                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,
                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,
                message=(
                    f"API component '{source.name}' must not "
                    f"directly depend on database '{target.name}'. "
                    f"Database access must occur through an "
                    f"application or service layer."
                ),
            )
        )

    return violations