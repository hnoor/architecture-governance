import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.api.schemas import GovernanceValidationRequest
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


@router.post("/validate")
def validate_architecture(
    request: GovernanceValidationRequest,
) -> dict:
    """
    Validate Structurizr DSL against all enabled deterministic
    architecture governance rules.

    Valid DSL with governance violations:
        HTTP 200 + FAIL GovernanceReport

    Valid compliant DSL:
        HTTP 200 + PASS GovernanceReport

    Structurally invalid DSL:
        HTTP 400
    """

    # IMPORTANT:
    # Validate BEFORE creating the parser or temporary file.
    try:
        validate_dsl_structure(
            request.dsl
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    parser = StructurizrParser()
    engine = GovernanceEngine()

    temp_file_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".dsl",
            encoding="utf-8",
            delete=False,
        ) as temp_file:

            temp_file.write(
                request.dsl
            )

            temp_file_path = Path(
                temp_file.name
            )

        architecture = parser.parse_file(
            temp_file_path
        )

        report = engine.validate(
            architecture,
            request.architecture_file,
        )

        return report.to_dict()

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unable to parse architecture DSL: "
                f"{exc}"
            ),
        ) from exc

    finally:
        if (
            temp_file_path is not None
            and temp_file_path.exists()
        ):
            temp_file_path.unlink()