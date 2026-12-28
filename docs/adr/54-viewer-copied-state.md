# 54. A copied state rebuilds what was seen

Accepted 2026-11-15

Flaws are reported from the viewer. A description or a screenshot is not enough to see them again.

**Decision.** The Debug tab gives a text state that holds all it takes to rebuild the view. This includes an open motion file and a clip being made. A pose or clip is named by a key that says where it comes from, so the one shown is the one rebuilt and saved. States copied from older versions keep loading; what they do not record takes the value that was true when they were copied.

**Consequences.** Every new choice that changes the picture is added to the state. Renaming or removing a state field needs a way to read the old one. A library entry is rebuilt only where the same library is present.
