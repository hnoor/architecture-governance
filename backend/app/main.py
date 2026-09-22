from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.governance import router as governance_router
from app.exceptions import (
    ArchitectureParseError,
    GovernanceValidationError,
    RuleConfigurationError,
    UnknownGovernanceRuleError,
)


app = FastAPI(
    title="Architecture Governance API",
    version="1.0.0",
)


@app.exception_handler(ArchitectureParseError)
async def architecture_parse_error_handler(
    request: Request,
    exc: ArchitectureParseError,
):
    return JSONResponse(
        status_code=400,
        content={
            "detail": str(exc),
            "error_type": "architecture_parse_error",
        },
    )


@app.exception_handler(UnknownGovernanceRuleError)
async def unknown_rule_error_handler(
    request: Request,
    exc: UnknownGovernanceRuleError,
):
    return JSONResponse(
        status_code=400,
        content={
            "detail": str(exc),
            "error_type": "unknown_governance_rule",
        },
    )


@app.exception_handler(RuleConfigurationError)
async def rule_configuration_error_handler(
    request: Request,
    exc: RuleConfigurationError,
):
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "error_type": "rule_configuration_error",
        },
    )


@app.exception_handler(GovernanceValidationError)
async def governance_validation_error_handler(
    request: Request,
    exc: GovernanceValidationError,
):
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "error_type": "governance_validation_error",
        },
    )


app.include_router(
    governance_router
)


@app.get("/health")
def health_check() -> dict:
    return {
        "status": "ok",
    }