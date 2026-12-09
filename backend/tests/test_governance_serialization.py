import json
from pathlib import Path

from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"


# Verify that a passing report preserves its status and counts when exported as a dictionary.
def test_compliant_report_serializes_to_dict():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace0.dsl",
    )

    data = report.to_dict()

    assert data["schema_version"] == "1.0"
    assert data["architecture_file"] == "workspace0.dsl"

    assert data["status"] == "PASS"
    assert data["compliant"] is True

    assert data["summary"]["rules_evaluated"] == 10
    assert data["summary"]["rules_passed"] == 10
    assert data["summary"]["rules_failed"] == 0
    assert data["summary"]["violation_count"] == 0

    assert len(data["rule_results"]) == 10


# Verify that a failing report includes its violation details in the serialized output.
def test_failed_report_serializes_violation():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace5.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace5.dsl",
    )

    data = report.to_dict()

    assert data["status"] == "FAIL"
    assert data["compliant"] is False

    assert data["summary"]["rules_failed"] == 1
    assert data["summary"]["violation_count"] >= 1

    arch_005 = next(
        result for result in data["rule_results"] if result["rule_id"] == "ARCH-005"
    )

    assert arch_005["status"] == "FAIL"
    assert arch_005["severity"] == "HIGH"
    assert arch_005["violation_count"] == 1

    violation = arch_005["violations"][0]

    assert violation["rule_id"] == "ARCH-005"

    assert violation["source"]["name"] == "API"
    assert violation["target"]["name"] == "Database"

    assert violation["message"]


# Verify that the report serializes to valid JSON.
def test_report_serializes_to_valid_json():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace1.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace1.dsl",
    )

    json_output = report.to_json()

    parsed = json.loads(json_output)

    assert parsed["schema_version"] == "1.0"
    assert parsed["architecture_file"] == "workspace1.dsl"
    assert parsed["status"] == "FAIL"

    assert isinstance(
        parsed["rule_results"],
        list,
    )


# Verify that the serialized report includes every required field.
def test_governance_report_contains_required_fields():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace0.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace0.dsl",
    )

    data = report.to_dict()

    required_fields = {
        "schema_version",
        "architecture_file",
        "status",
        "compliant",
        "generated_at",
        "summary",
        "rule_results",
    }

    assert required_fields == set(data.keys())


# Verify that the summary counts agree with the individual rule results.
def test_governance_summary_is_consistent():
    parser = StructurizrParser()

    architecture = parser.parse_file(ARCHITECTURE_DIR / "workspace5.dsl")

    engine = GovernanceEngine()

    report = engine.validate(
        architecture,
        "workspace5.dsl",
    )

    summary = report.to_dict()["summary"]

    assert (
        summary["rules_passed"] + summary["rules_failed"] == summary["rules_evaluated"]
    )

    assert summary["violation_count"] == report.violation_count
