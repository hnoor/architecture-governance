from dataclasses import dataclass

from app.architecture.models import Architecture
from app.governance.rules.arch_001 import (
    Violation,
    check_arch_001,
)


@dataclass
class GovernanceResult:
    """
    Result of deterministic architecture governance validation.
    """

    status: str
    violations: list[Violation]

    @property
    def compliant(self) -> bool:
        return self.status == "PASS"


class GovernanceEngine:
    """
    Executes deterministic architecture governance rules.
    """

    def validate(
        self,
        architecture: Architecture,
    ) -> GovernanceResult:

        violations: list[Violation] = []

        # ARCH-001
        violations.extend(
            check_arch_001(architecture)
        )

        status = (
            "PASS"
            if not violations
            else "FAIL"
        )

        return GovernanceResult(
            status=status,
            violations=violations,
        )