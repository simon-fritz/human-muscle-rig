# 32. Animations keep only the keys a player needs

Accepted 2026-11-26

Clips stored at every frame make the files large, and they grow with each example.

**Decision.**
- A clip keeps a key only where interpolation would miss the baked frame by more than a bound that no check can see. The bound stays.
- Every check reads the clips back as a player does.
- When the examples outgrow a size budget, the budget is raised (owner): the form of an example goes before the size of a file.
- The compressed GLB keeps the default encoding. It may shift the whole figure slightly, which is judged apart from deformation ([ADR 36](36-limits-follow-what-shows.md)).

**Rejected.**
- A looser bound to fit a budget: joints end up visibly off.
- Taking the example clips out of the model files to save room: the owner chose a larger budget instead.
- Cubic splines in glTF: the USDZ would not shrink.
- An exact encoding for the compressed GLB: much larger. It remains the way out for a motion that goes farther than the default can hold.

**Consequences.** A new example makes every model file larger.
