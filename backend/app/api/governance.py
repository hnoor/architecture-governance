from fastapi import (
    APIRouter,
    File,
    Query,
    UploadFile,
)

from app.api.schemas import (
    GovernanceReportResponse,
    GovernanceValidationRequest,
)
from app.exceptions import (
    ArchitectureParseError,
)
from app.governance.service import validate_dsl
from app.governance.service import validate_dsl_structure as validate_dsl_structure

router = APIRouter(
    prefix="/api/governance",
    tags=["governance"],
)


# Pass the submitted DSL and optional rule filter to the shared validator and return its
# report.
@router.post(
    "/validate",
    response_model=GovernanceReportResponse,
)
def validate_architecture(
    request: GovernanceValidationRequest,
    rule_id: str | None = Query(
        default=None,
        description=(
            "Optional governance rule ID. If omitted, all enabled rules are evaluated."
        ),
    ),
) -> dict:

    return validate_dsl(
        request.dsl,
        request.architecture_file,
        rule_id=rule_id,
    ).to_dict()


# Decode the uploaded DSL as UTF-8 and run the shared validator, rejecting invalid uploads.
@router.post(
    "/validate-file",
    response_model=GovernanceReportResponse,
)
async def validate_architecture_file(
    file: UploadFile = File(...),
    rule_id: str | None = Query(
        default=None,
        description=(
            "Optional governance rule ID. If omitted, all enabled rules are evaluated."
        ),
    ),
) -> dict:
    """
    Validate an uploaded Structurizr DSL file.
    """

    if not file.filename:
        raise ArchitectureParseError("Uploaded file must have a filename.")

    if not file.filename.lower().endswith(".dsl"):
        raise ArchitectureParseError("Only .dsl architecture files are supported.")

    try:
        raw_content = await file.read()

    except Exception as exc:
        raise ArchitectureParseError(
            "Unable to read uploaded architecture file."
        ) from exc

    try:
        dsl = raw_content.decode("utf-8")

    except UnicodeDecodeError as exc:
        raise ArchitectureParseError(
            "Uploaded DSL file must be UTF-8 encoded."
        ) from exc

    return validate_dsl(dsl, file.filename, rule_id=rule_id).to_dict()
