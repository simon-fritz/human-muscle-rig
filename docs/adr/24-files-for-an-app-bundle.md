# 24. Release files are made to sit in an app bundle

Accepted 2026-11-25

An app copies the files into its own bundle, keeps motion it baked, and must know what it copied.

**Decision.**
- Every file name begins with `human-muscle-rig.`, so that no name meets one of the app's. The metadata gives every path.
- A clip also ships as compressed JSON, in the form that apps already read for motion files.
- The metadata has a checksum over joints, structure ids and anchors. While it is the same, baked motion still fits.
- The lighter model also ships without animation.
- Commit and build time stand in a separate build record. Unchanged sources then give unchanged files everywhere else.
- The shipped notice links to the repository online.

**Rejected.**
- A binary clip format of our own: smaller, but one more reader to write, and large rounding errors.
- Build time in the metadata: every checksum would change.

**Consequences.** A renamed file, or a change of what the checksum covers, takes a major version ([ADR 4.4](04.4-a-release-is-a-contract.md)).
