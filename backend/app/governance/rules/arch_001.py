from dataclasses import dataclass

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation

@dataclass
class Violation:
    """
    Represents an ARCH-001 governance violation.
    """

    rule_id: str
    severity: str

    source_id: str
    source_name: str
    source_tags: list[str]

    target_id: str
    target_name: str
    target_tags: list[str]

    message: str


def check_arch_001(
    architecture: Architecture,
) -> list[GovernanceViolation]:
    """
    ARCH-001

    Web applications must not have a direct dependency
    on databases.

    Source:
        webApp

    Target:
        database
    """

    violations: list[GovernanceViolation] = []

    for relationship in architecture.relationships:

        source = architecture.get_component(
            relationship.source_id
        )

        target = architecture.get_component(
            relationship.target_id
        )

        if source is None or target is None:
            continue

        # Check source semantic type.
        if not source.has_tag("WebApp"):
            continue

        # Check target semantic type.
        if not target.has_tag("Database"):
            continue

        violations.append(
            GovernanceViolation(
                rule_id="ARCH-001",
                severity="HIGH",

                source_id=source.id,
                source_name=source.name,
                source_tags=source.tags,

                target_id=target.id,
                target_name=target.name,
                target_tags=target.tags,

                message=(
                    f"Web application '{source.name}' "
                    f"has a direct dependency on database "
                    f"'{target.name}'. Web applications must "
                    f"access persistence through an appropriate "
                    f"API or application layer."
                ),
            )
        )

    return violations