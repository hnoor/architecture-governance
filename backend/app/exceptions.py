import logging

logger = logging.getLogger(__name__)


# Base exception for expected application-level errors.
class ArchitectureGovernanceError(Exception):
    """
    Base exception for expected application-level errors.
    """


# Raised when Structurizr DSL cannot be parsed.
class ArchitectureParseError(ArchitectureGovernanceError):
    """
    Raised when Structurizr DSL cannot be parsed.
    """


# Raised when a governance-rule YAML definition is invalid.
class RuleConfigurationError(ArchitectureGovernanceError):
    """
    Raised when a governance-rule YAML definition is invalid.
    """


# Raised when governance validation cannot be completed.
class GovernanceValidationError(ArchitectureGovernanceError):
    """
    Raised when governance validation cannot be completed.
    """


# Raised when a requested governance rule does not exist or is disabled.
class UnknownGovernanceRuleError(GovernanceValidationError):
    """
    Raised when a requested governance rule does not exist
    or is disabled.
    """
