# Architecture: Automated Documentation Sync

## Overview

A Python command generates a Markdown summary from JSON metadata. A GitHub
Agentic Workflow orchestrates SDLC specialists for metadata changes on
`master` and for issues labeled `sdlc`. Successful runs propose changes in a
PR; a human reviews and merges it.

## Components

| Component | Responsibility |
| --- | --- |
| `project-metadata.json` | Stores the name, description, and version to publish. |
| Python generator | Validates metadata, renders the summary, and writes it locally. |
| `docs/project-summary.md` | Contains the generated, human-readable summary. |
| Agentic workflow and orchestrator | Dispatches SDLC stages and requests a PR or reports a blocker through safe outputs. |
| Specialist agents | Produce requirements, architecture, design review, plan, implementation, review, verification, and PR description. |
| Tests | Verify generation, validation, repeatability, and relevant workflow behavior. |

## Data flow

```text
Metadata push to master OR trusted collaborator labels an issue "sdlc"
                              |
                              v
        Orchestrator delegates the eight stages sequentially
                              |
               +--------------+--------------+
               |                             |
          Blocked or failed             All stages ready
               |                             |
               v                             v
     Report for human attention    Create PR via safe output
                                             |
                                             v
                                  Human reviews and merges
```

For local use, the maintainer runs the generator directly, without GitHub
Actions.

## Design decisions

- Use Python's standard library for JSON handling, file operations, and tests;
  no application dependencies or external service calls are needed.
- Validate the JSON object and selected field types before writing output.
  Missing and blank selected fields render as `Not Found`; invalid input fails
  without replacing an existing summary.
- Create the initial summary with the local command. Installing the workflow
  alone does not trigger a sync if the metadata file has not changed.
- Render only the three selected fields. Other metadata is not copied into the
  document. Maintainers must not put secrets in fields intended for publication.
- Make output deterministic so repeat runs do not create unnecessary commits.
- Restrict the push trigger to metadata changes on `master` and the issue
  trigger to the `sdlc` label. PRs updating the summary do not change metadata
  for the metadata story and thus do not cause a sync loop.
- Give the agent read-only repository permissions; use separate safe-output
  jobs to create a PR or report a blocker. A human merges the PR.
- Pin third-party GitHub Actions to reviewed full commit SHAs. Treat branch
  names and metadata as data, not shell code; avoid printing metadata in logs.
- Keep the generated document separate from manually maintained documentation.

## Boundaries and operational limitations

- The workflow requires GitHub Actions, Copilot authentication, and permission
  for Actions to create pull requests. Branch rules and repository policies
  may require maintainer action.
- Shared root documents and concurrent runs may cause PR conflicts. Feature
  branch metadata changes do not trigger the workflow until merged to `master`.
- A missing metadata file, including in an otherwise empty checkout, is an
  error rather than a successful empty summary.
- Jira, Confluence, external APIs, and arbitrary-document synchronization
  are out of scope.
