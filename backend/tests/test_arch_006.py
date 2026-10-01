from pathlib import Path

from app.architecture.models import Architecture, Component
from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.governance.rules.arch_006 import check_arch_006
from helpers import assert_only_rule_failed


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


def test_workspace0_has_no_arch_006_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace0.dsl"
    )

    violations = check_arch_006(architecture)

    assert violations == []


def test_workspace6_has_arch_006_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace6.dsl"
    )

    violations = check_arch_006(architecture)

    assert len(violations) == 1

    violation = violations[0]

    assert violation.rule_id == "ARCH-006"
    assert violation.severity == "LOW"

    assert violation.source_name == "Unused Service"

    assert "orphaned" in violation.message
    assert "no incoming or outgoing dependencies" in violation.message


def test_workspace6_fails_only_arch_006():
    parser = StructurizrParser()

    architecture = parser.parse_file(
        ARCHITECTURE_DIR / "workspace6.dsl"
    )

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace6.dsl",
    )

    assert_only_rule_failed(
        report,
        "ARCH-006",
    )

def test_arch_006_ignores_c4_structural_elements():
    architecture = Architecture(
        components=[
            Component(
                id="system",
                name="PointOfSaleSystem",
                tags=["pos system"],
                element_type="softwareSystem",
                parent_id=None,
            ),
            Component(
                id="application",
                name="ShopApplication",
                tags=["application"],
                element_type="container",
                parent_id="system",
            ),
            Component(
                id="ui",
                name="POS UI",
                tags=["ui layer"],
                element_type="component",
                parent_id="application",
            ),
        ],
        relationships=[],
    )

    violations = check_arch_006(
        architecture
    )

    violating_ids = {
        violation.source_id
        for violation in violations
    }

    assert "system" not in violating_ids
    assert "application" not in violating_ids

    # The actual leaf has no relationships,
    # so it should still be considered orphaned.
    assert "ui" in violating_ids

def test_arch_006_detects_orphan_component():
    architecture = Architecture(
        components=[
                Component(
                id="unused",
                name="Unused Service",
                tags=["service layer"],
                element_type="component",
            ),
        ],
        relationships=[],
    )

    violations = check_arch_006(
        architecture
    )

    assert len(violations) == 1
    assert (
        violations[0].source_name
        == "Unused Service"
    )