# 48. What changes the picture sits on the figure, what one chooses from in the panel

Accepted 2026-11-27

Tools, lists and settings compete for room with the figure, which comes first.

**Decision.**
- What changes how the figure is drawn or seen lies over the stage.
- Things to choose from (structures, poses, clips, joints) are in the panel. Settings of the page are at its head.
- Tools over the stage never cover one another.
- A structure has the same menu wherever it is named.
- One action resets the view to that of a first visit and keeps what is looked at.
- A phone has a layout of its own ([ADR 49](49-viewer-on-a-phone.md)).

**Rejected.**
- A toolbar along the top: 3D anatomy viewers put their tools beside the figure.
- View buttons in the middle of the edge: too far from full screen.
- View buttons in a row: they push the player and legend under the figure's feet.

**Consequences.** A new tool follows these rules. It is checked in small and short windows and in full screen. Credit and licences stay reachable in every layout.
