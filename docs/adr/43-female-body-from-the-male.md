# 43. The female body is derived from the male one

Accepted 2026-12-18

Apps need a woman's figure. No separately modelled female muscles ship under a permissive licence ([ADR 1](01-permissive-sources.md)).

**Decision.**
- A script carries the source's man to a woman's proportions. Each measure is his, times the ratio of women's to men's means.
- One continuous map moves bones and soft tissue, so no gap opens.
- Her full model has the same structures, faces and cells as his. Her lighter model and her joints are made anew by the same rules.
- Motion is written once and carried to her. The angles change as little as possible, so that she touches what he touches.
- Her files are apart from his. The same checks and limits judge both.

**Rejected.**
- Scaling each structure by itself: gaps and overlaps at every border.
- A blend between the bodies in one file: an app shows one and would load both.
- Angles written by hand for each body: every pose would be written twice.

**Consequences.** A file of one body must not be placed on the other. Change the male source and carry it again. Do not edit her result.
