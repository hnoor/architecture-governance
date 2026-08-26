from pathlib import Path

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine


PROJECT_ROOT = Path(__file__).resolve().parents[2]

ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


def test_workspace1_is_compliant():
    """
    workspace1.dsl:

        Frontend → API → Backend → Database

    Expected:
        ARCH-001 PASS
    """

    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace1.dsl"
    )

    engine = GovernanceEngine()

    result = engine.validate(architecture)

    assert result.status == "PASS"
    assert result.violations == []


def test_workspace2_contains_ui_database_violation():
    """
    workspace2.dsl contains:

        Frontend → Database

    Expected:
        ARCH-001 FAIL
    """

    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace2.dsl"
    )

    engine = GovernanceEngine()

    result = engine.validate(architecture)

    assert result.status == "FAIL"

    assert len(result.violations) == 1

    violation = result.violations[0]

    assert violation.rule_id == "ARCH-001"
    assert violation.severity == "HIGH"
    assert violation.source_name == "Frontend"
    assert violation.target_name == "Database"