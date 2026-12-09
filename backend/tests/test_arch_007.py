from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_007 import check_arch_007

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# The baseline workspace must pass ARCH-007, which detects external dependencies that bypass
# the allowed boundary.
def test_workspace0_has_no_arch_007_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_007(architecture)

    assert violations == []


# Workspace 7 should trigger ARCH-007; check the reported finding for external dependencies
# that bypass the allowed boundary.
def test_workspace7_has_arch_007_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace7.dsl")

    violations = check_arch_007(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-007"
    assert violation.severity == "HIGH"

    assert violation.source_name == "External Partner"
    assert violation.target_name == "Backend"

    assert "External component" in violation.message
    assert "API layer" in violation.message


# Run the full rule set on workspace 7 and verify that only ARCH-007 fails.
def test_workspace7_fails_only_arch_007():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace7.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace7.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-007",
    )
