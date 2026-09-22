from pathlib import Path

import yaml
from pydantic import ValidationError

from app.governance.rule_definition import RuleDefinition


class RuleConfigurationError(Exception):
    """
    Raised when a governance-rule YAML definition is invalid.
    """

    pass


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_RULE_DIRECTORY = (
    PROJECT_ROOT
    / "architecture"
    / "rules"
)


def load_rule_definition(
    file_path: str | Path,
) -> RuleDefinition:
    """
    Load and validate one governance-rule YAML file.
    """

    path = Path(file_path)

    if not path.exists():
        raise RuleConfigurationError(
            f"Rule definition does not exist: {path}"
        )

    if not path.is_file():
        raise RuleConfigurationError(
            f"Rule definition is not a file: {path}"
        )

    try:
        with path.open(
            "r",
            encoding="utf-8",
        ) as file_handle:

            raw_data = yaml.safe_load(
                file_handle
            )

    except yaml.YAMLError as exc:
        raise RuleConfigurationError(
            f"Invalid YAML in rule definition: {path.name}"
        ) from exc

    if not isinstance(raw_data, dict):
        raise RuleConfigurationError(
            f"Rule definition '{path.name}' "
            f"must contain a YAML mapping."
        )

    try:
        definition = RuleDefinition(
            **raw_data
        )

    except ValidationError as exc:
        raise RuleConfigurationError(
            f"Invalid rule definition '{path.name}': {exc}"
        ) from exc

    return definition


def load_rule_definitions(
    rule_directory: str | Path = DEFAULT_RULE_DIRECTORY,
) -> list[RuleDefinition]:
    """
    Load every ARCH-*.yml definition from the rule directory.
    """

    directory = Path(
        rule_directory
    )

    if not directory.exists():
        raise RuleConfigurationError(
            f"Rule directory does not exist: {directory}"
        )

    rule_files = sorted(
        directory.glob(
            "ARCH-*.yml"
        )
    )

    if not rule_files:
        raise RuleConfigurationError(
            f"No governance-rule YAML files found in {directory}"
        )

    definitions = [
        load_rule_definition(rule_file)
        for rule_file in rule_files
    ]

    rule_ids = [
        definition.id
        for definition in definitions
    ]

    if len(rule_ids) != len(set(rule_ids)):
        raise RuleConfigurationError(
            "Duplicate governance rule IDs were found."
        )

    return sorted(
        definitions,
        key=lambda rule: rule.id,
    )