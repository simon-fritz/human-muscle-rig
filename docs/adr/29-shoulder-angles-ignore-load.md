# 29. An arm's angles mean the same with and without load

Accepted 2026-11-26

A body turns the shoulder blade up with a raised arm, with or without weight on the arm. Load changes how high and how far round the blade sits.

**Decision.** There is no separate shoulder behaviour for arms that bear weight. A pose states the difference itself, by how far the shoulder is drawn up and where the blade sits.

**Rejected.**
- A switch for weight-bearing arms: the same arm angles would mean different things from pose to pose, in every runtime and its types.

**Consequences.** Poses under load set how far the shoulders are drawn up, and the blade's height and protraction.
