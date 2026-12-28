# 22. What a body can take is data

Accepted 2026-12-22

With a range for each rotation alone, a pose could take every joint to its end at once. No body can do that.

**Decision.**
- What a body can take is data with one source. Pipeline, metadata, viewer and apps ask it the same way. The rig itself stops nothing.
- The data has a range for each rotation, and rules that take away from the ranges. Simple shapes keep a limb out of trunk, head and other limbs.
- The outer end of a range is what a very flexible person reaches. The easy end is what an untrained person does.
- The rules for an arm go by where it points and how far it turns there.
- Numbers come from the literature where it has them.

**Rejected.**
- Limits for single pairs of rotations, without a check: a limit depends on more than the pair it names.
- Shapes set by eye: a hand could pass deep into the back.
**Consequences.** Shapes are fitted to each body and tested against the surface. After a changed rule, pipeline and runtime must still agree.
