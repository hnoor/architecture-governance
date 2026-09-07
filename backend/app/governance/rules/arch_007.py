from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


def check_arch_007(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-007: External Boundary Violation

    Components tagged as external may access the internal
    architecture only through an API-layer component.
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

        # Rule applies only to external sources.
        if not source.has_tag("External"):
            continue

        # External -> API is permitted.
        if target.has_tag("API Layer"):
            continue

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-007",
                severity="HIGH",
                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,
                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,
                message=(
                    f"External component '{source.name}' must not "
                    f"directly depend on internal component "
                    f"'{target.name}'. External access must enter "
                    f"the architecture through the API layer."
                ),
            )
        )

    return violations