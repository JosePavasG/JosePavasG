"""Rewrite the "Recently updated" block of README.md with the latest public repos.

Reads a JSON list of repositories (GitHub REST API format) from stdin and
replaces the lines between the RECENT:START and RECENT:END markers.
"""

import json
import re
import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
PROFILE_REPO = "JosePavasG"
SKIP = {PROFILE_REPO, "design-pavas-redirect"}
LIMIT = 3


def build_block(repos: list[dict]) -> str:
    """Return the markdown list for the most recently pushed public repos."""
    rows = []
    for repo in repos:
        if repo["fork"] or repo["archived"] or repo["name"] in SKIP:
            continue
        description = repo.get("description") or "No description yet"
        pushed = repo["pushed_at"][:10]
        rows.append(f"- [**{repo['name']}**]({repo['html_url']}): {description} <sub>({pushed})</sub>")
        if len(rows) == LIMIT:
            break
    return "\n".join(rows)


def main() -> None:
    """Update README.md in place."""
    repos = json.load(sys.stdin)
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(r"(<!-- RECENT:START -->\n).*?(<!-- RECENT:END -->)", re.S)
    updated = pattern.sub(lambda m: f"{m.group(1)}{build_block(repos)}\n{m.group(2)}", text)
    README.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
