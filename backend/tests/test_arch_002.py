from pathlib import Path

from helpers import assert_only_rule_failed

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_002 import check_arch_002

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# Verify that workspace 0 has no circular dependency.
def test_workspace0_has_no_circular_dependency():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    violations = check_arch_002(architecture)

    assert violations == []


# Workspace 2 should trigger ARCH-002; check the reported finding for cycles in the dependency
# graph.
def test_workspace2_has_arch_002_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace2.dsl")

    violations = check_arch_002(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-002"
    assert violation.severity == "HIGH"

    assert "Backend" in violation.message
    assert "Worker" in violation.message


# Run the full rule set on workspace 2 and verify that only ARCH-002 fails.
def test_workspace2_fails_only_arch_002():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace2.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace2.dsl",
    )

    assert_only_rule_failed(report, "ARCH-002")
