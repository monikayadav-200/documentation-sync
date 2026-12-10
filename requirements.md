# Requirements: Automated Documentation Sync

## User story

As a project maintainer, I want a project summary generated from a small
metadata file and kept in sync automatically, so I do not have to update the
same information twice.

As a maintainer, I also want a reusable agentic SDLC to process user stories
from requirements through a reviewable pull request, so that each stage has
documented evidence and I remain responsible for the final merge.

## Scope

Generate `docs/project-summary.md` from `project-metadata.json` in the
repository root. The summary is a dedicated generated document, not a
replacement for a manually maintained README.

## Functional requirements

1. The metadata file is a JSON object with `name`, `description`, and `version`
   fields. These fields contain strings.
2. The generated Markdown document contains the three fields with clear labels.
   A missing, empty, or whitespace-only field is displayed as `Not Found`.
3. Only these three fields are included in the generated document. Other
   metadata fields are ignored.
4. A local command generates or updates the document. Running it again with
   unchanged input leaves the output unchanged.
5. A metadata change pushed to `master` starts an agentic SDLC run. The run
   proposes a generated summary in a separate pull request for human review.
   The workflow never commits the generated summary directly to `master`.
6. A missing metadata file, invalid JSON, a non-object JSON value, or a
   non-string value in one of the three fields produces a clear error and a
   nonzero exit status. The generator does not replace the existing document
   when input validation fails.
7. An issue labeled `sdlc` starts a run for that issue's user story. Only
   trusted repository collaborators may trigger the workflow.
8. The orchestrator delegates requirements, architecture, design review,
   planning, implementation, code review, verification, and release
   preparation to specialized agents in dependency order. It updates the root
   requirements, architecture, design review, and plan documents.
9. The orchestrator must stop and report an unclear story, unavailable agent,
   failed review, or failed verification rather than request a PR. Failures
   before the agent can report are visible in the Actions run. The PR contains
   a summary, file changes, actual test evidence, limitations, and a reviewer
   checklist. A human reviews and merges it.

## Non-functional requirements

- Use Python and its standard library; no third-party packages or external
  APIs are required for generation.
- The output is deterministic and readable as Markdown.
- The agent receives read-only GitHub permissions; separately controlled safe
  outputs create PRs and report blockers. Story content is untrusted data.
- Do not put secrets in metadata fields intended for publication. The
  generator does not scan for secrets; the three selected fields are published
  as supplied.
- Provide instructions for local use, automation, and troubleshooting.
- Cover successful generation, missing and empty fields, invalid input,
  unchanged output, and workflow behavior with suitable tests or checks.

## Constraints and limitations

- GitHub Actions, a Copilot credential, and permission for Actions to create
  pull requests are required. Repository policies may block PR creation.
- Metadata pushes to feature branches do not trigger this workflow; updates
  are proposed after a change reaches `master`. The summary may therefore be
  temporarily stale until its PR is merged.
- Each run updates shared root SDLC documents. Concurrent runs can produce
  conflicting PRs requiring human resolution.
- Integrations with Jira, Confluence, other APIs, and synchronization of
  arbitrary documentation are out of scope.

## Acceptance criteria

- Given valid metadata, the local command creates a Markdown summary containing
  the name, description, and version.
- Given a missing or blank field, that field appears as `Not Found`.
- Given invalid or missing input, the command fails clearly without replacing
  an existing summary.
- Given a metadata change pushed to `master`, a successful run proposes the
  updated summary in a PR rather than pushing it directly to the base branch.
- Given a sufficiently specified issue labeled `sdlc`, a successful run
  produces a human-reviewable PR with SDLC documents and verification evidence.
- Given an ambiguous story or failed verification, the workflow reports the
  blocker and does not request a PR.
- Running the local command twice without changing metadata produces identical
  output.
