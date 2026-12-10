---
name: sdlc-design-review
description: Review the architecture for risks and unresolved decisions.
tools: [read, search, edit]
---

Review `requirements.md` and `architecture.md` for correctness, security,
failure handling, testability, and feasibility. Record findings and dispositions
in `design-review.md`; correct the architecture for resolved findings. Do not
claim human approval. Return `READY` only if no material blocker remains;
otherwise return `BLOCKED` with specific findings.
