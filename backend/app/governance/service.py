import logging
import time

from app.architecture.parser import StructurizrParser
from app.exceptions import ArchitectureParseError
from app.governance.models import GovernanceReport

logger = logging.getLogger(__name__)


# Log the file and rule selection and return the start time for measuring elapsed time.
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


# Log the report outcome and counts when evaluation finishes.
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
        (time.perf_counter() - start_time) * 1000,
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


# Perform basic structural validation of submitted Structurizr DSL.
def validate_dsl_structure(dsl: str) -> None:
    """
    Perform basic structural validation of submitted Structurizr DSL.

    This is not a complete Structurizr grammar validator.
    It rejects clearly malformed requests before they are passed
    to the existing architecture parser.
    """

    normalized = dsl.strip()

    if not normalized:
        raise ArchitectureParseError("DSL content is empty.")

    if not normalized.lower().startswith("workspace"):
        raise ArchitectureParseError(
            "Structurizr DSL must begin with a workspace declaration."
        )

    if normalized.count("{") != normalized.count("}"):
        raise ArchitectureParseError("Structurizr DSL contains unbalanced braces.")


# Check the DSL structure, parse the architecture, and evaluate rules to produce a report.
def validate_dsl(
    dsl: str,
    architecture_file: str,
    rule_id: str | None = None,
) -> GovernanceReport:
    """Run the shared API and CLI validation pipeline."""
    from app.governance.engine import GovernanceEngine

    start_time = log_validation_start(architecture_file, rule_id)
    validate_dsl_structure(dsl)
    architecture = StructurizrParser().parse_text(dsl)
    report = GovernanceEngine().validate(
        architecture, architecture_file, rule_id=rule_id,
    )
    log_validation_complete(
        architecture_file=architecture_file,
        rule_id=rule_id,
        status=report.status,
        violation_count=report.violation_count,
        component_count=len(architecture.components),
        relationship_count=len(architecture.relationships),
        start_time=start_time,
    )
    return report
