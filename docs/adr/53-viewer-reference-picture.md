# 53. Pictures for checks do not depend on the visitor

Accepted 2026-11-16

Verification pictures are compared pixel by pixel and stand for what an app shows. Theme, scene and other choices a visitor makes would change them.

**Decision.** With the interface hidden, the viewer draws one fixed reference picture. It has the light theme, a plain background and the baked shade. It has no floor, no centre of mass mark and no transitions. A debug state shows what it records without changing what the visitor has chosen.

**Consequences.** Every new scene or look option must be off, or fixed, in the reference picture. A change that only concerns the interface must leave the verification pictures pixel-identical.
