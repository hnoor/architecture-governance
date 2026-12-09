from app.governance.models import (
    GovernanceReport,
    RuleResult,
)


# A passing report must be compliant and contain no violations.
def test_governance_report_passed_state():

    report = GovernanceReport(
        architecture_file="workspace1.dsl",
        status="PASS",
        rules_evaluated=1,
        rules_passed=1,
        rules_failed=0,
        rule_results=[
            RuleResult(
                rule_id="ARCH-001",
                status="PASS",
                severity="HIGH",
            )
        ],
    )

    assert report.compliant is True
    assert report.violation_count == 0


# A failing report must expose its violations and mark the architecture noncompliant.
def test_governance_report_failed_state():

    report = GovernanceReport(
        architecture_file="workspace2.dsl",
        status="FAIL",
        rules_evaluated=1,
        rules_passed=0,
        rules_failed=1,
        rule_results=[
            RuleResult(
                rule_id="ARCH-001",
                status="FAIL",
                severity="HIGH",
            )
        ],
    )

    assert report.compliant is False
