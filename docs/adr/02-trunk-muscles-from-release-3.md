# 2. Trunk muscles that release 4.0 lacks come from release 3.0

Accepted 2026-12-22

BodyParts3D 4.0 lacks several muscles of the trunk, among them the rectus abdominis and the latissimus dorsi.

**Decision.** They come from release 3.0, which is under CC BY 4.0 as 4.0 is. It shows the same man in another posture, so one smooth map, fitted on bones and muscles that both releases have, carries it onto 4.0.

**Rejected.**
- Building them by script from what lies around them: compared with the source's muscles, their place, reach and volume came out clearly wrong.
- A source under ShareAlike: see [ADR 1](01-permissive-sources.md).

**Consequences.** The build depends on two releases of the source. What only 3.0 has goes along on a map fitted to other parts. After a change of that map, look at it beside its neighbours.
