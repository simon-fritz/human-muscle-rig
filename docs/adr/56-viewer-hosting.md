# 56. The online viewer shows the released model

Accepted 2026-12-21

People should be able to try the model in a browser. They should see what they can download.

**Decision.**
- The viewer is hosted on GitHub Pages. It shows the viewer of `main` with the model of the last release.
- It is published at a release and on request, never by a push alone.
- GitHub builds it from the release files and checks their checksums. It goes through every pose and clip before the page goes online.
- The released model can have another skeleton than the current one. Then the moves made for it are kept and shown.

**Rejected.**
- Publishing at every push: unfinished work would go online many times a day.
- A release for each change of the viewer: every app that pins a release would have to follow.
- Building at home and pushing the built files: this trusts whatever lies there, and every clone carries the files.
- A list of moves the released model cannot take: nothing could be published until the next release.

**Consequences.** A change of the skeleton means keeping the released moves until the next release.
