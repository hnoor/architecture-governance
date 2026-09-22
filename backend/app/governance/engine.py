from app.architecture.models import Architecture
from app.governance.models import GovernanceReport, RuleResult
from app.governance.rule_registry import RULE_REGISTRY
from app.exceptions import (
    UnknownGovernanceRuleError,
    GovernanceValidationError,
    RuleConfigurationError
)

class GovernanceEngine:

    def validate(
        self,
        architecture: Architecture,
        architecture_file: str = "unknown",
        rule_id: str | None = None,
    ) -> GovernanceReport:

        rule_results: list[RuleResult] = []

        enabled_rules = [
            rule
            for rule in RULE_REGISTRY
            if rule.enabled
        ]

        if rule_id is not None:
            normalized_rule_id = rule_id.strip().upper()

            enabled_rules = [
                rule
                for rule in enabled_rules
                if rule.rule_id == normalized_rule_id
            ]

            if not enabled_rules:
                raise UnknownGovernanceRuleError(
                    f"Unknown or disabled governance rule: "
                    f"{normalized_rule_id}"
                )

        for rule in enabled_rules:

            try:
                violations = rule.check(
                    architecture,
                    rule.config,
                )

            except (
                RuleConfigurationError,
                GovernanceValidationError,
            ):
                raise

            except Exception as exc:
                raise GovernanceValidationError(
                    f"Failed to evaluate rule "
                    f"{rule.rule_id}: {exc}"
                ) from exc

            status = (
                "PASS"
                if not violations
                else "FAIL"
            )

            rule_results.append(
                RuleResult(
                    rule_id=rule.rule_id,
                    status=status,
                    severity=rule.severity,
                    violations=violations,
                )
            )

        rules_evaluated = len(rule_results)

        rules_passed = sum(
            1
            for result in rule_results
            if result.passed
        )

        rules_failed = (
            rules_evaluated
            - rules_passed
        )

        overall_status = (
            "PASS"
            if rules_failed == 0
            else "FAIL"
        )

        return GovernanceReport(
            architecture_file=architecture_file,
            status=overall_status,
            rules_evaluated=rules_evaluated,
            rules_passed=rules_passed,
            rules_failed=rules_failed,
            rule_results=rule_results,
        )