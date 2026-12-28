# 42. Contact with equipment is measured through the body

Accepted 2026-12-03

A check of the body's points alone misses a thin bar in a limb. The bar can pass between two points, and its depth reads too small.

**Decision.**
- Contact is measured from both sides, and the deeper value counts.
- The body's points are tested against the prop. The prop's lines (axes, box edges, straps) are tested against the closed surface of the body.
- Held places are included.
- One closed surface stands for every model, because the meshes of the full model are open.

**Rejected.**
- Points all over the props: far too many per frame.
- The full model's own surfaces: they are open and have no inside.
- The distance to the nearest point of the body: it reads too long at a held hand.
- Leaving held places to the body's points: a thumb through its bar would pass.

**Consequences.** A new kind of prop must give its solid as lines. Very thin boxes, and creases that the closed surface fills, are not judged correctly.
