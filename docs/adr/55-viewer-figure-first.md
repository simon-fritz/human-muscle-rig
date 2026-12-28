# 55. The figure shows first, the rest loads as needed

Accepted 2026-12-23

The viewer has several models, two bodies and libraries of motion. Loading all of it first would delay the first picture.

**Decision.**
- The first picture waits only for what it shows. The rest loads later or when first chosen.
- A choice shows as chosen at once. A long load can be cancelled. A failed one is tried again when chosen again.
- A change of body swaps the figure on the page. The old one stays until the new one is there. View, highlights and pose carry over.
- Compared figures share pose, time, camera and selection. They differ in the model or the body alone.

**Rejected.**
- The lighter model first, then the full one: the picture changes before the visitor's eyes.
- Reloading the page for another body: figure and interface vanish.
- Loading both bodies at the start: twice the download for something rarely used.
- Comparing models and bodies at once: the panes are too small to read.

**Consequences.** Bodies must share the names of poses and clips. What is written on one body stays with that body.
