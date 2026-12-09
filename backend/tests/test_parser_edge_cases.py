import pytest

from app.architecture.parser import StructurizrParser
from app.exceptions import ArchitectureParseError


# Create a fresh Structurizr parser for each parser test.
@pytest.fixture
def parser() -> StructurizrParser:
    return StructurizrParser()


# Verify that duplicate component IDs are rejected.
def test_duplicate_component_ids_are_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Duplicate IDs" "Test" {
      model {
        api = container "API" {
          tags "api" "api layer"
        }

        api = container "Second API" {
          tags "api" "api layer"
        }
      }
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="Duplicate component ID",
    ):
        parser.parse_text(dsl)


# Verify that an unknown relationship source is rejected.
def test_unknown_relationship_source_is_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Unknown source" "Test" {
      model {
        api = container "API" {
          tags "api" "api layer"
        }

        missing_service -> api "Uses"
      }
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="unknown source",
    ):
        parser.parse_text(dsl)


# Verify that an unknown relationship target is rejected.
def test_unknown_relationship_target_is_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Unknown target" "Test" {
      model {
        api = container "API" {
          tags "api" "api layer"
        }

        api -> missing_service "Uses"
      }
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="unknown target",
    ):
        parser.parse_text(dsl)


# Verify that an empty model is rejected.
def test_empty_model_is_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Empty Model" "Test" {
      model {
      }
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="No architecture components were found",
    ):
        parser.parse_text(dsl)


# Verify that empty DSL is rejected.
def test_empty_dsl_is_rejected(
    parser: StructurizrParser,
):
    with pytest.raises(
        ArchitectureParseError,
        match="Architecture DSL is empty",
    ):
        parser.parse_text("")


# Verify that DSL with no workspace declaration is rejected.
def test_missing_workspace_is_rejected(
    parser: StructurizrParser,
):
    dsl = """
    model {
      api = container "API"
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="workspace declaration",
    ):
        parser.parse_text(dsl)


# Verify that an empty model block is rejected.
def test_empty_model_block_is_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "No Model" "Test" {
      views {
      }
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="No architecture components were found in the model",
    ):
        parser.parse_text(dsl)


# Verify that unbalanced braces are rejected.
def test_unbalanced_braces_are_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Broken" "Test" {
      model {
        api = container "API" {
          tags "api"
        }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="unbalanced braces",
    ):
        parser.parse_text(dsl)


# Verify that hash comments are ignored.
def test_hash_comments_are_ignored(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Comments" "Test" {
      model {

        # API component
        api = container "API" {
          tags "api" "api layer"
        }

        # Backend component
        backend = container "Backend" {
          tags "application" "service layer"
        }

        # Valid relationship
        api -> backend "Uses"
      }
    }
    """

    architecture = parser.parse_text(dsl)

    assert architecture.get_component("api") is not None
    assert architecture.get_component("backend") is not None
    assert len(architecture.relationships) == 1


# Verify that double-slash comments are ignored.
def test_double_slash_comments_are_ignored(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Comments" "Test" {
      model {

        // API component
        api = container "API" {
          tags "api" "api layer"
        }

        backend = container "Backend" {
          tags "application" "service layer"
        }

        api -> backend "Uses" // dependency
      }
    }
    """

    architecture = parser.parse_text(dsl)

    assert architecture.get_component("api") is not None
    assert architecture.get_component("backend") is not None
    assert len(architecture.relationships) == 1


# Parse the same model with Unix and Windows line endings and compare the results.
@pytest.mark.parametrize(
    "newline",
    [
        "\n",
        "\r\n",
    ],
)
def test_parser_supports_lf_and_crlf(
    parser: StructurizrParser,
    newline: str,
):
    lines = [
        'workspace "Line Endings" "Test" {',
        "  model {",
        '    api = container "API" {',
        '      tags "api" "api layer"',
        "    }",
        '    backend = container "Backend" {',
        '      tags "application" "service layer"',
        "    }",
        '    api -> backend "Uses"',
        "  }",
        "}",
    ]

    dsl = newline.join(lines)

    architecture = parser.parse_text(dsl)

    assert architecture.get_component("api") is not None
    assert architecture.get_component("backend") is not None
    assert len(architecture.relationships) == 1


# Verify that malformed tags are rejected.
def test_malformed_tags_are_rejected(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Malformed Tags" "Test" {
      model {
        api = container "API" {
          tags api layer
        }
      }
    }
    """

    with pytest.raises(
        ArchitectureParseError,
        match="Malformed tags declaration",
    ):
        parser.parse_text(dsl)


# Verify that duplicate tags are deduplicated.
def test_duplicate_tags_are_deduplicated(
    parser: StructurizrParser,
):
    dsl = """
    workspace "Duplicate Tags" "Test" {
      model {
        api = container "API" {
          tags "API" "api" "API Layer"
        }
      }
    }
    """

    architecture = parser.parse_text(dsl)

    api = architecture.get_component("api")

    assert api is not None

    assert api.tags == [
        "api",
        "api layer",
    ]
