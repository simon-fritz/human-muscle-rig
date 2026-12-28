# 15. Poses and clips are data

Accepted 2026-11-24

People write poses and movements by hand or in the viewer. The pipeline and apps in Swift read them.

**Decision.**
- A pose or clip is data in a motion file. The public form is JSON with a schema that Swift decodes directly.
- The repository's own YAML may use a shorter form.
- The examples ship in a motion file of their own.
- Other moves live in `motion/`, outside the model files. They pass the same checks, except those that judge the model itself.
- A check looks at every frame of a clip.
- When the shoulder changes, a move keeps its form. Arms and shoulders are fitted again to where the hands hold.

**Rejected.**
- One form for both JSON and YAML: each loses what its readers need.
- The examples inside the metadata: every app would load them with its contract.
- Every move as an example: each adds size to every model file and time to every check.

**Consequences.** A new keyword must be an optional property. Only the pipeline works out limbs that hang by gravity, so the examples carry the resulting angles.
