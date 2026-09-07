from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


def check_arch_006(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-006: Orphan Component

    A component is considered orphaned when it has:
        - zero incoming dependencies, and
        - zero outgoing dependencies.
    """

    violations = []

    incoming_counts: dict[str, int] = {
        component.id: 0
        for component in architecture.components
    }

    outgoing_counts: dict[str, int] = {
        component.id: 0
        for component in architecture.components
    }

    for relationship in architecture.relationships:

        if relationship.source_id in outgoing_counts:
            outgoing_counts[relationship.source_id] += 1

        if relationship.target_id in incoming_counts:
            incoming_counts[relationship.target_id] += 1

    for component in architecture.components:

        incoming = incoming_counts[component.id]
        outgoing = outgoing_counts[component.id]

        if incoming != 0 or outgoing != 0:
            continue

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-006",
                severity="MEDIUM",
                source_id=component.id,
                source_name=component.name,
                source_tags=component.tags,

                # GovernanceViolation currently requires target fields.
                # For a component-level violation, the component itself
                # is used as the target until the report model is expanded.
                target_id=component.id,
                target_name=component.name,
                target_tags=component.tags,

                message=(
                    f"Component '{component.name}' is orphaned "
                    f"because it has no incoming or outgoing "
                    f"dependencies."
                ),
            )
        )

    return violations