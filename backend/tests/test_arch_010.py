from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_010 import check_arch_010

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# The baseline workspace must pass ARCH-010, which detects prohibited direct dependencies
# between services.
def test_workspace0_has_no_arch_010_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_010(architecture)

    assert violations == []


# Workspace 10 should trigger ARCH-010; check the reported finding for prohibited direct
# dependencies between services.
def test_workspace10_has_arch_010_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace10.dsl")

    violations = check_arch_010(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-010"
    assert violation.severity == "HIGH"

    assert violation.source_name == "Backend"
    assert violation.target_name == "Reporting Service"

    assert "Direct service-to-service" in violation.message


# Run the full rule set on workspace 10 and verify that only ARCH-010 fails.
def test_workspace10_fails_only_arch_010():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace10.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace10.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-010",
    )
