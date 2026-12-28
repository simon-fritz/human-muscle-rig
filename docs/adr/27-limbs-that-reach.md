# 27. Limbs bend to reach their holds

Accepted 2026-11-24

Joint angles written or interpolated one by one do not keep a hand or foot on its place.

**Decision.**
- A pose or key may name legs and arms that reach. Each bends to its held place after the figure is placed. The result is baked.
- A limb takes the angles nearest to the frame's own that meet its target. Pipeline and ports then arrive at the same result.
- A knee or elbow does not bend back past straight to get there.
- A hand keeps as much of its turn as its hold says. The pose lays the palm flat.
- A limb that cannot reach stops the pipeline and the reference runtime with a message. Dragging in the viewer does not stop.

**Rejected.**
- Damped least squares: the limbs miss their targets.
- Gauss-Newton from the frame's angles: the result depends on the path taken.
- Placing the root again and again: it stalls, so root and limbs are solved together.

**Consequences.** A change to the solver goes into the pipeline, the runtime and the integration guide.
