from pathlib import Path

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


def test_workspace1_is_compliant():

    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace1.dsl"
    )

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace1.dsl",
    )

    assert report.status == "PASS"
    assert report.compliant is True

    assert report.rules_evaluated == 1
    assert report.rules_passed == 1
    assert report.rules_failed == 0

    assert report.violation_count == 0


def test_workspace2_contains_ui_database_violation():

    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace2.dsl"
    )

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace2.dsl",
    )

    assert report.status == "FAIL"
    assert report.compliant is False

    assert report.rules_evaluated == 1
    assert report.rules_passed == 0
    assert report.rules_failed == 1

    assert report.violation_count == 1

    violation = report.violations[0]

    assert violation.rule_id == "ARCH-001"
    assert violation.severity == "HIGH"

    assert violation.source_name == "Frontend"
    assert violation.target_name == "Database"