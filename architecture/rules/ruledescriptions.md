ARCH-001 — direct WebApp → Database dependency.
    Frontend components must not interact directly with persistence components 

ARCH-002 — Circular Dependency: identify all independent circular dependency groups in the architecture graph.
    Circular dependencies are commonly represented as cycles in a directed architecture/dependency graph, and prior research has used graph-based techniques and strongly connected components for their detection. Farsi et al. (2022); Gamage and Perera (2021).

ARCH-003 — Maximum Outgoing Dependencies
    A component must not have more than 4 outgoing dependencies.
    
ARCH-004 - Layering Violation
    Dependencies must not travel upward through the architectural layer hierarchy. Same-layer dependencies and dependencies toward lower layers are permitted.
    
ARCH-005  Naming Convention
ARCH-006  Database Reverse Dependency
ARCH-007  External Boundary Violation
ARCH-008  API → Database
ARCH-009  Orphan Component
ARCH-010  Maximum Dependency Depth