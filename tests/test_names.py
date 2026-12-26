"""The lab's own words: a skill or brief that still says `mk` sends an agent to a missing command."""

import re
import subprocess

import pytest

from alab.paths import PROJECT_ROOT

# Records of the past keep the words they were written in.
HISTORY = ("docs/IMPROVEMENTS.md", "docs/cases/", "docs/evals/", "release/notes/")
# Files that name the old words on purpose: to read old records or to explain them.
OLD_NAMES_ON_PURPOSE = {
    ".gitignore": "keeps an old storage folder out of Git",
    "pyproject.toml": "keeps ruff out of an old storage folder",
    "src/alab/config.py": "finds an old storage folder and says how to move it",
    "src/alab/task_view.py": "reads the Chef: line of old tasks",
    "docs/CONCEPTS.md": "explains the old names in old records",
    "release/dev-only.txt": "keeps the old map address out of the user version",
    "tests/test_config.py": "checks the message about an old storage folder",
    "tests/test_task_index.py": "checks that old tasks are still read",
    "tests/test_task_view.py": "checks that old agent names show as the new ones",
    "tests/test_names.py": "lists the old words",
}
REPOSITORY_NAME = re.compile(r"materials-kitchen(?:-dev)?")
OLD_WORDS = re.compile(r"(?i:kitchen|\bchefs?\b|\bcook)|\bMK\b|\bmk [a-z-]+|`mk`|>mk<")
TEXT_SUFFIXES = {".md", ".py", ".html", ".js", ".css", ".json", ".toml", ".txt", ".svg", ".example"}


def live_files() -> list[str]:
    listed = subprocess.run(
        ["git", "ls-files"], cwd=PROJECT_ROOT, check=True, capture_output=True, text=True
    ).stdout.splitlines()
    return [
        name
        for name in listed
        if not name.startswith(HISTORY)
        and name not in OLD_NAMES_ON_PURPOSE
        and (PROJECT_ROOT / name).suffix in TEXT_SUFFIXES | {""}
        and (PROJECT_ROOT / name).is_file()
    ]


@pytest.mark.parametrize("name", live_files())
def test_live_files_use_the_lab_names(name: str) -> None:
    text = REPOSITORY_NAME.sub("", (PROJECT_ROOT / name).read_text(encoding="utf-8"))
    found = sorted({match.group(0) for match in OLD_WORDS.finditer(text)})
    assert found == [], f"{name} still says {found}"
