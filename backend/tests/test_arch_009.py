from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_009 import check_arch_009

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# The baseline workspace must pass ARCH-009, which detects databases shared by too many
# dependents.
def test_workspace0_has_no_arch_009_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_009(architecture)

    assert violations == []


# Workspace 9 should trigger ARCH-009; check the reported finding for databases shared by too
# many dependents.
def test_workspace9_has_arch_009_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace9.dsl")

    violations = check_arch_009(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-009"
    assert violation.severity == "HIGH"

    assert violation.target_name == "Database"

    assert "Backend" in violation.message
    assert "Reporting Service" in violation.message
    assert "2 service components" in violation.message
    assert "maximum permitted number is 1" in violation.message


# Run the full rule set on workspace 9 and verify that only ARCH-009 fails.
def test_workspace9_fails_only_arch_009():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace9.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace9.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-009",
    )
