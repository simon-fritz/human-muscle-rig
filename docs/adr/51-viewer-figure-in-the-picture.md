# 51. The figure stays in the picture

Accepted 2026-12-24

A visitor who turns, zooms or changes the pose must not lose the figure, and like poses must be comparable. A general-purpose orbit control knows a camera's place and no figure.

**Decision.**
- The viewer has its own camera, apart from the code that knows the figure.
- A view that shows the whole figure goes on showing it whole, through poses, clips, turns and window shapes. It does not move where the next pose already fits.
- A closer view stays with the place on the body it looks at.
- However the view is moved, some part of the body stays near the middle.
- What would stand between the figure and the view is shown from another side or seen through.
- A camera set by a state or a tool is left alone until someone moves it by hand.
- Undo never moves the view. "Previous view" does that.

**Rejected.**
- The orbit control that comes with three.js: every rule above had to be worked round it.

**Consequences.** Every new way of moving the view or changing the figure has to keep these rules.
