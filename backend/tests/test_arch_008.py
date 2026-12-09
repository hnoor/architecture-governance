from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_008 import check_arch_008

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# The baseline workspace must pass ARCH-008, which detects paths exceeding the dependency
# depth limit.
def test_workspace0_has_no_arch_008_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_008(architecture)

    assert violations == []


# Workspace 8 should trigger ARCH-008; check the reported finding for paths exceeding the
# dependency depth limit.
def test_workspace8_has_arch_008_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace8.dsl")

    violations = check_arch_008(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-008"
    assert violation.severity == "MEDIUM"

    assert violation.source_name == "Frontend"
    assert violation.target_name == "Database"

    assert "depth 5" in violation.message
    assert "maximum permitted dependency depth is 4" in violation.message

    assert "Frontend" in violation.message
    assert "API" in violation.message
    assert "Backend" in violation.message
    assert "Message Queue" in violation.message
    assert "Processing Engine" in violation.message
    assert "Database" in violation.message


# Run the full rule set on workspace 8 and verify that only ARCH-008 fails.
def test_workspace8_fails_only_arch_008():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace8.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace8.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-008",
    )
