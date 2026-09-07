from pathlib import Path

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_010 import check_arch_010
from helpers import assert_only_rule_failed


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


def test_workspace0_has_no_arch_010_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace0.dsl"
    )

    violations = check_arch_010(architecture)

    assert violations == []


def test_workspace10_has_arch_010_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace10.dsl"
    )

    violations = check_arch_010(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-010"
    assert violation.severity == "HIGH"

    assert violation.source_name == "Backend"
    assert violation.target_name == "Reporting Service"

    assert "Direct service-to-service" in violation.message


def test_workspace10_fails_only_arch_010():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace10.dsl"
    )

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace10.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-010",
    )