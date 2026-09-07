from app.governance.rule_registry import RULE_REGISTRY


def test_rule_registry_contains_ten_rules():
    assert len(RULE_REGISTRY) == 10


def test_rule_ids_are_unique():
    rule_ids = [
        rule.rule_id
        for rule in RULE_REGISTRY
    ]

    assert len(rule_ids) == len(set(rule_ids))


def test_rule_registry_is_ordered():
    expected_rule_ids = [
        "ARCH-001",
        "ARCH-002",
        "ARCH-003",
        "ARCH-004",
        "ARCH-005",
        "ARCH-006",
        "ARCH-007",
        "ARCH-008",
        "ARCH-009",
        "ARCH-010",
    ]

    actual_rule_ids = [
        rule.rule_id
        for rule in RULE_REGISTRY
    ]

    assert actual_rule_ids == expected_rule_ids


def test_all_mvp_rules_are_enabled():
    assert all(
        rule.enabled
        for rule in RULE_REGISTRY
    )


def test_all_rules_have_check_functions():
    assert all(
        callable(rule.check)
        for rule in RULE_REGISTRY
    )