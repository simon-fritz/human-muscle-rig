# 36. Check limits follow what shows

Accepted 2026-12-02

A movement that looks right must not fail because a limit is too tight. A later run must still show that nothing broke.

**Decision.**
- A limit lies between the worst case that looks right and the first that looks wrong. To find it, a case is moved in steps, measured and rendered on every model.
- A limit moves only on such a measurement and on renders that someone looked at. It never moves to make a case pass.
- One set of limits judges poses and clip frames.
- What is judged by sight counts only the directions an app's camera reaches.
- The measured values of the examples are recorded. A test fails when one gets worse by more than the noise of a rebuild.
- A shift of the whole figure is judged apart from deformation.

**Rejected.**
- Judging by the share of flipped triangles alone: most of these folds show in no view.
- Holding values to near equality: unchanged work read as worse on another machine.

**Consequences.** When a case looks right and fails, first change its fit. Record new values only on purpose.
