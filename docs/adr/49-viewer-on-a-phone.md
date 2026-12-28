# 49. One viewer with a second layout for phones

Accepted 2026-12-21

A phone is a small screen worked by touch. The desktop layout does not fit on it.

**Decision.** Desktop and phone are two layouts of one viewer, sharing engine, state, lists and texts. A phone is a small touch screen, not a narrow desktop window. On it the figure has the screen, and the tabs sit at the foot as sheets. Tools are named in words, because a finger cannot point to reveal a name. Work meant for a desk is left out.

**Rejected.**
- A separate app or page for phones: every change made and checked twice.
- The desktop layout made narrower: the tool rail covered the figure and lists showed almost nothing.

**Consequences.** Every interface change is looked at in both layouts. A new control needs a place on the phone or an explicit omission, and must not rely on hover or keys there.
