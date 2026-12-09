import json
from dataclasses import dataclass, field
from datetime import datetime, timezone

GOVERNANCE_SCHEMA_VERSION = "1.0"


# Records the rule, endpoints, and message that explain one governance finding.
@dataclass
class GovernanceViolation:
    rule_id: str
    severity: str
    name: str

    source_id: str
    source_name: str
    source_tags: list[str]

    target_id: str
    target_name: str
    target_tags: list[str]

    message: str

    # Serialize the deterministic violation into the public governance-report representation.
    def to_dict(self) -> dict:
        """
        Serialize the deterministic violation into the public
        governance-report representation.
        """

        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "severity": self.severity,
            "source": {
                "id": self.source_id,
                "name": self.source_name,
                "tags": list(self.source_tags),
            },
            "target": {
                "id": self.target_id,
                "name": self.target_name,
                "tags": list(self.target_tags),
            },
            "message": self.message,
        }


# Groups one rule's status and severity with its violations for reporting.
@dataclass
class RuleResult:
    rule_id: str
    status: str
    severity: str
    violations: list[GovernanceViolation] = field(default_factory=list)

    # Return whether the rule's recorded status is PASS.
    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    # Count the violations exposed by this result.
    @property
    def violation_count(self) -> int:
        return len(self.violations)

    # Serialize one deterministic rule result.
    def to_dict(self) -> dict:
        """
        Serialize one deterministic rule result.
        """

        return {
            "rule_id": self.rule_id,
            "status": self.status,
            "severity": self.severity,
            "violation_count": self.violation_count,
            "violations": [violation.to_dict() for violation in self.violations],
        }


# Combines rule results and summary counts into the public validation report.
@dataclass
class GovernanceReport:
    architecture_file: str
    status: str

    rules_evaluated: int
    rules_passed: int
    rules_failed: int

    rule_results: list[RuleResult] = field(default_factory=list)

    generated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    schema_version: str = GOVERNANCE_SCHEMA_VERSION

    # Return whether the overall validation status is PASS.
    @property
    def compliant(self) -> bool:
        return self.status == "PASS"

    # Flatten each rule's findings into a single list in evaluation order.
    @property
    def violations(self) -> list[GovernanceViolation]:
        violations = []

        # Collect violations from each evaluated rule in report order.
        for rule_result in self.rule_results:
            violations.extend(rule_result.violations)

        return violations

    # Count the violations exposed by this result.
    @property
    def violation_count(self) -> int:
        return len(self.violations)

    # Produce the authoritative deterministic governance result as a JSON-compatible
    # dictionary.
    def to_dict(self) -> dict:
        """
        Produce the authoritative deterministic governance
        result as a JSON-compatible dictionary.
        """

        return {
            "schema_version": self.schema_version,
            "architecture_file": self.architecture_file,
            "status": self.status,
            "compliant": self.compliant,
            "generated_at": self.generated_at,
            "summary": {
                "rules_evaluated": self.rules_evaluated,
                "rules_passed": self.rules_passed,
                "rules_failed": self.rules_failed,
                "violation_count": self.violation_count,
            },
            "rule_results": [
                rule_result.to_dict() for rule_result in self.rule_results
            ],
        }

    # Serialize the governance report as JSON.
    def to_json(
        self,
        indent: int | None = 2,
    ) -> str:
        """
        Serialize the governance report as JSON.
        """

        return json.dumps(
            self.to_dict(),
            indent=indent,
            ensure_ascii=False,
        )
