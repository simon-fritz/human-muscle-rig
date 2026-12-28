# 34. A figure lying on its trunk rolls to rest

Accepted 2026-11-28

A figure that lies on its trunk has no hands or feet to place it by. Its angles do not say how it rests.

**Decision.**
- A figure held only by its whole surface, on a level plane, rolls under gravity. It stops when its centre of mass lies over what touches.
- The turn comes from each frame's own pose, never from the frame before. The same pose then rests the same way, and a loop closes.
- No other hold works this way, nor does the whole surface together with another place.

**Rejected.**
- Rolling about the pivots: contacts slide more, and clips need state across frames.
- Fitting the contacts to an earlier frame: a limb that slides along the floor drags the body with it.
- Anchors on the chest or side: the roll needs none.

**Consequences.** A port needs the segment masses from the metadata. A trunk that curls up from the floor is held by back and feet. Held by its whole surface, it would roll back onto the spine.
