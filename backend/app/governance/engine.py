from app.architecture.models import Architecture
from app.governance.models import GovernanceReport, RuleResult
from app.governance.rule_registry import RULE_REGISTRY


class GovernanceEngine:

    def validate(
        self,
        architecture: Architecture,
        architecture_file: str = "unknown",
    ) -> GovernanceReport:

        rule_results: list[RuleResult] = []

        for rule in RULE_REGISTRY:

            if not rule.enabled:
                continue

            violations = rule.check(architecture)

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
            for rule_result in rule_results
            if rule_result.passed
        )

        rules_failed = (
            rules_evaluated - rules_passed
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