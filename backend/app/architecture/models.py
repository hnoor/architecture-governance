from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Component:
    """
    Represents an architectural element extracted from
    an Architecture-as-Code file.
    """

    id: str
    name: str
    element_type: str
    tags: list[str] = field(default_factory=list)
    parent_id: Optional[str] = None

    def has_tag(self, tag: str) -> bool:
        """
        Check whether this component has a particular tag.

        Tag comparison is case-insensitive.
        """

        normalised_tag = tag.strip().lower()

        return normalised_tag in {
            existing_tag.lower()
            for existing_tag in self.tags
        }


@dataclass
class Relationship:
    """
    Represents a directed relationship between
    two architectural elements.
    """

    source_id: str
    target_id: str
    description: Optional[str] = None
    technology: Optional[str] = None


@dataclass
class Architecture:
    """
    Internal representation of an architecture.
    """

    components: list[Component] = field(default_factory=list)
    relationships: list[Relationship] = field(default_factory=list)

    def get_component(
        self,
        component_id: str
    ) -> Optional[Component]:
        """
        Find a component by its Structurizr ID.
        """

        for component in self.components:
            if component.id == component_id:
                return component

        return None

    def get_relationships_from(
        self,
        component_id: str
    ) -> list[Relationship]:
        """
        Return all outgoing relationships from a component.
        """

        return [
            relationship
            for relationship in self.relationships
            if relationship.source_id == component_id
        ]