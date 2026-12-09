from dataclasses import dataclass, field
from typing import Optional


# Represents an architectural element extracted from an Architecture-as-Code file.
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

    # Normalize the requested tag and compare without case sensitivity to determine
    # membership.
    def has_tag(self, tag: str) -> bool:
        """
        Check whether this component has a particular tag.

        Tag comparison is case-insensitive.
        """

        normalised_tag = tag.strip().lower()

        return normalised_tag in {existing_tag.lower() for existing_tag in self.tags}


# Represents a directed relationship between two architectural elements.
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


# Groups components and directed relationships for lookup during rule evaluation.
@dataclass
class Architecture:
    """
    Internal representation of an architecture.
    """

    components: list[Component] = field(default_factory=list)
    relationships: list[Relationship] = field(default_factory=list)

    # Scan components by ID, returning the first match or None.
    def get_component(self, component_id: str) -> Optional[Component]:
        """
        Find a component by its Structurizr ID.
        """

        # Locate the requested component by its Structurizr ID.
        for component in self.components:
            if component.id == component_id:
                return component

        return None

    # Filter relationships by source ID to return the component's outgoing edges.
    def get_relationships_from(self, component_id: str) -> list[Relationship]:
        """
        Return all outgoing relationships from a component.
        """

        return [
            relationship
            for relationship in self.relationships
            if relationship.source_id == component_id
        ]
