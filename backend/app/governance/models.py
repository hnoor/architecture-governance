from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class GovernanceViolation:
    """
    Represents a single architectural governance violation.

    This object contains only deterministic findings produced
    by the governance engine. AI-generated information must not
    be stored here.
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


@dataclass
class RuleResult:
    """
    Represents the result of evaluating a single governance rule.
    """

    rule_id: str
    status: str
    severity: str
    violations: list[GovernanceViolation] = field(
        default_factory=list
    )

    @property
    def passed(self) -> bool:
        return self.status == "PASS"


@dataclass
class GovernanceReport:
    """
    Complete deterministic governance report for an architecture.

    This is the primary output of the governance engine.
    """

    architecture_file: str
    status: str

    rules_evaluated: int
    rules_passed: int
    rules_failed: int

    rule_results: list[RuleResult] = field(
        default_factory=list
    )

    generated_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    @property
    def compliant(self) -> bool:
        return self.status == "PASS"

    @property
    def violations(self) -> list[GovernanceViolation]:
        """
        Return all violations across all evaluated rules.
        """

        violations = []

        for rule_result in self.rule_results:
            violations.extend(
                rule_result.violations
            )

        return violations

    @property
    def violation_count(self) -> int:
        return len(self.violations)