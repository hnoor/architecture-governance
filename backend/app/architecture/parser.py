import re
from pathlib import Path

from app.exceptions import ArchitectureParseError

from .models import (
    Architecture,
    Component,
    Relationship,
)


# Parser for the subset of Structurizr DSL required by the Architecture Governance MVP.
class StructurizrParser:
    """
    Parser for the subset of Structurizr DSL required by the
    Architecture Governance MVP.
    """

    COMPONENT_PATTERN = re.compile(
        r"""
        ^
        (?P<id>[A-Za-z_][A-Za-z0-9_-]*)
        \s*=\s*
        (?P<type>
            person
            |
            softwareSystem
            |
            container
            |
            component
        )
        \s+
        "(?P<name>[^"]+)"
        """,
        re.VERBOSE,
    )

    TAGS_PATTERN = re.compile(
        r"""
        ^\s*
        tags
        \s+
        (?P<tags>.+?)
        \s*$
        """,
        re.VERBOSE,
    )

    RELATIONSHIP_PATTERN = re.compile(
        r"""
        ^
        (?P<source>[A-Za-z_][A-Za-z0-9_-]*)
        \s*
        ->
        \s*
        (?P<target>[A-Za-z_][A-Za-z0-9_-]*)
        (?P<properties>.*)
        $
        """,
        re.VERBOSE,
    )

    QUOTED_STRING_PATTERN = re.compile(r'"([^"]*)"')

    # Read the DSL file and delegate to the text parser to build an architecture.
    def parse_file(
        self,
        file_path: str | Path,
    ) -> Architecture:
        """Parse a Structurizr DSL file."""

        path = Path(file_path)

        if not path.exists():
            raise ArchitectureParseError(f"Architecture file does not exist: {path}")

        if not path.is_file():
            raise ArchitectureParseError(f"Architecture path is not a file: {path}")

        try:
            content = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ArchitectureParseError(
                f"Unable to read architecture file: {path}"
            ) from exc

        return self.parse_text(content)

    # Track DSL declarations and relationships line by line to build the model or raise a
    # parse error.
    def parse_text(
        self,
        dsl: str,
    ) -> Architecture:
        """Parse Structurizr DSL supplied directly as text."""

        if not isinstance(dsl, str):
            raise ArchitectureParseError("Architecture DSL must be provided as text.")

        content = dsl.strip()

        if not content:
            raise ArchitectureParseError("Architecture DSL is empty.")

        lowered = content.lower()

        if not lowered.startswith("workspace"):
            raise ArchitectureParseError(
                "Structurizr DSL must begin with a workspace declaration."
            )

        if "model" not in lowered:
            raise ArchitectureParseError("Structurizr DSL must contain a model block.")

        if content.count("{") != content.count("}"):
            raise ArchitectureParseError("Structurizr DSL contains unbalanced braces.")

        content = self._remove_comments(content)

        architecture = Architecture()
        lines = content.splitlines()

        inside_model = False
        inside_views = False
        current_component: Component | None = None
        component_stack: list[str] = []

        # Track declaration scope and line numbers while building the model.
        for line_number, raw_line in enumerate(lines, start=1):
            line = raw_line.strip()

            if not line:
                continue

            if line.startswith("workspace "):
                continue

            if line == "model {":
                inside_model = True
                inside_views = False
                continue

            if line == "views {":
                inside_views = True
                inside_model = False
                current_component = None
                component_stack.clear()
                continue

            if inside_views:
                continue

            if not inside_model:
                continue

            if line == "}":
                if component_stack:
                    component_stack.pop()

                current_component = None
                continue

            if current_component is not None:
                tag_match = self.TAGS_PATTERN.match(line)

                if tag_match:
                    tag_values = self._extract_quoted_strings(tag_match.group("tags"))

                    if not tag_values:
                        raise ArchitectureParseError(
                            f"Malformed tags declaration on line {line_number}. "
                            f"Tags must be quoted strings."
                        )

                    # Add normalized tags without duplicating existing ones.
                    for tag in tag_values:
                        normalised_tag = self._normalise_tag(tag)

                        if normalised_tag not in current_component.tags:
                            current_component.tags.append(normalised_tag)

                    continue

            component_match = self.COMPONENT_PATTERN.match(line)

            if component_match:
                component_id = component_match.group("id")
                component_type = component_match.group("type")
                component_name = component_match.group("name")

                if architecture.get_component(component_id):
                    raise ArchitectureParseError(
                        f"Duplicate component ID '{component_id}' on line {line_number}"
                    )

                parent_id = component_stack[-1] if component_stack else None

                component = Component(
                    id=component_id,
                    name=component_name,
                    element_type=component_type,
                    parent_id=parent_id,
                )

                architecture.components.append(component)

                if line.endswith("{"):
                    component_stack.append(component_id)
                    current_component = component
                else:
                    current_component = None

                continue

            relationship_match = self.RELATIONSHIP_PATTERN.match(line)

            if relationship_match:
                source_id = relationship_match.group("source")
                target_id = relationship_match.group("target")
                properties = relationship_match.group("properties")

                source = architecture.get_component(source_id)
                target = architecture.get_component(target_id)

                if source is None:
                    raise ArchitectureParseError(
                        f"Relationship references unknown source "
                        f"'{source_id}' on line {line_number}"
                    )

                if target is None:
                    raise ArchitectureParseError(
                        f"Relationship references unknown target "
                        f"'{target_id}' on line {line_number}"
                    )

                quoted_values = self._extract_quoted_strings(properties)

                description = quoted_values[0] if len(quoted_values) >= 1 else None

                technology = quoted_values[1] if len(quoted_values) >= 2 else None

                architecture.relationships.append(
                    Relationship(
                        source_id=source_id,
                        target_id=target_id,
                        description=description,
                        technology=technology,
                    )
                )

                continue

        if not architecture.components:
            raise ArchitectureParseError(
                "No architecture components were found in the model."
            )

        return architecture

    # Backwards-compatible alias for parse_text().
    def parse(
        self,
        content: str,
    ) -> Architecture:
        """Backwards-compatible alias for parse_text()."""
        return self.parse_text(content)

    # Backwards-compatible alias for parse_file().
    def file(
        self,
        file_path: str | Path,
    ) -> Architecture:
        """Backwards-compatible alias for parse_file()."""
        return self.parse_file(file_path)

    # Backwards-compatible alias for parse_text().
    def text(
        self,
        dsl: str,
    ) -> Architecture:
        """Backwards-compatible alias for parse_text()."""
        return self.parse_text(dsl)

    # Extract all quoted strings from a DSL expression.
    @staticmethod
    def _extract_quoted_strings(
        value: str,
    ) -> list[str]:
        """Extract all quoted strings from a DSL expression."""

        return [
            match.group(1)
            for match in StructurizrParser.QUOTED_STRING_PATTERN.finditer(value)
        ]

    # Strip whitespace and lowercase the tag for consistent comparisons.
    @staticmethod
    def _normalise_tag(
        tag: str,
    ) -> str:
        """Normalise tags for deterministic comparisons."""
        return tag.strip().lower()

    # Strip hash and double-slash suffixes line by line, preserving line boundaries.
    @staticmethod
    def _remove_comments(
        content: str,
    ) -> str:
        """Remove supported single-line comments."""

        lines = []

        # Remove comment suffixes without shifting subsequent DSL line numbers.
        for line in content.splitlines():
            cleaned = re.sub(r"//.*$", "", line)
            cleaned = re.sub(r"#.*$", "", cleaned)
            lines.append(cleaned)

        return "\n".join(lines)
