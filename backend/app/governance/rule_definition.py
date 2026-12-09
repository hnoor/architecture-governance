from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


# Validated representation of a governance-rule YAML file.
class RuleDefinition(BaseModel):
    """
    Validated representation of a governance-rule YAML file.

    Common fields are explicitly validated.
    Rule-specific configuration such as source, target,
    threshold, layers, etc. is allowed as additional data.
    """

    model_config = ConfigDict(extra="allow")

    id: str = Field(pattern=r"^ARCH-\d{3}$")

    name: str

    severity: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
    ]

    type: str

    message: str

    enabled: bool = True

    # Return the complete rule configuration as a dictionary.
    def configuration(self) -> dict[str, Any]:
        """
        Return the complete rule configuration as a dictionary.
        """

        return self.model_dump()
