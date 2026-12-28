# 28. Any place on the skin can hold, also another limb

Accepted 2026-11-26

A body rests on more than hands and feet, and one limb can rest on another part of the body.

**Decision.**
- Places on the skin are named anchors. One that another part of the body can be held on has the direction in which it faces out of the body.
- One place of the body may be held on another. Such a hold does not move the figure: the angles of the pose have to meet it, and it is judged.
- A motion file may add anchors of its own, in the same form as the built-in ones. It may not reuse their names.
- Balance counts everything that touches the floor ([ADR 20](20-balance.md)).

**Rejected.**
- Moving the figure to close a hold between two of its own places: moving the whole body cannot bring them together.

**Consequences.** Whoever writes a pose with a limb on the body fits its angles by hand. Without such a hold, limbs are only kept from lying too deep in each other ([ADR 22](22-limits-of-a-pose-are-data.md)).
