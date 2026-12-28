# 58. A choice counts at once and is drawn on its way

Accepted 2026-12-24

A figure that jumps between poses is hard to follow. A movement that must finish first slows down people who step through a list.

**Decision.**
- The chosen pose or clip is the state of the figure at once. Lists, sliders, colours and copied states show it.
- Only the picture follows. It starts from where the figure is, at its present speed, and the difference fades out (inertialization).
- Joints follow the rules of the rig all the way. The body as a whole moves as one screw motion.
- Where a hand moves something, the picture follows at once.
- There is no transition for tools, or where less motion is asked for.

**Rejected.**
- A cross-fade of two pictures: it shows two bodies.
- A blend of fixed length: it halts people who step through a list.
- Moving the body in a straight line: a body that turns over passes through the floor.

**Consequences.** Code reads the chosen state, never the picture on its way. Nothing may wait for a movement to end.
