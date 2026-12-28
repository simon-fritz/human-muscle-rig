# 10. Equipment is plain shapes beside the figure, which is placed to meet them

Accepted 2026-11-16

A figure needs bars, walls and boxes in every app, and has to stay on them as it moves.

**Decision.**
- Equipment is a named setup of a few plain shapes. It ships beside the figure, not inside its files.
- A pose or clip names the places on the body that are held. The pipeline places the figure to meet them and bakes the result.
- Words for how a prop looks are optional. An app that ignores them shows the same exercise.
- Looks are made by code, without picture files.
**Rejected.**
- Props inside the figure's file: all props show at once and can be picked.
- A bent bar with its legs as one prop: an app that does not know the bend draws a bar in the air.
- Arm and shoulder blade interpolated together, so that a held hand keeps its path: this changes every clip.
**Consequences.** Each new word is one more thing for every app to draw. An edge that a hand or foot rests on stays barely rounded, or the skin floats over it.
