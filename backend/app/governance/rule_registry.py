from dataclasses import dataclass
from typing import Callable

from app.architecture.models import Architecture
from app.governance.models import GovernanceViolation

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


RuleCheck = Callable[[Architecture], list[GovernanceViolation]]


@dataclass(frozen=True)
class GovernanceRule:
    rule_id: str
    name: str
    severity: str
    check: RuleCheck
    enabled: bool = True


RULE_REGISTRY: tuple[GovernanceRule, ...] = (
    GovernanceRule(
        rule_id="ARCH-001",
        name="Direct UI to Database Dependency",
        severity="HIGH",
        check=check_arch_001,
    ),
    GovernanceRule(
        rule_id="ARCH-002",
        name="Circular Dependency",
        severity="HIGH",
        check=check_arch_002,
    ),
    GovernanceRule(
        rule_id="ARCH-003",
        name="Maximum Outgoing Dependencies",
        severity="MEDIUM",
        check=check_arch_003,
    ),
    GovernanceRule(
        rule_id="ARCH-004",
        name="Layering Violation",
        severity="HIGH",
        check=check_arch_004,
    ),
    GovernanceRule(
        rule_id="ARCH-005",
        name="API to Database Dependency",
        severity="HIGH",
        check=check_arch_005,
    ),
    GovernanceRule(
        rule_id="ARCH-006",
        name="Orphan Component",
        severity="MEDIUM",
        check=check_arch_006,
    ),
    GovernanceRule(
        rule_id="ARCH-007",
        name="External Boundary Violation",
        severity="HIGH",
        check=check_arch_007,
    ),
    GovernanceRule(
        rule_id="ARCH-008",
        name="Maximum Dependency Depth",
        severity="MEDIUM",
        check=check_arch_008,
    ),
    GovernanceRule(
        rule_id="ARCH-009",
        name="Shared Database Dependency",
        severity="HIGH",
        check=check_arch_009,
    ),
    GovernanceRule(
        rule_id="ARCH-010",
        name="Forbidden Direct Service-to-Service Dependency",
        severity="HIGH",
        check=check_arch_010,
    ),
)