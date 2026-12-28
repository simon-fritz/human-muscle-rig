# 47. The interface is quiet, and colour has meaning

Accepted 2026-11-15

The viewer is one page for looking at the figure and how it moves. Anything else that draws the eye competes with it.

**Decision.**
- Little is on screen. Controls, type sizes and spacing are the same everywhere.
- Only the figure and its view move. The owner allows one animated control, the bar of a wait. It stands still when less motion is asked for.
- A strong colour means one thing: highlighted, stretched or in use. The interface is ink and grey.
- The model's axes and the joint handles are the only exceptions. They stay apart from the highlight, also with red-green colour blindness.
- Text, grounds and control edges keep WCAG AA contrast in both themes.
- One sign stands for one thing, and an action has one name everywhere.

**Rejected.**
- Animated panels and state changes: people watch the figure.

**Consequences.** Colours and type sizes come only from the shared style properties. A new control reuses an existing kind. A new meaning needs a new colour.
