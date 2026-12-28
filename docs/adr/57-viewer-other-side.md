# 57. The other side is mirrored at one place

Accepted 2026-12-22

Motion files keep one side of a one-sided movement. Its other side is the mirror image, and viewers want to see it without a second copy of the data.

**Decision.**
- One switch mirrors whatever is shown and stays on until switched off.
- The mirroring happens where a pose or clip frame is put onto the model, so that everything reading the shown pose reads the side shown.
- The camera goes across with the figure, so the picture becomes its own mirror image.
- Editing always works on the side written and switches the mirror off.

**Rejected.**
- A camera that stays: a near limb can hide the one of interest, and a figure off the middle leaves the picture.
- Taking the mirrored pose over for editing: holds, keys and the saved file would name equipment on the other side.

**Consequences.** New code reads the shown pose from the model, not from the file, or it shows the wrong side.
