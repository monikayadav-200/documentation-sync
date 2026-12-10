# Architecture: Automated Documentation Sync

## Overview

A Python command reads a small JSON metadata file and generates a dedicated
Markdown summary. The same command runs locally and in GitHub Actions. On
relevant pushes, the workflow commits the summary back to the source branch if
it has changed.

## Components

| Component | Responsibility |
| --- | --- |
| `project-metadata.json` | Stores the name, description, and version to publish. |
| Python generator | Validates metadata, renders the summary, and writes it locally. |
| `docs/project-summary.md` | Contains the generated, human-readable summary. |
| GitHub Actions workflow | Runs the generator on relevant branch pushes and commits the changed summary. |
| Workflow commit script | Stages and pushes the generated summary, or skips the commit if it is unchanged. |
| Tests | Verify generation, validation, repeatability, and relevant workflow behavior. |

## Data flow

```text
Maintainer edits project-metadata.json
                |
                v
       Push to a repository branch
                |
                v
  GitHub Actions checks out that branch
                |
                v
    Python generator validates input
          |                 |
       invalid            valid
          |                 |
          v                 v
    Fail visibly    Generate Markdown summary
                            |
                            v
                 Has the summary changed?
                    |             |
                   no            yes
                    |             |
                    v             v
                   Done     Commit only summary
                            and push to branch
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
- Limit the workflow trigger to pushes that change the metadata file. The
  automated commit changes only the summary, so it does not trigger another
  sync run.
- Grant the workflow repository-contents write permission only, stage only the
  generated summary, and surface generation and push failures in the run.
- Pin third-party GitHub Actions to reviewed full commit SHAs. Treat branch
  names and metadata as data, not shell code; avoid printing metadata in logs.
- Keep the generated document separate from manually maintained documentation.

## Boundaries and operational limitations

- The workflow requires GitHub Actions to be enabled and allowed to write
  contents. Branch protection, rulesets, or a concurrent branch update can
  block the push; the workflow reports failure and a maintainer must resolve
  the cause or rerun it as appropriate.
- The workflow operates on branches in the repository where it is installed;
  it does not update fork branches or deleted branches.
- A missing metadata file, including in an otherwise empty checkout, is an
  error rather than a successful empty summary.
- Jira, Confluence, external APIs, and arbitrary-document synchronization
  are out of scope.
