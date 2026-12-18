"""Publish the user version of Materials Kitchen from this development repository.

Run from a clean checkout of main: uv run python release/release.py VERSION --user-clone PATH
It commits the release to the user clone and pushes nothing. See docs/DEVELOPING.md.
"""

import argparse
import logging
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RELEASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = RELEASE_DIR.parent
DEV_ONLY = Path("release") / "dev-only.txt"
OVERLAY = Path("release") / "overlay"
FORBIDDEN_FILES = ("forbidden.txt", "forbidden.local.txt")
USER_REPO = "RuihaoQiu/materials-kitchen"
VERSION = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
MARKDOWN_LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
EXTERNAL = ("http://", "https://", "mailto:")
CHECKS = (
    ("uv", "sync", "--locked", "--all-extras"),
    ("uv", "run", "pytest", "-q"),
    ("uv", "run", "ruff", "check", "."),
    ("uv", "run", "ruff", "format", "--check", "."),
)

log = logging.getLogger(__name__)


def export(repo: Path, target: Path) -> None:
    """Write HEAD's tree to target with the overlay in place and the dev-only paths left out."""
    archive = subprocess.run(
        ["git", "-C", str(repo), "archive", "HEAD"], check=True, capture_output=True
    ).stdout
    subprocess.run(["tar", "-x", "-C", str(target)], input=archive, check=True)
    if (target / OVERLAY).is_dir():
        shutil.copytree(target / OVERLAY, target, dirs_exist_ok=True, symlinks=True)
    for entry in listed(target / DEV_ONLY):
        _remove(target / entry)


def listed(path: Path) -> list[str]:
    """The lines of a list file, without comments and blank lines; none if it is missing."""
    if not path.is_file():
        return []
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def _remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def forbidden_patterns(release_dir: Path = RELEASE_DIR) -> list[re.Pattern[str]]:
    entries = [entry for name in FORBIDDEN_FILES for entry in listed(release_dir / name)]
    return [re.compile(entry, re.IGNORECASE) for entry in entries]


def forbidden_hits(tree: Path, patterns: list[re.Pattern[str]]) -> list[str]:
    """Each line of a text file in the tree that matches a pattern, as PATH:LINE."""
    hits = []
    for path in _text_files(tree):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for number, line in enumerate(lines, start=1):
            if any(pattern.search(line) for pattern in patterns):
                hits.append(f"{path.relative_to(tree)}:{number}")
    return hits


def broken_links(tree: Path) -> list[str]:
    """Each relative link in a Markdown file whose target is not in the tree."""
    broken = []
    for path in sorted(tree.rglob("*.md")):
        for target in MARKDOWN_LINK.findall(path.read_text(encoding="utf-8")):
            if not target.startswith(EXTERNAL) and not (path.parent / target).exists():
                broken.append(f"{path.relative_to(tree)} -> {target}")
    return broken


def _text_files(tree: Path) -> list[Path]:
    files = [path for path in sorted(tree.rglob("*")) if path.is_file() and not path.is_symlink()]
    return [path for path in files if b"\0" not in path.read_bytes()[:8192]]


def run_checks(tree: Path) -> None:
    """Install and test a copy of the export in a fresh environment, as a new user would."""
    environment = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / "materials-kitchen"
        shutil.copytree(tree, copy, symlinks=True)
        for command in CHECKS:
            log.info("$ %s", " ".join(command))
            subprocess.run(command, cwd=copy, env=environment, check=True)


def commit_release(tree: Path, clone: Path, version: str, notes: str) -> None:
    """Replace the clone's tracked files with the export and commit it on top, with a tag."""
    _require_ready(clone, version)
    _git(clone, "rm", "-r", "-q", "--ignore-unmatch", ".")
    shutil.copytree(tree, clone, dirs_exist_ok=True, symlinks=True)
    _git(clone, "add", "-A")
    if not _git(clone, "status", "--porcelain"):
        raise SystemExit("the export is the same as the last release; nothing to commit")
    _git(clone, "commit", "-q", "-m", f"Materials Kitchen {version}\n\n{notes}")
    _git(clone, "tag", "-a", version, "-m", f"Materials Kitchen {version}")


def _require_ready(clone: Path, version: str) -> None:
    if _git(clone, "status", "--porcelain"):
        raise SystemExit(f"{clone} has uncommitted changes")
    if _git(clone, "branch", "--show-current") != "main":
        raise SystemExit(f"{clone} is not on main")
    if _git(clone, "tag", "--list", version):
        raise SystemExit(f"{clone} already has the tag {version}")


def _git(repo: Path, *arguments: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), *arguments], check=True, capture_output=True, text=True
    )
    return done.stdout.strip()


def release(version: str, clone: Path, *, checks: bool = True) -> None:
    """Export, check, test and commit one release to the user clone."""
    if not VERSION.fullmatch(version):
        raise SystemExit(f"the version looks like v0.2.0, not {version}")
    notes_file = RELEASE_DIR / "notes" / f"{version}.md"
    if not notes_file.is_file():
        raise SystemExit(f"write the release notes in {notes_file.relative_to(REPO_ROOT)} first")
    if _git(REPO_ROOT, "status", "--porcelain"):
        raise SystemExit("commit or drop the changes in this checkout first")
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch)
        export(REPO_ROOT, tree)
        problems = forbidden_hits(tree, forbidden_patterns()) + broken_links(tree)
        if problems:
            raise SystemExit("not released:\n" + "\n".join(problems))
        if checks:
            run_checks(tree)
        commit_release(tree, clone, version, notes_file.read_text(encoding="utf-8").strip())
    _log_next_steps(version, clone, notes_file)


def _log_next_steps(version: str, clone: Path, notes_file: Path) -> None:
    title = f"Materials Kitchen {version}"
    log.info("Committed %s to %s. Look at it, then publish:", version, clone)
    log.info("  git -C %s push origin main %s", clone, version)
    log.info("  git tag -a %s -m %r && git push origin %s", version, title, version)
    log.info(
        "  gh release create %s -R %s --title %r --notes-file %s",
        version,
        USER_REPO,
        title,
        notes_file.relative_to(REPO_ROOT),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("version", help="for example v0.2.0")
    parser.add_argument("--user-clone", type=Path, required=True, help="a clone of the user repo")
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    release(arguments.version, arguments.user_clone.resolve())


if __name__ == "__main__":
    main()
