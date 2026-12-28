# 8. Soft tissue is meshed and weighted as one

Accepted 2026-11-12

The source has one mesh for each muscle. Simplified or skinned one by one, neighbours leave gaps, sink into each other or tear.

**Decision.**
- Soft tissue is divided on one shared voxel lattice and meshed anew. Neighbours then tile without gaps.
- Muscles too thin for the lattice are meshed by themselves ([ADR 45](45-face-eyes-and-ears.md)).
- A muscle that is too thin in the source grows from its own surface into the free space round it.
- A structure that needs it takes weights only from the joints it attaches to.
- The baked shade takes each point as light as it looks at rest or in a few open poses.
- A highlight must show in every renderer.
**Rejected.**
- Filling a thin muscle by plain distance: it spreads behind other muscles and between the ribs.
- Dropping the weights a vertex cannot hold: the belly tears.
- Shading from the rest pose alone: a raised arm uncovers dark muscle that looks like a hole.

**Consequences.** Where the source has no border inside a mesh, the model draws its own. The code must say so.
