from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation


# Inspect the architecture and return findings for cycles in the dependency graph.
def check_arch_002(
    architecture: Architecture,
    config: dict[str, Any] | None = None,
) -> list[GovernanceViolation]:
    """
    ARCH-002

    Detect circular dependencies in the architecture.

    A circular dependency exists when a directed path
    can eventually return to its starting component.
    """
    config = config or {}

    id = config.get("id", "ARCH-002")
    name = config.get("name", "Circular Dependency Prohibited")

    severity = config.get("severity", "HIGH")

    message_template = config.get(
        "message",
        ("Circular dependency detected among components:'{cycle}'."),
    )

    violations: list[GovernanceViolation] = []

    graph: dict[str, list[str]] = {}

    # Create an adjacency list for every component, including isolated ones.
    for component in architecture.components:
        graph[component.id] = []

    # Add directed edges to the dependency graph.
    for relationship in architecture.relationships:
        graph[relationship.source_id].append(relationship.target_id)

    visited: set[str] = set()
    recursion_stack: set[str] = set()

    # Follow dependencies depth first; a return to the active path identifies a cycle.
    def find_cycle(
        node_id: str,
        path: list[str],
    ) -> list[str] | None:

        visited.add(node_id)
        recursion_stack.add(node_id)
        path.append(node_id)

        # Follow outgoing edges to find a return to the active path.
        for neighbour_id in graph.get(node_id, []):
            if neighbour_id not in visited:
                cycle = find_cycle(
                    neighbour_id,
                    path,
                )

                if cycle:
                    return cycle

            elif neighbour_id in recursion_stack:
                cycle_start = path.index(neighbour_id)

                return path[cycle_start:] + [neighbour_id]

        path.pop()
        recursion_stack.remove(node_id)

        return None

    # Start a search in each unvisited part of the graph.
    for component_id in graph:
        if component_id in visited:
            continue

        cycle = find_cycle(
            component_id,
            [],
        )

        if cycle:
            component_names = []

            # Resolve cycle IDs to component names for the violation message.
            for component_id in cycle:
                component = architecture.get_component(component_id)

                if component:
                    component_names.append(component.name)

            cycle_description = " → ".join(component_names)

            first_component = architecture.get_component(cycle[0])

            last_component = architecture.get_component(cycle[1])

            assert first_component is not None
            assert last_component is not None

            message = message_template.format(
                cycle=cycle_description,
            )

            violations.append(
                GovernanceViolation(
                    rule_id=id,
                    name=name,
                    severity=severity,
                    source_id=first_component.id,
                    source_name=first_component.name,
                    source_tags=first_component.tags,
                    target_id=last_component.id,
                    target_name=last_component.name,
                    target_tags=last_component.tags,
                    message=message,
                )
            )

    return violations
