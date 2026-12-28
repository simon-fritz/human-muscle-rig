# 18. Ports are tested against the pipeline's own values

Accepted 2026-11-25

An app that writes the pose rules in its own language cannot tell which rule it got wrong by looking at the figure.

**Decision.** The release carries a reference file that the pipeline writes from its own values. It holds an input motion file and the result of every step of posing it. Each step starts from the file's value of the step before. It is self-contained. The integration guide says how to read it.

**Consequences.** A new or changed pose rule needs a case in the file. Steps that only the pipeline computes are left out, and so is the lighter model, since placement runs on the full one.
