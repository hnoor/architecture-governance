import re
from pathlib import Path

from .models import (
    Architecture,
    Component,
    Relationship,
)


class ArchitectureParseError(Exception):
    """
    Raised when the Architecture-as-Code file cannot be parsed.
    """

    pass


class StructurizrParser:
    """
    Parser for the subset of Structurizr DSL required by the
    Architecture Governance MVP.

    Supported:

    - workspace
    - model
    - person
    - softwareSystem
    - container
    - tags
    - relationships
    - nested software-system containers

    The parser deliberately ignores views because views are
    presentation concerns and are not required by the governance
    engine.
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

    QUOTED_STRING_PATTERN = re.compile(
        r'"([^"]*)"'
    )

    def parse_file(
        self,
        file_path: str | Path
    ) -> Architecture:
        """
        Parse a Structurizr DSL file.
        """

        path = Path(file_path)

        if not path.exists():
            raise ArchitectureParseError(
                f"Architecture file does not exist: {path}"
            )

        if not path.is_file():
            raise ArchitectureParseError(
                f"Architecture path is not a file: {path}"
            )

        try:
            content = path.read_text(
                encoding="utf-8"
            )
        except OSError as exc:
            raise ArchitectureParseError(
                f"Unable to read architecture file: {path}"
            ) from exc

        return self.parse(content)

    def parse(
        self,
        content: str
    ) -> Architecture:
        """
        Parse Structurizr DSL content.
        """

        content = self._remove_comments(content)

        architecture = Architecture()

        lines = content.splitlines()

        inside_model = False
        inside_views = False

        current_component: Component | None = None
        component_stack: list[str] = []

        for line_number, raw_line in enumerate(
            lines,
            start=1
        ):

            line = raw_line.strip()

            if not line:
                continue

            # ---------------------------------------------------------
            # Ignore comments
            # ---------------------------------------------------------

            if line.startswith("//"):
                continue

            # ---------------------------------------------------------
            # Workspace
            # ---------------------------------------------------------

            if line.startswith("workspace "):
                continue

            # ---------------------------------------------------------
            # Model block
            # ---------------------------------------------------------

            if line == "model {":
                inside_model = True
                inside_views = False
                continue

            # ---------------------------------------------------------
            # Views block
            # ---------------------------------------------------------

            if line == "views {":
                inside_views = True
                inside_model = False
                current_component = None
                component_stack.clear()
                continue

            # We don't need anything inside views for governance.
            if inside_views:
                continue

            if not inside_model:
                continue

            # ---------------------------------------------------------
            # Closing braces
            # ---------------------------------------------------------

            if line == "}":

                if current_component is not None:
                    current_component = None

                if component_stack:
                    component_stack.pop()

                if not component_stack:
                    current_component = None

                continue

            # ---------------------------------------------------------
            # Tags
            # ---------------------------------------------------------

            if current_component is not None:

                tag_match = self.TAGS_PATTERN.match(line)

                if tag_match:

                    tag_values = (
                        self._extract_quoted_strings(
                            tag_match.group("tags")
                        )
                    )

                    for tag in tag_values:

                        normalised_tag = (
                            self._normalise_tag(tag)
                        )

                        if normalised_tag not in current_component.tags:
                            current_component.tags.append(
                                normalised_tag
                            )

                    continue

            # ---------------------------------------------------------
            # Component declaration
            # ---------------------------------------------------------

            component_match = (
                self.COMPONENT_PATTERN.match(line)
            )

            if component_match:

                component_id = (
                    component_match.group("id")
                )

                component_type = (
                    component_match.group("type")
                )

                component_name = (
                    component_match.group("name")
                )

                if architecture.get_component(
                    component_id
                ):
                    raise ArchitectureParseError(
                        f"Duplicate component ID "
                        f"'{component_id}' "
                        f"on line {line_number}"
                    )

                parent_id = (
                    component_stack[-1]
                    if component_stack
                    else None
                )

                component = Component(
                    id=component_id,
                    name=component_name,
                    element_type=component_type,
                    parent_id=parent_id,
                )

                architecture.components.append(
                    component
                )

                # Determine whether this line opens
                # a nested block.
                if line.endswith("{"):

                    component_stack.append(
                        component_id
                    )

                    current_component = component

                else:

                    current_component = None

                continue

            # ---------------------------------------------------------
            # Relationship
            # ---------------------------------------------------------

            relationship_match = (
                self.RELATIONSHIP_PATTERN.match(line)
            )

            if relationship_match:

                source_id = (
                    relationship_match.group("source")
                )

                target_id = (
                    relationship_match.group("target")
                )

                properties = (
                    relationship_match.group("properties")
                )

                source = architecture.get_component(
                    source_id
                )

                target = architecture.get_component(
                    target_id
                )

                if source is None:
                    raise ArchitectureParseError(
                        f"Relationship references unknown "
                        f"source '{source_id}' "
                        f"on line {line_number}"
                    )

                if target is None:
                    raise ArchitectureParseError(
                        f"Relationship references unknown "
                        f"target '{target_id}' "
                        f"on line {line_number}"
                    )

                quoted_values = (
                    self._extract_quoted_strings(
                        properties
                    )
                )

                description = (
                    quoted_values[0]
                    if len(quoted_values) >= 1
                    else None
                )

                technology = (
                    quoted_values[1]
                    if len(quoted_values) >= 2
                    else None
                )

                architecture.relationships.append(
                    Relationship(
                        source_id=source_id,
                        target_id=target_id,
                        description=description,
                        technology=technology,
                    )
                )

                continue

            # ---------------------------------------------------------
            # Other model properties
            # ---------------------------------------------------------

            # These are intentionally ignored:
            #
            # description
            # technology
            # properties
            # tags already handled above
            #
            # They aren't required for ARCH-001.

        return architecture

    @staticmethod
    def _extract_quoted_strings(
        value: str
    ) -> list[str]:
        """
        Extract all quoted strings from a DSL expression.
        """

        return [
            match.group(1)
            for match in StructurizrParser
            .QUOTED_STRING_PATTERN
            .finditer(value)
        ]

    @staticmethod
    def _normalise_tag(
        tag: str
    ) -> str:
        """
        Normalise tags for deterministic comparisons.
        """

        return tag.strip().lower()

    @staticmethod
    def _remove_comments(
        content: str
    ) -> str:
        """
        Remove single-line comments.
        """

        lines = []

        for line in content.splitlines():

            cleaned = re.sub(
                r"//.*$",
                "",
                line
            )

            lines.append(cleaned)

        return "\n".join(lines)