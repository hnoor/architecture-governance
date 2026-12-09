# Compare failed rule IDs and verify every other evaluated rule passed.
def assert_only_rule_failed(report, expected_rule_id: str) -> None:
    """
    Assert that exactly one governance rule failed and that it is
    the expected rule.

    This helper intentionally does not assert a fixed number of
    evaluated rules, so existing tests remain valid as new rules
    are added to the governance engine.
    """

    failed_rules = [rule for rule in report.rule_results if rule.status == "FAIL"]

    assert report.status == "FAIL"
    assert report.compliant is False

    assert len(failed_rules) == 1, (
        f"Expected exactly one failed rule, "
        f"but found {len(failed_rules)}: "
        f"{[rule.rule_id for rule in failed_rules]}"
    )

    failed_rule = failed_rules[0]

    assert failed_rule.rule_id == expected_rule_id, (
        f"Expected {expected_rule_id} to fail, "
        f"but {failed_rule.rule_id} failed instead."
    )

    assert len(failed_rule.violations) >= 1, (
        f"{expected_rule_id} failed but reported no violations."
    )

    unexpected_failures = [
        rule.rule_id
        for rule in report.rule_results
        if rule.rule_id != expected_rule_id and rule.status != "PASS"
    ]

    assert unexpected_failures == [], f"Unexpected rule failures: {unexpected_failures}"


# Assert that every evaluated governance rule passed.
def assert_all_rules_passed(report) -> None:
    """
    Assert that every evaluated governance rule passed.
    """

    failed_rules = [rule for rule in report.rule_results if rule.status != "PASS"]

    assert report.status == "PASS"
    assert report.compliant is True
    assert report.rules_failed == 0
    assert report.violation_count == 0

    assert failed_rules == [], (
        f"Expected all rules to pass, but these failed: "
        f"{[rule.rule_id for rule in failed_rules]}"
    )
