# 60. The viewer works out its own shade for every picture

Accepted 2026-12-27

The model's baked shade has one value per vertex, but the lines between muscles are finer. Close up the shade smears, and it stays that of the rest pose.

**Decision.**
- The viewer computes shade and lines on screen, from what is shown in the pose shown.
- Materials read it where they read the baked value, so highlights work unchanged.
- A slow graphics card gets a coarser shade, then the baked one, without a switch.
- Pictures for checks keep the baked shade ([ADR 53](53-viewer-reference-picture.md)).

**Rejected.**
- Reading the pipeline's lattice for each pixel: blotches on thin sheets, a larger download, and the shade of the rest pose.
- The ambient occlusion that comes with three.js: it knows no structures and draws no line where two lie flush.

**Consequences.** No pixel check of the pipeline sees this shade. The viewer's tour compares it with the baked one. Apps still see the baked shade.
