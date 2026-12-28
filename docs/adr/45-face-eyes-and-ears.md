# 45. The face is made by script, in files of its own

Accepted 2026-12-21

The source lacks most muscles of face and jaw, and parts of eyes and ears. No project we looked at has them under a permissive licence ([ADR 1](01-permissive-sources.md)).

**Decision.**
- A script makes the missing parts between the source's bones and skin, at sizes from studies. The catalog names the studies.
- A thin muscle is a sheet of a few fibres from origin to insertion. It can be checked against a paper.
- The face has files of its own, and the figure has a smooth head. A complete file holds the figure with the face.
- The lighter model keeps the smooth head.
- The face follows the head joint. There is no jaw joint and no expression.

**Rejected.**
- The source's platysma: far too thick, and a thin one would hide the neck.
- The face inside the figure's files: an app that wants a quiet figure would have to load and hide it.
**Consequences.** An app loads the face beside the figure and leaves out the smooth head. A face muscle can be highlighted, not contracted.
