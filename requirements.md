# Requirements: Automated Documentation Sync

## User story

As a project maintainer, I want a project summary generated from a small
metadata file and kept in sync automatically, so I do not have to update the
same information twice.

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
5. A GitHub Actions workflow runs the generator when the metadata file changes
   on a branch pushed to the repository. If the generated document changes,
   the workflow commits and pushes that document back to the same branch.
   If it does not change, the workflow does not create a commit.
6. A missing metadata file, invalid JSON, a non-object JSON value, or a
   non-string value in one of the three fields produces a clear error and a
   nonzero exit status. The generator does not replace the existing document
   when input validation fails.
7. Workflow failures, including failed commits or pushes, are visible as
   failed runs; they are not reported as successful syncs.

## Non-functional requirements

- Use Python and its standard library; no third-party packages or external
  APIs are required for generation.
- The output is deterministic and readable as Markdown.
- The workflow uses the minimum permissions needed to update repository
  contents and commits only the generated document.
- Do not put secrets in metadata fields intended for publication. The
  generator does not scan for secrets; the three selected fields are published
  as supplied.
- Provide instructions for local use, automation, and troubleshooting.
- Cover successful generation, missing and empty fields, invalid input,
  unchanged output, and workflow behavior with suitable tests or checks.

## Constraints and limitations

- GitHub Actions must have permission to write repository contents. Protected
  branches or repository policies may prevent the automated push; such failures
  require maintainer action.
- Automation applies to branches pushed to the same repository, not to branches
  in forks. It becomes available after the project is hosted on GitHub and the
  workflow is installed and enabled.
- Integrations with Jira, Confluence, other APIs, and synchronization of
  arbitrary documentation are out of scope.

## Acceptance criteria

- Given valid metadata, the local command creates a Markdown summary containing
  the name, description, and version.
- Given a missing or blank field, that field appears as `Not Found`.
- Given invalid or missing input, the command fails clearly without replacing
  an existing summary.
- Given a metadata change pushed to a writable repository branch, the workflow
  updates and commits the summary if needed; otherwise it makes no commit.
- Running the local command twice without changing metadata produces identical
  output.
