# Documentation Sync

This project generates a Markdown summary from `project-metadata.json` and
keeps it up to date with a GitHub Actions workflow.

## Run locally

Install Python 3, Git, and Bash, then run these commands from the repository root:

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

## GitHub automation

After this project is pushed to GitHub, a push that changes
`project-metadata.json` runs the workflow on that repository branch. The
workflow uses [a commit script](.github/scripts/commit-summary.sh) to commit
only the generated summary if it changed; otherwise it makes no commit.
Generate and commit the initial summary locally: installing the workflow alone
does not trigger a sync.

GitHub Actions must be enabled and permitted to write repository contents.
Protected branches, rulesets, or a concurrent push can prevent the workflow
from pushing its commit. Inspect the failed run, resolve the permission or
branch issue, and rerun as appropriate. The workflow never force-pushes and
does not update fork branches.

The checkout action is pinned to a full commit SHA. When updating it, verify
the new revision against the official action release and review its changes.

## Project documents

- [Requirements](requirements.md)
- [Architecture](architecture.md)
- [Design review](design-review.md)
- [Implementation plan](impl-plan.md)
- [Changelog](CHANGELOG.md)
