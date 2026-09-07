ARCH-001 — direct UI → Database dependency.
    Frontend components must not interact directly with persistence components 

ARCH-002 — Circular Dependency.
    Identify all independent circular dependency groups in the architecture graph.
    
ARCH-003 — Maximum Outgoing Dependencies
    A component must not have more than 4 outgoing dependencies.
    
ARCH-004 - Layering Violation
    Dependencies must not travel upward through the architectural layer hierarchy. Same-layer dependencies and dependencies toward lower layers are permitted.
    
ARCH-005 - API → Database
    This means an API-layer component must not directly depend on a database.

ARCH-006 - Orphan Component
    A component with no incoming and no outgoing architectural dependencies.

ARCH-007 - External Boundary Violation
    A component tagged as external may access the internal architecture only through a component tagged api layer.

ARCH-008 - Maximum Dependency Depth
    The number of directed dependency edges in the longest valid dependency chain

ARCH-009 — Shared Database Dependency
    A database may be directly depended on by at most one service/application component.

ARCH-010 — Forbidden Direct Service-to-Service Dependency
    A component tagged Service Layer must not directly depend on another component tagged Service Layer.    