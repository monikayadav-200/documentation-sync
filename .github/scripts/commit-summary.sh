#!/usr/bin/env bash
set -euo pipefail

git add -- docs/project-summary.md
status=0
git diff --cached --quiet --exit-code -- docs/project-summary.md || status=$?
if [ "$status" -eq 0 ]; then
  echo "Summary is already up to date."
elif [ "$status" -eq 1 ]; then
  git config user.name "github-actions[bot]"
  git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  git commit -m "Sync project summary" --only -- docs/project-summary.md
  git push origin "HEAD:$GITHUB_REF"
else
  echo "Unable to inspect staged changes." >&2
  exit "$status"
fi
