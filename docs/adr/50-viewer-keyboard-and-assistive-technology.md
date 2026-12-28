# 50. Everything in the viewer works by keyboard and assistive technology

Accepted 2026-11-27

A 3D figure that needs a mouse shuts out people who use a keyboard or a screen reader.

**Decision.**
- The aim is WCAG level AA.
- Lists, toolbars, menus and dialogs follow the standard ARIA patterns, with one Tab stop for each group.
- Single-key shortcuts work only while the figure, its controls or the list concerned has focus. Escape goes one step back.
- Viewing and posing with a pointer also work another way, through a list, a slider or a menu.
- Hints are the viewer's own and also show on keyboard focus. There is no native `title`.
- Changes that only show on screen are announced after they settle.

**Rejected.**
- Arrow keys on the figure that step through poses: a slip loses the pose, and undo does not bring it back.
- Tabs that open as focus moves: the joint tab would take over the pose.

**Consequences.** A new control needs a name, a keyboard way and a place in the help. The automated check covers only a part. Screen readers and browsers are checked by hand.
