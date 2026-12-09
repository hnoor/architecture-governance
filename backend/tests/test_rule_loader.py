from app.governance.rule_loader import (
    load_rule_definitions,
)


# Loading the rule directory should yield all ten configured definitions.
def test_loads_ten_rule_definitions():
    rules = load_rule_definitions()

    assert len(rules) == 10


# Verify that loaded rule IDs are ordered.
def test_loaded_rule_ids_are_ordered():
    rules = load_rule_definitions()

    assert [rule.id for rule in rules] == [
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


# Verify that ARCH-003 uses the threshold declared in YAML.
def test_arch_003_threshold_loaded_from_yaml():
    rules = load_rule_definitions()

    arch_003 = next(rule for rule in rules if rule.id == "ARCH-003")

    config = arch_003.configuration()

    assert config["threshold"]["max"] == 4


# Verify that ARCH-009 uses the threshold declared in YAML.
def test_arch_009_threshold_loaded_from_yaml():
    rules = load_rule_definitions()

    arch_009 = next(rule for rule in rules if rule.id == "ARCH-009")

    config = arch_009.configuration()

    assert config["threshold"]["max_service_dependents"] == 1
