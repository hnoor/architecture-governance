from pathlib import Path

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_003 import check_arch_003
from helpers import assert_only_rule_failed


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


def test_workspace0_has_no_arch_003_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace0.dsl"
    )

    violations = check_arch_003(architecture)

    assert violations == []


def test_workspace3_has_arch_003_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace3.dsl"
    )

    violations = check_arch_003(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-003"
    assert violation.severity == "MEDIUM"
    assert violation.source_name == "Backend"

    assert "5 outgoing dependencies" in violation.message
    assert "maximum permitted number is 4" in violation.message


def test_workspace3_fails_only_arch_003():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace3.dsl"
    )

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace3.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-003",
    )