from fastapi import ( 
    APIRouter, 
    HTTPException,
    UploadFile, 
    File,
    Query,
)

from app.api.schemas import (
    GovernanceReportResponse,
    GovernanceValidationRequest,
)
from app.architecture.parser import StructurizrParser
from app.governance.engine import GovernanceEngine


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
        raise ValueError(
            "DSL content is empty."
        )

    lowered = normalized.lower()

    if not lowered.startswith("workspace"):
        raise ValueError(
            "Structurizr DSL must begin with a workspace declaration."
        )

    if "{" not in normalized or "}" not in normalized:
        raise ValueError(
            "Structurizr DSL must contain a workspace block."
        )

    if normalized.count("{") != normalized.count("}"):
        raise ValueError(
            "Structurizr DSL contains unbalanced braces."
        )

    if "model" not in lowered:
        raise ValueError(
            "Structurizr DSL must contain a model block."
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
            "Example: ARCH-005. "
            "If omitted, all enabled rules are evaluated."
        ),
    ),
) -> dict:

    try:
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

        return report.to_dict()

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unable to parse architecture DSL: "
                f"{exc}"
            ),
        ) from exc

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

    The uploaded file is read into memory and passed directly
    to StructurizrParser.parse_text().
    """

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must have a filename.",
        )

    if not file.filename.lower().endswith(".dsl"):
        raise HTTPException(
            status_code=400,
            detail="Only .dsl architecture files are supported.",
        )

    try:
        raw_content = await file.read()

        dsl = raw_content.decode("utf-8")

    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="Uploaded DSL file must be UTF-8 encoded.",
        ) from exc

    try:
        validate_dsl_structure(dsl)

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

        return report.to_dict()

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unable to parse architecture DSL: "
                f"{exc}"
            ),
        ) from exc