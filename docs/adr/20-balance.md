# 20. Whatever something holds is judged for balance

Accepted 2026-11-25

A pose can look right although no body could hold it. The pipeline, and an app that ports it, must find that from the data.

**Decision.**
- The centre of mass is the weighted mean of body segments. Their masses and centres come from published tables.
- The support is the smallest convex area round all skin that touches the floor, seen from above. [ADR 41](41-balance-on-equipment.md) covers equipment.
- Every pose and clip frame that something holds is judged. On the floor the centre of mass must lie inside the support by a margin.
- A frame of a clip may instead be carried by its movement.
- A figure in the air is not judged.
- A pose without a hold that is a key of a clip is judged in that clip.

**Rejected.**
- Filling the posed surface to find the centre of mass: the model has no organs, and a port would need more data.

**Consequences.** A pose must keep its weight over what touches. The masses are those of people of average build. The support is bare skin, not a shoe.
