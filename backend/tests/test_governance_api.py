from pathlib import Path

import pytest
from backend.app.api.schemas import GovernanceReportResponse
from fastapi.testclient import TestClient

from app.api.governance import validate_dsl_structure
from app.exceptions import ArchitectureParseError
from app.main import app

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_DIR = PROJECT_ROOT / "architecture"

client = TestClient(app)


# Read the named DSL fixture as UTF-8 for use in API requests.
def read_workspace(filename: str) -> str:
    return (ARCHITECTURE_DIR / filename).read_text(encoding="utf-8")


# The health endpoint must respond successfully with an OK status.
def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "ok",
    }


# Verify that validating workspace 0 returns a PASS report.
def test_validate_workspace0_returns_pass_report():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "workspace0.dsl",
            "dsl": read_workspace("workspace0.dsl"),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["schema_version"] == "1.0"
    assert data["architecture_file"] == "workspace0.dsl"

    assert data["status"] == "PASS"
    assert data["compliant"] is True

    assert data["summary"]["rules_evaluated"] == 10
    assert data["summary"]["rules_passed"] == 10
    assert data["summary"]["rules_failed"] == 0
    assert data["summary"]["violation_count"] == 0

    assert len(data["rule_results"]) == 10


# Verify that validating workspace 5 returns a FAIL report.
def test_validate_workspace5_returns_fail_report():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "workspace5.dsl",
            "dsl": read_workspace("workspace5.dsl"),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "FAIL"
    assert data["compliant"] is False

    assert data["summary"]["rules_evaluated"] == 10
    assert data["summary"]["rules_failed"] == 1
    assert data["summary"]["violation_count"] >= 1

    failed_rules = [
        result for result in data["rule_results"] if result["status"] == "FAIL"
    ]

    assert len(failed_rules) == 1

    failed_rule = failed_rules[0]

    assert failed_rule["rule_id"] == "ARCH-005"
    assert failed_rule["severity"] == "HIGH"
    assert failed_rule["violation_count"] == 1


# Verify that validating workspace 5 includes the offending endpoints.
def test_validate_workspace5_contains_violation_details():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "workspace5.dsl",
            "dsl": read_workspace("workspace5.dsl"),
        },
    )

    assert response.status_code == 200

    data = response.json()

    arch_005 = next(
        result for result in data["rule_results"] if result["rule_id"] == "ARCH-005"
    )

    violation = arch_005["violations"][0]

    assert violation["rule_id"] == "ARCH-005"
    assert violation["severity"] == "HIGH"

    assert violation["source"]["name"] == "API"
    assert violation["target"]["name"] == "Database"

    assert violation["message"]


# Verify that the validation endpoint rejects missing DSL.
def test_validate_rejects_missing_dsl():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "missing.dsl",
        },
    )

    assert response.status_code == 422


# Verify that the validation endpoint rejects empty DSL.
def test_validate_rejects_empty_dsl():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "empty.dsl",
            "dsl": "",
        },
    )

    assert response.status_code == 422


# Verify that the validation endpoint rejects invalid DSL.
def test_validate_rejects_invalid_dsl():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "invalid.dsl",
            "dsl": ("this is definitely not valid structurizr dsl"),
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert "detail" in data


# Verify that the validation endpoint rejects DSL without a workspace declaration.
def test_validate_rejects_dsl_without_workspace():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "invalid.dsl",
            "dsl": "model { }",
        },
    )

    assert response.status_code == 400


# Verify that the validation endpoint rejects unbalanced braces.
def test_validate_rejects_unbalanced_braces():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "invalid.dsl",
            "dsl": ('workspace "Test" "Test" { model { '),
        },
    )

    assert response.status_code == 400


# Verify that the validation endpoint rejects a workspace without a model.
def test_validate_rejects_workspace_without_model():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "invalid.dsl",
            "dsl": ('workspace "Test" "Test" { views { } }'),
        },
    )

    assert response.status_code == 400


# Verify that the DSL structure validator rejects invalid input.
def test_dsl_structure_validator_rejects_invalid_input():
    with pytest.raises(
        ArchitectureParseError,
        match="Structurizr DSL must begin with",
    ):
        validate_dsl_structure("this is definitely not valid structurizr dsl")


# Verify that the DSL structure validator accepts a valid workspace.
def test_dsl_structure_validator_accepts_valid_workspace():
    validate_dsl_structure(
        """
        workspace "Test" "Test workspace" {
            model {
            }
        }
        """
    )


