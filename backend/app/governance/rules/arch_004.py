from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


LAYER_ORDER = {
    "ui layer": 1,
    "api layer": 2,
    "service layer": 3,
    "persistence layer": 4,
}


def get_layer(component) -> tuple[str, int] | None:
    """
    Determine the governed architectural layer of a component
    using its tags.
    """

    for tag in component.tags:
        normalized_tag = tag.strip().lower()

        if normalized_tag in LAYER_ORDER:
            return normalized_tag, LAYER_ORDER[normalized_tag]

    return None


def check_arch_004(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-004: Layering Violation

    Dependencies must not travel upward through the layer hierarchy.

    Layer order:

        UI -> API -> Service -> Persistence

    Same-layer dependencies and downward dependencies are allowed.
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

        source_layer = get_layer(source)
        target_layer = get_layer(target)

        # Ignore components not participating in the governed
        # layered architecture.
        if source_layer is None or target_layer is None:
            continue

        source_layer_name, source_level = source_layer
        target_layer_name, target_level = target_layer

        # Same-layer dependency.
        if target_level == source_level:
            continue

        # Dependency toward a lower layer.
        if target_level > source_level:
            continue

        # target_level < source_level means an upward dependency.
        violations.append(
            GovernanceViolation(
                rule_id="ARCH-004",
                severity="HIGH",
                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,
                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,
                message=(
                    f"Layering violation: component "
                    f"'{source.name}' in layer "
                    f"'{source_layer_name}' depends on "
                    f"'{target.name}' in higher layer "
                    f"'{target_layer_name}'. "
                    f"Dependencies must not travel upward "
                    f"through the architectural layers."
                ),
            )
        )

    return violations