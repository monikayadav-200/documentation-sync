# Documentation Sync

This project generates a Markdown summary from `project-metadata.json`. A
GitHub Agentic Workflow also coordinates a reusable SDLC for metadata updates
and issue-based stories, proposing changes for human review.

## Run locally

Install Python 3, then run these commands from the repository root:

```sh
python3 sync_docs.py
python3 -m unittest discover -s tests -v
```

Edit the `name`, `description`, and `version` strings in
[`project-metadata.json`](project-metadata.json), then run the generator.
The output is [`docs/project-summary.md`](docs/project-summary.md). Missing or
blank fields appear as `Not Found`. Other metadata fields are ignored. Do not
put secrets in the three published fields: the generator does not detect them.

The generator reports missing files, invalid JSON, and invalid field types as
errors. Fix the input and rerun it; validation errors do not replace the
existing summary.

## Agentic SDLC

The [workflow](.github/workflows/agentic-sdlc.md) coordinates specialists for
requirements, architecture, design review, planning, implementation, code
review, verification, and release preparation. Their reusable profiles are in
[`.github/agents/`](.github/agents/). The workflow defines native subagents and
instructs each one to follow its corresponding profile.

It starts when either:

1. A push to `master` changes `project-metadata.json`; or
2. A collaborator with write access applies the `sdlc` label to an issue
   containing a clear story and acceptance criteria.

The orchestrator updates the root SDLC documents and, when all stages succeed,
requests a pull request. A person reviews and merges the PR; automation never
merges it. For metadata changes, the summary can be stale between the metadata
push and the summary PR being merged. Metadata changes on feature branches do
not trigger this workflow.

If requirements are unclear, a specialist is unavailable, or verification
fails, the workflow is instructed to report a blocker instead of requesting a
PR. Model-based stages are not deterministic: inspect the run and review all
changes and test evidence. This is an instruction to the model, not an
independent guarantee that every stage or story-specific check was completed.
The workflow also runs the existing Python test suite in a network-isolated
post-step and blocks safe outputs if the agent job fails. Multiple runs edit
the same root documents and can produce conflicting PRs. Before merging a
summary PR, check that its metadata still matches the current `master` branch.

### Setup

1. Install and enable this workflow on the repository's `master` branch.
2. Enable GitHub Actions and allow Actions to create pull requests in the
   repository's Actions settings. Branch rules may require additional review.
3. For this personal repository, create a fine-grained personal access token
   with **Account permissions > Copilot Requests > Read**, and save it as the
   Actions secret `COPILOT_GITHUB_TOKEN`. Follow the
   [official authentication guide](https://github.github.com/gh-aw/reference/auth/#copilot_github_token).
   Never paste the token into an issue, a file, or chat. Copilot and Actions
   usage may be billed.
   Keep `copilot-requests: none`: `write` uses organization billing and ignores
   this secret, so it is not appropriate for a personal repository.
4. Create an `sdlc` issue label. Only trusted collaborators should apply it:
   issue text is untrusted and must not contain credentials.

After setup, edit metadata and push it to `master`, or label a story issue.
Inspect the run in **Actions** and review the resulting PR or blocker report.
Authentication and other early workflow failures may only appear in the run
logs, before an agent can report a blocker.
For a blocked issue, clarify it and remove and reapply the label to start
another run. For a failed run, inspect its logs and rerun after resolving the
problem. Concurrent or stale PRs may require manual conflict resolution.

The workflow uses Python-based checks for this project. Stories requiring
unavailable tools or access must be reported as blocked, not claimed verified.
Protected workflow, agent, and dependency configuration files are subject to
the agentic workflow's safe-output policy and may require separate human work.

### Maintaining the workflow

Install the [GitHub Agentic Workflows CLI extension](https://github.github.com/gh-aw/setup/cli/)
and run `gh aw compile agentic-sdlc` after changing the source workflow.
Review and commit both the Markdown source and generated `.lock.yml`. The
compiled workflow pins actions and containers; review pin updates before use.
Compilation alone does not verify live agent delegation or PR creation.
The workflow disables model routing to test non-routed model selection.
This does not guarantee support for Auto-only accounts. After changing and
merging the workflow, remove and reapply an issue's `sdlc` label to run the new
revision; rerunning an older failed run uses its original workflow revision.

## Project documents

- [Requirements](requirements.md)
- [Architecture](architecture.md)
- [Design review](design-review.md)
- [Implementation plan](impl-plan.md)
- [Changelog](CHANGELOG.md)
