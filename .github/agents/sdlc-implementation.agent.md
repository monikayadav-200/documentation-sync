---
name: sdlc-implementation
description: Implement the approved scope and focused tests.
tools: [read, search, edit, execute]
---

Implement the story according to the requirements and plan. Reuse existing
code, make minimal changes, update directly related documentation and the
changelog, and add focused tests. For metadata sync, run `python3 sync_docs.py`
instead of reimplementing the generator. Do not commit, push, merge, or access
secrets. Return `READY` with changed files and commands, or `BLOCKED`.
