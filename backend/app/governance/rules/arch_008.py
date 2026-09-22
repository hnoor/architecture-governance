from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


DEFAULT_MESSAGE = (
    "Dependency path beginning at '{source.name}' has depth {actual_depth}. "
    "The maximum permitted dependency depth is {max_depth}."
    "Path: '{path}'"
)


def check_arch_008(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-008: Maximum Dependency Depth

    Rule ID, rule name, severity, maximum depth, relationship type,
    and violation message are loaded from YAML configuration.

    Dependency depth is measured as the number of directed edges
    in the longest simple dependency path.

    Cycles are not repeatedly traversed because ARCH-002 is
    responsible for circular-dependency detection.
    """

    config = config or {}

    # ---------------------------------------------------------
    # Rule metadata
    # ---------------------------------------------------------

    rule_id = config.get(
        "id",
        "ARCH-008",
    )

    rule_name = config.get(
        "name",
        "Maximum Dependency Depth",
    )

    severity = config.get(
        "severity",
        "MEDIUM",
    )

    rule_type = config.get(
        "type",
        "maximum_dependency_depth",
    )

    if rule_type != "maximum_dependency_depth":
        raise ValueError(
            "ARCH-008 type must be 'maximum_dependency_depth'."
        )

    # ---------------------------------------------------------
    # Threshold configuration
    # ---------------------------------------------------------

    threshold_config = config.get(
        "threshold",
        {},
    )

    max_depth = threshold_config.get(
        "max",
        4,
    )

    if not isinstance(max_depth, int):
        raise ValueError(
            "ARCH-008 threshold.max must be an integer."
        )

    if max_depth < 0:
        raise ValueError(
            "ARCH-008 threshold.max must not be negative."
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
            "ARCH-008 relationship.type must be 'dependency'."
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
            "ARCH-008 message must be a string."
        )

    # ---------------------------------------------------------
    # Build dependency graph
    # ---------------------------------------------------------

    graph: dict[str, list[str]] = {
        component.id: []
        for component in architecture.components
    }

    for relationship in architecture.relationships:

        if (
            relationship.source_id in graph
            and relationship.target_id in graph
        ):
            graph[
                relationship.source_id
            ].append(
                relationship.target_id
            )

    # ---------------------------------------------------------
    # Longest simple dependency path
    # ---------------------------------------------------------

    def longest_path_from(
        node_id: str,
        current_path: list[str],
    ) -> list[str]:
        """
        Return the longest simple dependency path beginning
        at node_id.

        Nodes already present in current_path are ignored so
        circular dependencies cannot cause infinite recursion.
        """

        longest_path = current_path.copy()

        for target_id in graph.get(
            node_id,
            [],
        ):

            # ARCH-002 owns circular-dependency detection.
            if target_id in current_path:
                continue

            candidate_path = longest_path_from(
                target_id,
                current_path + [target_id],
            )

            if len(candidate_path) > len(
                longest_path
            ):
                longest_path = candidate_path

        return longest_path

    violations: list[GovernanceViolation] = []

    # ---------------------------------------------------------
    # Evaluate every component
    # ---------------------------------------------------------

    for component in architecture.components:

        longest_path = longest_path_from(
            component.id,
            [component.id],
        )

        # Depth is measured in edges rather than components.
        actual_depth = len(longest_path) - 1

        if actual_depth <= max_depth:
            continue

        target = architecture.get_component(
            longest_path[-1]
        )

        if target is None:
            continue

        path_names: list[str] = []

        for component_id in longest_path:

            path_component = architecture.get_component(
                component_id
            )

            if path_component is not None:
                path_names.append(
                    path_component.name
                )

        path_description = " → ".join(
            path_names
        )

        message = message_template.format(
            source=component,
            target=target,
            actual_depth=actual_depth,
            max_depth=max_depth,
            path=path_description,
        )

        violations.append(
            GovernanceViolation(
                rule_id=rule_id,
                name=rule_name,
                severity=severity,

                source_id=component.id,
                source_name=component.name,
                source_tags=component.tags,

                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,

                message=message,
            )
        )

    return violations