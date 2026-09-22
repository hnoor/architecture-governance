from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_LAYERS = [
    {"name": "UI Layer", "level": 1},
    {"name": "API Layer", "level": 2},
    {"name": "Service Layer", "level": 3},
    {"name": "Persistence Layer", "level": 4},
]


DEFAULT_MESSAGE = (
    "Layering violation: "
    "Component '{source.name}' in layer '{source_layer}' must not depend on "
    "component '{target.name}' in higher layer '{target_layer}'. "
    "Dependencies must not travel upward through the architectural layers."
)


def build_layer_order(
    layers: list[dict[str, Any]],
) -> dict[str, int]:
    """
    Convert the YAML layer configuration into a normalized lookup.

    Example:

        [
            {"name": "UI Layer", "level": 1},
            {"name": "API Layer", "level": 2},
        ]

    becomes:

        {
            "ui layer": 1,
            "api layer": 2,
        }
    """

    layer_order: dict[str, int] = {}

    for layer in layers:
        name = layer.get("name")
        level = layer.get("level")

        if not isinstance(name, str):
            raise ValueError(
                "ARCH-004 layer name must be a string."
            )

        if not isinstance(level, int):
            raise ValueError(
                f"ARCH-004 layer '{name}' must have an integer level."
            )

        layer_order[name.strip().lower()] = level

    return layer_order


def get_layer(
    component,
    layer_order: dict[str, int],
) -> tuple[str, int] | None:
    """
    Determine the governed architectural layer of a component
    from its tags using the YAML-defined layer hierarchy.
    """

    for tag in component.tags:
        normalized_tag = tag.strip().lower()

        if normalized_tag in layer_order:
            return (
                normalized_tag,
                layer_order[normalized_tag],
            )

    return None


def check_arch_004(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-004: Layering Violation

    Rule metadata, layer ordering, constraint behaviour and
    violation message are loaded from the YAML configuration.

    Direct calls without configuration continue to work by
    using defaults matching ARCH-004.yml.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-004",
    )

    severity = config.get(
        "severity",
        "HIGH",
    )
    name = config.get(
        "name",
        "Layering Violation",
    )
    # Loaded for completeness even though the executable
    # algorithm is already associated with ARCH-004.
    rule_type = config.get(
        "type",
        "layering_constraint",
    )

    if rule_type != "layering_constraint":
        raise ValueError(
            "ARCH-004 type must be 'layering_constraint'."
        )

    # ---------------------------------------------------------
    # Layer configuration
    # ---------------------------------------------------------

    layers = config.get(
        "layers",
        DEFAULT_LAYERS,
    )

    if not isinstance(layers, list):
        raise ValueError(
            "ARCH-004 'layers' must be a list."
        )

    layer_order = build_layer_order(
        layers
    )

    # ---------------------------------------------------------
    # Constraint configuration
    # ---------------------------------------------------------

    constraint = config.get(
        "constraint",
        {},
    )

    prohibit_upward_dependencies = constraint.get(
        "prohibit_upward_dependencies",
        True,
    )

    allow_same_layer_dependencies = constraint.get(
        "allow_same_layer_dependencies",
        True,
    )

    allow_downward_dependencies = constraint.get(
        "allow_downward_dependencies",
        True,
    )

    # ---------------------------------------------------------
    # Message template
    # ---------------------------------------------------------

    message_template = config.get(
        "message",
        DEFAULT_MESSAGE,
    )

    violations: list[GovernanceViolation] = []

    # ---------------------------------------------------------
    # Evaluate relationships
    # ---------------------------------------------------------

    for relationship in architecture.relationships:

        source = architecture.get_component(
            relationship.source_id
        )

        target = architecture.get_component(
            relationship.target_id
        )

        if source is None or target is None:
            continue

        source_layer = get_layer(
            source,
            layer_order,
        )

        target_layer = get_layer(
            target,
            layer_order,
        )

        # Components without a configured layer are outside
        # ARCH-004's scope.
        if source_layer is None or target_layer is None:
            continue

        (
            source_layer_name,
            source_level,
        ) = source_layer

        (
            target_layer_name,
            target_level,
        ) = target_layer

        is_violation = False

        # Same-layer dependency.
        if target_level == source_level:
            if not allow_same_layer_dependencies:
                is_violation = True

        # Downward dependency.
        elif target_level > source_level:
            if not allow_downward_dependencies:
                is_violation = True

        # Upward dependency.
        elif target_level < source_level:
            if prohibit_upward_dependencies:
                is_violation = True

        if not is_violation:
            continue

        message = message_template.format(
            source=source,
            target=target,
            source_layer=source_layer_name,
            target_layer=target_layer_name,
        )

        violations.append(
            GovernanceViolation(
                rule_id=rule_id,
                name=name,
                severity=severity,

                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,

                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,

                message=message,
            )
        )

    return violations