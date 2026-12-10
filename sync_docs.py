import json
import sys
from pathlib import Path


def generate_summary(metadata_path: Path, summary_path: Path) -> None:
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a JSON object")

    fields = {}
    for key in ("name", "description", "version"):
        value = metadata.get(key, "")
        if not isinstance(value, str):
            raise ValueError(f"metadata field '{key}' must be a string")
        fields[key] = value.strip() or "Not Found"

    summary = (
        "# Project Summary\n\n"
        f"- **Name:** {fields['name']}\n"
        f"- **Description:** {fields['description']}\n"
        f"- **Version:** {fields['version']}\n"
    )
    if summary_path.exists() and summary_path.read_text(encoding="utf-8") == summary:
        return
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(summary, encoding="utf-8")


def main() -> int:
    try:
        generate_summary(Path("project-metadata.json"), Path("docs/project-summary.md"))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Documentation sync failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
