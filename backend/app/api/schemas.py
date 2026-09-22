from pydantic import BaseModel, Field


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