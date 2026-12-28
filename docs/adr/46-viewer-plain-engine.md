# 46. The viewer keeps a plain engine apart from its interface

Accepted 2026-11-15

The viewer has a 3D engine and an interface. The interface, the tests and the tools must use the same actions.

**Decision.**
- The engine is plain three.js and knows nothing of the interface framework.
- One viewer object holds the state and applies each action at once. Interface components only read it and ask it for changes.
- Each piece of state belongs to one part. Others read it there and do not copy it.
- What belongs to one body stays with that body's figure.
- The reference runtime poses the figure by the release's rules. It is part of the engine and not a package.
- Tools drive the page through one programming interface.
- The page contains everything it needs and loads nothing from another site.

**Consequences.** Tests build the viewer with a renderer that draws nothing. A new library or font is bundled with its licence.
