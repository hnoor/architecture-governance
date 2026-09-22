import logging

logger = logging.getLogger(
    __name__
)

class ArchitectureGovernanceError(Exception):
    """
    Base exception for expected application-level errors.
    """

    pass


class ArchitectureParseError(
    ArchitectureGovernanceError
):
    """
    Raised when Structurizr DSL cannot be parsed.
    """

    pass


class RuleConfigurationError(
    ArchitectureGovernanceError
):
    """
    Raised when a governance-rule YAML definition is invalid.
    """

    pass


class GovernanceValidationError(
    ArchitectureGovernanceError
):
    """
    Raised when governance validation cannot be completed.
    """

    pass


class UnknownGovernanceRuleError(
    GovernanceValidationError
):
    """
    Raised when a requested governance rule does not exist
    or is disabled.
    """

    pass