from pathlib import Path

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_004 import check_arch_004
from helpers import assert_only_rule_failed


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


def test_workspace0_has_no_arch_004_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace0.dsl"
    )

    violations = check_arch_004(architecture)

    assert violations == []


def test_workspace4_has_arch_004_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace4.dsl"
    )

    violations = check_arch_004(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-004"
    assert violation.severity == "HIGH"

    assert violation.source_name == "Reporting Service"
    assert violation.target_name == "API"

    assert "Layering violation" in violation.message


def test_workspace4_fails_only_arch_004():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace4.dsl"
    )

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace4.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-004",
    )