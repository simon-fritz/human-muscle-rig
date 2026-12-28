# 26. A clip made in the viewer is an ordinary motion file

Accepted 2026-11-25

A user should be able to make a movement by posing the figure, and use the result outside the viewer.

**Decision.**
- A clip made in the viewer is an ordinary motion file: keys at times, each with a pose, what it holds and which limbs reach. It is played by the reference runtime and judged as any file is.
- What the format refuses, the clip maker refuses at once and says why.
- What the clip maker cannot set in an opened clip, it keeps.
- Muscle effort worked out for a movement is dropped when its keys change.

**Consequences.** A new option of the format does not need a control in the viewer, but editing a clip must not lose it.
