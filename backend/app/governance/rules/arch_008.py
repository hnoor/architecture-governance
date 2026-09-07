from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


MAX_DEPENDENCY_DEPTH = 4


def check_arch_008(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-008: Maximum Dependency Depth

    The maximum permitted directed dependency depth is four edges.

    Depth is measured as the number of relationships in a dependency
    path, not the number of components.

    Cycles are not traversed repeatedly because circular dependencies
    are governed independently by ARCH-002.
    """

    graph: dict[str, list[str]] = {
        component.id: []
        for component in architecture.components
    }

    for relationship in architecture.relationships:
        if (
            relationship.source_id in graph
            and relationship.target_id in graph
        ):
            graph[relationship.source_id].append(
                relationship.target_id
            )

    def longest_path_from(
        node_id: str,
        current_path: list[str],
    ) -> list[str]:
        """
        Return the longest simple dependency path starting
        from node_id.

        Nodes already in the current path are ignored so that
        circular dependencies do not cause infinite traversal.
        """

        longest_path = current_path.copy()

        for target_id in graph.get(node_id, []):

            # ARCH-002 is responsible for cycles.
            if target_id in current_path:
                continue

            candidate_path = longest_path_from(
                target_id,
                current_path + [target_id],
            )

            if len(candidate_path) > len(longest_path):
                longest_path = candidate_path

        return longest_path

    violations = []

    for component in architecture.components:

        longest_path = longest_path_from(
            component.id,
            [component.id],
        )

        # Number of edges = number of nodes - 1.
        depth = len(longest_path) - 1

        if depth <= MAX_DEPENDENCY_DEPTH:
            continue

        target = architecture.get_component(
            longest_path[-1]
        )

        if target is None:
            continue

        path_names = []

        for component_id in longest_path:
            path_component = architecture.get_component(
                component_id
            )

            if path_component is not None:
                path_names.append(path_component.name)

        path_description = " → ".join(path_names)

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-008",
                severity="MEDIUM",
                source_id=component.id,
                source_name=component.name,
                source_tags=component.tags,
                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,
                message=(
                    f"Dependency path beginning at "
                    f"'{component.name}' has depth {depth}. "
                    f"The maximum permitted dependency depth is "
                    f"{MAX_DEPENDENCY_DEPTH}. "
                    f"Path: {path_description}"
                ),
            )
        )

    return violations