# Verify that uploading workspace 0 returns a PASS report.
def test_validate_uploaded_workspace0_returns_pass_report():
    workspace_path = ARCHITECTURE_DIR / "workspace0.dsl"

    with workspace_path.open("rb") as file_handle:
        response = client.post(
            "/api/governance/validate-file",
            files={
                "file": (
                    "workspace0.dsl",
                    file_handle,
                    "text/plain",
                )
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "PASS"
    assert data["compliant"] is True
    assert data["summary"]["rules_failed"] == 0


# Verify that uploading workspace 5 returns a FAIL report.
def test_validate_uploaded_workspace5_returns_fail_report():
    workspace_path = ARCHITECTURE_DIR / "workspace5.dsl"

    with workspace_path.open("rb") as file_handle:
        response = client.post(
            "/api/governance/validate-file",
            files={
                "file": (
                    "workspace5.dsl",
                    file_handle,
                    "text/plain",
                )
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "FAIL"
    assert data["compliant"] is False

    failed_rules = [
        result for result in data["rule_results"] if result["status"] == "FAIL"
    ]

    assert len(failed_rules) == 1
    assert failed_rules[0]["rule_id"] == "ARCH-005"


# Verify that the upload endpoint rejects a file without the .dsl extension.
def test_validate_file_rejects_non_dsl_file():
    response = client.post(
        "/api/governance/validate-file",
        files={
            "file": (
                "architecture.txt",
                b"not dsl",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


# Validate the endpoint payload against the public report schema.
def test_validate_response_matches_governance_report_schema():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "workspace0.dsl",
            "dsl": read_workspace("workspace0.dsl"),
        },
    )

    assert response.status_code == 200

    validated = GovernanceReportResponse(**response.json())

    assert validated.schema_version == "1.0"
    assert validated.status == "PASS"
    assert validated.compliant is True
    assert validated.summary.rules_evaluated == 10


# Selecting a passing rule should return only its result.
def test_validate_specific_rule_that_passes():
    response = client.post(
        "/api/governance/validate?rule_id=ARCH-001",
        json={
            "architecture_file": "workspace5.dsl",
            "dsl": read_workspace("workspace5.dsl"),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "PASS"

    assert data["summary"]["rules_evaluated"] == 1

    assert data["summary"]["rules_passed"] == 1

    assert data["rule_results"][0]["rule_id"] == "ARCH-001"


# Selecting ARCH-005 should report the targeted violation without running unrelated checks.
def test_validate_specific_rule_arch_005():
    response = client.post(
        "/api/governance/validate?rule_id=ARCH-005",
        json={
            "architecture_file": "workspace5.dsl",
            "dsl": read_workspace("workspace5.dsl"),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "FAIL"

    assert data["summary"]["rules_evaluated"] == 1

    assert data["summary"]["rules_failed"] == 1

    assert len(data["rule_results"]) == 1

    assert data["rule_results"][0]["rule_id"] == "ARCH-005"


# Verify that the validation endpoint rejects an unknown rule ID.
def test_validate_rejects_unknown_rule():
    response = client.post(
        "/api/governance/validate?rule_id=ARCH-999",
        json={
            "architecture_file": "workspace0.dsl",
            "dsl": read_workspace("workspace0.dsl"),
        },
    )

    assert response.status_code == 400

    assert "Unknown or disabled governance rule" in response.json()["detail"]


# Verify that validation without a rule ID runs all rules.
def test_validate_without_rule_id_runs_all_rules():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "workspace0.dsl",
            "dsl": read_workspace("workspace0.dsl"),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["summary"]["rules_evaluated"] == 10


# Verify that an unknown rule produces a distinct API error type.
def test_unknown_rule_returns_explicit_error_type():
    response = client.post(
        "/api/governance/validate?rule_id=ARCH-999",
        json={
            "architecture_file": "workspace0.dsl",
            "dsl": read_workspace("workspace0.dsl"),
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["error_type"] == "unknown_governance_rule"


# Verify that invalid DSL produces a parse-specific API error.
def test_invalid_dsl_returns_parse_error_type():
    response = client.post(
        "/api/governance/validate",
        json={
            "architecture_file": "invalid.dsl",
            "dsl": "not valid DSL",
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["error_type"] == "architecture_parse_error"


# Verify that the upload endpoint rejects invalid UTF-8.
def test_validate_file_rejects_invalid_utf8():
    response = client.post(
        "/api/governance/validate-file",
        files={
            "file": (
                "invalid.dsl",
                b"\xff\xfe\xfd",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["error_type"] == "architecture_parse_error"

    assert "UTF-8" in data["detail"]


# Verify that the upload endpoint rejects empty DSL.
def test_validate_file_rejects_empty_dsl():
    response = client.post(
        "/api/governance/validate-file",
        files={
            "file": (
                "empty.dsl",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["error_type"] == "architecture_parse_error"
