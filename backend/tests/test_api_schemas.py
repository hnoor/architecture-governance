import pytest
from pydantic import ValidationError

from app.api.schemas import (
    GovernanceReportResponse,
)


# Verify that the response schema accepts a valid governance report.
def test_governance_report_response_accepts_valid_report():
    data = {
        "schema_version": "1.0",
        "architecture_file": "workspace0.dsl",
        "status": "PASS",
        "compliant": True,
        "generated_at": "2026-09-22T08:00:00+00:00",
        "summary": {
            "rules_evaluated": 10,
            "rules_passed": 10,
            "rules_failed": 0,
            "violation_count": 0,
        },
        "rule_results": [],
    }

    response = GovernanceReportResponse(**data)

    assert response.schema_version == "1.0"
    assert response.status == "PASS"
    assert response.compliant is True


# Verify that the report schema rejects an unsupported status.
def test_governance_report_rejects_invalid_status():
    data = {
        "schema_version": "1.0",
        "architecture_file": "workspace0.dsl",
        "status": "UNKNOWN",
        "compliant": True,
        "generated_at": "2026-09-22T08:00:00+00:00",
        "summary": {
            "rules_evaluated": 10,
            "rules_passed": 10,
            "rules_failed": 0,
            "violation_count": 0,
        },
        "rule_results": [],
    }

    with pytest.raises(ValidationError):
        GovernanceReportResponse(**data)


# Verify that the report schema rejects an unknown schema version.
def test_governance_report_rejects_unknown_schema_version():
    data = {
        "schema_version": "2.0",
        "architecture_file": "workspace0.dsl",
        "status": "PASS",
        "compliant": True,
        "generated_at": "2026-09-22T08:00:00+00:00",
        "summary": {
            "rules_evaluated": 10,
            "rules_passed": 10,
            "rules_failed": 0,
            "violation_count": 0,
        },
        "rule_results": [],
    }

    with pytest.raises(ValidationError):
        GovernanceReportResponse(**data)
