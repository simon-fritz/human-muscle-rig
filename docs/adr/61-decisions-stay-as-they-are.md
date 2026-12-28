# 61. Decisions are records that stay as they are

Accepted 2026-12-28

Decision files were rewritten at every change and also held measurements, instructions and faults. With pull requests from outside, nobody could follow which decision an edit had changed.

**Decision.**
- A record holds one decision with its reasons, in words that survive a change of values, names and code.
- It is short and written in simple sentences.
- After acceptance only its status line changes. A changed decision is a new record, and the old one names it.
- A record comes with the change that decides it, and is accepted when that is merged. Most changes need none.
- Measurements stay in the pull request or commit, values in code and configuration, and instructions in the integration guide.

**Rejected.**
- Rewriting in place with dated notes: every pull request edits the same long files.
- A list of known problems beside the records: it only grows, because writing a problem down is easier than fixing it.
**Consequences.** Two open pull requests can take the same number. The one merged later takes the next. A test fails when an accepted record is edited or removed.