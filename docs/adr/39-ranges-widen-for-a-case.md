# 39. A joint range widens only for a case that needs it

Accepted 2026-12-03

Motion files from outside ask for rotations past a joint's range. Widening every range that is asked for would leave limits that no body has.

**Decision.**
- First fit the case within the ranges, moving other joints as a body would, for example tipping the pelvis in place of more hip extension.
- A range widens only when the case cannot be fitted. First the case is stepped past the limit, measured and rendered on every model of the release.
- It ends where a real joint stops, even where the model would still look right further on. The one exception is the arm behind the body ([ADR 38](38-arm-behind-the-body.md)).

**Rejected.**
- More side bend of the wrist for a narrow grip: the arm's reach stops it, not the wrist.
- More hip range for a back leg flat on the floor: tipping the pelvis or turning the hip less does it within the range.

**Consequences.** A request for more range comes with the case that fails, and the values live with the limits.
