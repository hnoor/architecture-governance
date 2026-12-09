from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation
from app.governance.rule_definition import RuleDefinition
from app.governance.rule_loader import load_rule_definitions
from app.governance.rules.arch_001 import check_arch_001
from app.governance.rules.arch_002 import check_arch_002
from app.governance.rules.arch_003 import check_arch_003
from app.governance.rules.arch_004 import check_arch_004
from app.governance.rules.arch_005 import check_arch_005
from app.governance.rules.arch_006 import check_arch_006
from app.governance.rules.arch_007 import check_arch_007
from app.governance.rules.arch_008 import check_arch_008
from app.governance.rules.arch_009 import check_arch_009
from app.governance.rules.arch_010 import check_arch_010

RuleCheck = Callable[
    [
        Architecture,
        dict[str, Any] | None,
    ],
    list[GovernanceViolation],
]


RULE_IMPLEMENTATIONS: dict[
    str,
    RuleCheck,
] = {
    "ARCH-001": check_arch_001,
    "ARCH-002": check_arch_002,
    "ARCH-003": check_arch_003,
    "ARCH-004": check_arch_004,
    "ARCH-005": check_arch_005,
    "ARCH-006": check_arch_006,
    "ARCH-007": check_arch_007,
    "ARCH-008": check_arch_008,
    "ARCH-009": check_arch_009,
    "ARCH-010": check_arch_010,
}


# Pairs a validated rule definition with the Python check that executes it.
@dataclass(frozen=True)
class GovernanceRule:
    definition: RuleDefinition
    check: RuleCheck

    # Expose the configured rule ID for registry lookups.
    @property
    def rule_id(self) -> str:
        return self.definition.id

    # Read the rule's display name from its definition.
    @property
    def name(self) -> str:
        return self.definition.name

    # Read the configured severity used when reporting findings.
    @property
    def severity(self) -> str:
        return self.definition.severity

    # Read the definition's switch to determine whether the engine should run the check.
    @property
    def enabled(self) -> bool:
        return self.definition.enabled

    # Export the full definition as the configuration passed to its check.
    @property
    def config(self) -> dict[str, Any]:
        return self.definition.configuration()


# Build the executable rule registry using YAML definitions and Python rule implementations.
def build_rule_registry() -> tuple[GovernanceRule, ...]:
    """
    Build the executable rule registry using YAML definitions
    and Python rule implementations.
    """

    definitions = load_rule_definitions()

    registry = []

    # Pair each loaded definition with the check for its rule ID.
    for definition in definitions:
        implementation = RULE_IMPLEMENTATIONS.get(definition.id)

        if implementation is None:
            raise RuntimeError(f"No implementation registered for {definition.id}")

        registry.append(
            GovernanceRule(
                definition=definition,
                check=implementation,
            )
        )

    return tuple(registry)


RULE_REGISTRY = build_rule_registry()
