from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_001 import check_arch_001

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# The baseline workspace must pass ARCH-001, which detects direct UI-to-database dependencies.
def test_workspace0_has_no_arch_001_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_001(architecture)

    assert violations == []


# Workspace 1 should trigger ARCH-001; check the reported finding for direct UI-to-database
# dependencies.
def test_workspace1_has_arch_001_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace1.dsl")

    violations = check_arch_001(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-001"
    assert violation.severity == "HIGH"
    assert violation.source_name == "Frontend"
    assert violation.target_name == "Database"


# Run the full rule set on workspace 1 and verify that only ARCH-001 fails.
def test_workspace1_fails_only_arch_001():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace1.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace1.dsl",
    )

    assert_only_rule_failed(report, "ARCH-001")
