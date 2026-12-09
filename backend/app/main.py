import logging

from app.api.governance import router as governance_router
from app.exceptions import (
    ArchitectureParseError,
    GovernanceValidationError,
    RuleConfigurationError,
    UnknownGovernanceRuleError,
)
from app.logging_config import configure_logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

configure_logging()

app = FastAPI(
    title="Architecture Governance API",
    version="1.0.0",
)


# Log the architecture parse error and return a structured HTTP 400 response.
@app.exception_handler(ArchitectureParseError)
async def architecture_parse_error_handler(
    request: Request,
    exc: ArchitectureParseError,
):
    logger.error(
        "Architecture parsing failed.",
        extra={
            "event": "architecture_parse_failed",
        },
        exc_info=(
            type(exc),
            exc,
            exc.__traceback__,
        ),
    )

    return JSONResponse(
        status_code=400,
        content={
            "detail": str(exc),
            "error_type": "architecture_parse_error",
        },
    )


# Log the unknown rule error and return a structured HTTP 400 response.
@app.exception_handler(UnknownGovernanceRuleError)
async def unknown_rule_error_handler(
    request: Request,
    exc: UnknownGovernanceRuleError,
):
    logger.error(
        "Unknown governance rule requested.",
        extra={
            "event": "unknown_governance_rule",
        },
        exc_info=(
            type(exc),
            exc,
            exc.__traceback__,
        ),
    )

    return JSONResponse(
        status_code=400,
        content={
            "detail": str(exc),
            "error_type": "unknown_governance_rule",
        },
    )


# Log the rule configuration error and return a structured HTTP 500 response.
@app.exception_handler(RuleConfigurationError)
async def rule_configuration_error_handler(
    request: Request,
    exc: RuleConfigurationError,
):
    logger.error(
        "Rule configuration error occurred.",
        extra={
            "event": "rule_configuration_error",
        },
        exc_info=(
            type(exc),
            exc,
            exc.__traceback__,
        ),
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "error_type": "rule_configuration_error",
        },
    )


# Log the governance validation error and return a structured HTTP 500 response.
@app.exception_handler(GovernanceValidationError)
async def governance_validation_error_handler(
    request: Request,
    exc: GovernanceValidationError,
):
    logger.error(
        "Governance validation error occurred.",
        extra={
            "event": "governance_validation_error",
        },
        exc_info=(
            type(exc),
            exc,
            exc.__traceback__,
        ),
    )
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "error_type": "governance_validation_error",
        },
    )


app.include_router(governance_router)


# Return a fixed OK status so clients can check that the API is responding.
@app.get("/health")
def health_check() -> dict:
    return {
        "status": "ok",
    }
