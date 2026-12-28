# 21. The viewer poses by the same rules as the pipeline

Accepted 2026-11-25

A pose from the viewer is baked by the pipeline and posed by apps. All of them must compute the same pose.

**Decision.**
- The viewer opens and saves motion files in the public JSON form. It uses ports of the pipeline's rules, tested against its values ([ADR 18](18-reference-data-for-ports.md)).
- Editing changes only the named rotations of the rig. Sliders, saved files and copied states then describe what is shown.
- No slider or drag takes a joint further outside its limits ([ADR 22](22-limits-of-a-pose-are-data.md)). A limb that bends to its hold keeps only to the range of each joint.
- A pose that is already outside is shown as it is, with a note.
- Only the pipeline computes gravity. The viewer shows the angles as written.

**Rejected.**
- Correcting a loaded pose silently: it would no longer be the pose of the file.
- Opening the short YAML form: the viewer would need a parser for it.

**Consequences.** A change to a pose rule is made in both places. A new editing tool writes joint rotations, never moved geometry.
