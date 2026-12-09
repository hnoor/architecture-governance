from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# Request submitted to the deterministic architecture governance validation endpoint.
class GovernanceValidationRequest(BaseModel):
    """
    Request submitted to the deterministic architecture
    governance validation endpoint.
    """

    architecture_file: str = Field(
        default="architecture.dsl",
        min_length=1,
    )

    dsl: str = Field(
        ...,
        min_length=1,
        description="Structurizr DSL architecture definition.",
    )




# Component referenced by a governance violation.
class ComponentReferenceResponse(BaseModel):
    """
    Component referenced by a governance violation.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    tags: list[str]


# Deterministic architecture-governance violation.
class GovernanceViolationResponse(BaseModel):
    """
    Deterministic architecture-governance violation.
    """

    model_config = ConfigDict(extra="forbid")

    rule_id: str
    name: str

    severity: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
    ]

    source: ComponentReferenceResponse
    target: ComponentReferenceResponse

    message: str


# Result produced by one deterministic governance rule.
class RuleResultResponse(BaseModel):
    """
    Result produced by one deterministic governance rule.
    """

    model_config = ConfigDict(extra="forbid")

    rule_id: str

    status: Literal[
        "PASS",
        "FAIL",
    ]

    severity: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
    ]

    violation_count: int = Field(ge=0)

    violations: list[GovernanceViolationResponse]


# Aggregate result of a governance evaluation.
class GovernanceSummaryResponse(BaseModel):
    """
    Aggregate result of a governance evaluation.
    """

    model_config = ConfigDict(extra="forbid")

    rules_evaluated: int = Field(ge=0)

    rules_passed: int = Field(ge=0)

    rules_failed: int = Field(ge=0)

    violation_count: int = Field(ge=0)


# GovernanceReport v1.0.
class GovernanceReportResponse(BaseModel):
    """
    GovernanceReport v1.0.

    This is the authoritative deterministic API response contract.
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"]

    architecture_file: str

    status: Literal[
        "PASS",
        "FAIL",
    ]

    compliant: bool

    generated_at: str

    summary: GovernanceSummaryResponse

    rule_results: list[RuleResultResponse]
