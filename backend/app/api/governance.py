from fastapi import ( 
    APIRouter, 
    UploadFile, 
    File,
    Query,
)
import logging
import time

from app.api.schemas import (
    GovernanceReportResponse,
    GovernanceValidationRequest,
)
from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine
from app.exceptions import (
    ArchitectureParseError,)

logger = logging.getLogger(
    __name__
)

def log_validation_start(
    architecture_file: str,
    rule_id: str | None,
) -> float:
    start_time = time.perf_counter()

    logger.info(
        "Architecture validation started.",
        extra={
            "event": "governance_validation_started",
            "architecture_file": architecture_file,
            "rule_id": rule_id or "ALL",
        },
    )

    return start_time


def log_validation_complete(
    *,
    architecture_file: str,
    rule_id: str | None,
    status: str,
    violation_count: int,
    component_count: int,
    relationship_count: int,
    start_time: float,
) -> None:
    duration_ms = round(
        (
            time.perf_counter()
            - start_time
        )
        * 1000,
        3,
    )

    logger.info(
        "Architecture validation completed.",
        extra={
            "event": "governance_validation_completed",
            "architecture_file": architecture_file,
            "rule_id": rule_id or "ALL",
            "status": status,
            "violation_count": violation_count,
            "component_count": component_count,
            "relationship_count": relationship_count,
            "duration_ms": duration_ms,
        },
    )


router = APIRouter(
    prefix="/api/governance",
    tags=["governance"],
)


def validate_dsl_structure(dsl: str) -> None:
    """
    Perform basic structural validation of submitted Structurizr DSL.

    This is not a complete Structurizr grammar validator.
    It rejects clearly malformed requests before they are passed
    to the existing architecture parser.
    """

    normalized = dsl.strip()

    if not normalized:
        raise ArchitectureParseError(
            "DSL content is empty."
        )

    if not normalized.lower().startswith(
        "workspace"
    ):
        raise ArchitectureParseError(
            "Structurizr DSL must begin with "
            "a workspace declaration."
        )

    if normalized.count("{") != normalized.count("}"):
        raise ArchitectureParseError(
            "Structurizr DSL contains "
            "unbalanced braces."
        )


@router.post(
    "/validate",
    response_model=GovernanceReportResponse,
)
def validate_architecture(
    request: GovernanceValidationRequest,
    rule_id: str | None = Query(
        default=None,
        description=(
            "Optional governance rule ID. "
            "If omitted, all enabled rules are evaluated."
        ),
    ),
) -> dict:

    start_time = log_validation_start(
        architecture_file=request.architecture_file,
        rule_id=rule_id,
    )

    validate_dsl_structure(
        request.dsl
    )

    parser = StructurizrParser()
    engine = GovernanceEngine()

    architecture = parser.parse_text(
        request.dsl
    )

    report = engine.validate(
        architecture,
        request.architecture_file,
        rule_id=rule_id,
    )

    log_validation_complete(
        architecture_file=request.architecture_file,
        rule_id=rule_id,
        status=report.status,
        violation_count=report.violation_count,
        component_count=len(
            architecture.components
        ),
        relationship_count=len(
            architecture.relationships
        ),
        start_time=start_time,
    )

    return report.to_dict()

@router.post(
    "/validate-file",
    response_model=GovernanceReportResponse,
)
async def validate_architecture_file(
    file: UploadFile = File(...),
    rule_id: str | None = Query(
        default=None,
        description=(
            "Optional governance rule ID. "
            "If omitted, all enabled rules are evaluated."
        ),
    ),
) -> dict:
    """
    Validate an uploaded Structurizr DSL file.
    """

    if not file.filename:
        raise ArchitectureParseError(
            "Uploaded file must have a filename."
        )

    if not file.filename.lower().endswith(
        ".dsl"
    ):
        raise ArchitectureParseError(
            "Only .dsl architecture files are supported."
        )

    start_time = log_validation_start(
        architecture_file=file.filename,
        rule_id=rule_id,
    )

    try:
        raw_content = await file.read()

    except Exception as exc:
        raise ArchitectureParseError(
            "Unable to read uploaded architecture file."
        ) from exc

    try:
        dsl = raw_content.decode(
            "utf-8"
        )

    except UnicodeDecodeError as exc:
        raise ArchitectureParseError(
            "Uploaded DSL file must be UTF-8 encoded."
        ) from exc

    validate_dsl_structure(
        dsl
    )

    parser = StructurizrParser()
    engine = GovernanceEngine()

    architecture = parser.parse_text(
        dsl
    )

    report = engine.validate(
        architecture,
        file.filename,
        rule_id=rule_id,
    )

    log_validation_complete(
        architecture_file=file.filename,
        rule_id=rule_id,
        status=report.status,
        violation_count=report.violation_count,
        component_count=len(
            architecture.components
        ),
        relationship_count=len(
            architecture.relationships
        ),
        start_time=start_time,
    )

    return report.to_dict()