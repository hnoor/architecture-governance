from pathlib import Path

from helpers import assert_all_rules_passed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rule_registry import RULE_REGISTRY

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# Verify that workspace 0 evaluates all enabled rules.
def test_workspace0_evaluates_all_enabled_rules():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace0.dsl",
    )

    enabled_rules = [rule for rule in RULE_REGISTRY if rule.enabled]

    assert report.rules_evaluated == len(enabled_rules)


# Verify that workspace 0 passes all governance rules.
def test_workspace0_passes_all_governance_rules():
    """
    workspace0.dsl is the compliant reference architecture.

    It must pass every governance rule currently registered
    with the GovernanceEngine.
    """

    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace0.dsl",
    )

    assert_all_rules_passed(report)
