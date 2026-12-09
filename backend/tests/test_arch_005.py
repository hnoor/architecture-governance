from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_005 import check_arch_005

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# The baseline workspace must pass ARCH-005, which detects direct API-to-database
# dependencies.
def test_workspace0_has_no_arch_005_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_005(architecture)

    assert violations == []


# Workspace 5 should trigger ARCH-005; check the reported finding for direct API-to-database
# dependencies.
def test_workspace5_has_arch_005_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace5.dsl")

    violations = check_arch_005(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-005"
    assert violation.severity == "HIGH"

    assert violation.source_name == "API"
    assert violation.target_name == "Database"

    assert "API component" in violation.message
    assert "Database" in violation.message


# Run the full rule set on workspace 5 and verify that only ARCH-005 fails.
def test_workspace5_fails_only_arch_005():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace5.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace5.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-005",
    )
