from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


def check_arch_010(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-010: Forbidden Direct Service-to-Service Dependency

    Service-layer components must not directly depend on
    other service-layer components.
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

        if not source.has_tag("Service Layer"):
            continue

        if not target.has_tag("Service Layer"):
            continue

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-010",
                severity="HIGH",
                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,
                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,
                message=(
                    f"Service component '{source.name}' must not "
                    f"directly depend on service component "
                    f"'{target.name}'. Direct service-to-service "
                    f"dependencies are prohibited by the "
                    f"architecture policy."
                ),
            )
        )

    return violations