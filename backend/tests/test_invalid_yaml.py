import pytest

from app.governance.rule_loader import (
    RuleConfigurationError,
    load_rule_definition,
)


def test_invalid_rule_yaml_is_rejected(
    tmp_path,
):
    rule_file = (
        tmp_path
        / "ARCH-999.yml"
    )

    rule_file.write_text(
        """
id: ARCH-999
name: Broken Rule
""",
        encoding="utf-8",
    )

    with pytest.raises(
        RuleConfigurationError
    ):
        load_rule_definition(
            rule_file
        )