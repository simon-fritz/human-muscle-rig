# 52. The camera behaves like CAD and medical image viewers

Accepted 2026-11-27

Visitors arrive knowing CAD programs and viewers of medical images and anatomy. A gesture or key that only this viewer has would have to be learned.

**Decision.**
- Mouse, trackpad, touch and keys do what they do in those programs.
- Every view can be reached without dragging or a gesture: each is also a button or menu item that names its key.
- Camera keys are single keys under the rule of [ADR 50](50-viewer-keyboard-and-assistive-technology.md), so typing in the panel never moves the view.
- The model's own coordinate axes show how the figure lies and give the views from each end.
- A pinch or wheel over the figure never zooms the page; elsewhere the browser keeps its own keys and gestures.

**Rejected.**
- A cube naming the sides of the figure: the axes cover less of the picture and also show how the model's coordinates lie.

**Consequences.** A new view or gesture also needs a way that uses neither drag nor gesture, and an entry in the help.
