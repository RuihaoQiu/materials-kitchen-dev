"""The user version is exported from this repository without dev-only material."""

import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("release", ROOT / "release" / "release.py")
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)

VERSION = "v9.9.9"


def git(repo: Path, *arguments: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *arguments],
        check=True,
        capture_output=True,
        text=True,
    )
    return done.stdout.strip()


def write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)


@pytest.fixture
def dev_repo(tmp_path: Path) -> Path:
    """A small development repository with a dev-only file and a user README in the overlay."""
    repo = tmp_path / "dev"
    repo.mkdir()
    write(
        repo,
        {
            "README.md": "dev readme\n",
            "AGENTS.md": "rules\n",
            "docs/IMPROVEMENTS.md": "log\n",
            "release/dev-only.txt": "# dev only\ndocs/IMPROVEMENTS.md\nrelease/\n",
            "release/overlay/README.md": "user readme\n",
        },
    )
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "dev")
    return repo


@pytest.fixture
def user_clone(tmp_path: Path) -> Path:
    """A user repository holding a previous release with a file the dev repo no longer has."""
    clone = tmp_path / "user"
    clone.mkdir()
    write(clone, {"README.md": "old\n", "gone.md": "removed since\n"})
    git(clone, "init", "-q", "-b", "main")
    git(clone, "config", "user.name", "t")
    git(clone, "config", "user.email", "t@t")
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", "v0.1.0")
    return clone


def exported(repo: Path, tmp_path: Path) -> Path:
    tree = tmp_path / "export"
    tree.mkdir()
    release.export(repo, tree)
    return tree


def test_the_current_tree_releases_without_forbidden_patterns_or_broken_links(tmp_path) -> None:
    tree = exported(ROOT, tmp_path)
    problems = release.forbidden_hits(tree, release.forbidden_patterns())
    assert problems + release.broken_links(tree) == []


def test_the_export_leaves_out_dev_only_paths(dev_repo, tmp_path) -> None:
    tree = exported(dev_repo, tmp_path)
    assert sorted(p.relative_to(tree).as_posix() for p in tree.rglob("*")) == [
        "AGENTS.md",
        "README.md",
        "docs",
    ]


def test_the_export_takes_the_user_copy_of_an_overlaid_file(dev_repo, tmp_path) -> None:
    assert (exported(dev_repo, tmp_path) / "README.md").read_text() == "user readme\n"


def test_a_forbidden_pattern_is_named_with_its_file_and_line(tmp_path) -> None:
    write(tmp_path, {"docs/guide.md": "fine\nsee docs/IMPROVEMENTS.md\n"})
    patterns = release.forbidden_patterns(ROOT / "release")
    assert release.forbidden_hits(tmp_path, patterns) == ["docs/guide.md:2"]


def test_a_private_pattern_is_read_from_the_ignored_local_list(tmp_path) -> None:
    write(tmp_path, {"forbidden.local.txt": "secret project\n", "notes.md": "the Secret Project\n"})
    assert release.forbidden_hits(tmp_path, release.forbidden_patterns(tmp_path)) == [
        "forbidden.local.txt:1",
        "notes.md:1",
    ]


def test_a_link_to_a_file_left_out_is_broken(tmp_path) -> None:
    write(tmp_path, {"README.md": "[log](docs/IMPROVEMENTS.md) [site](https://x.org/a.md)\n"})
    assert release.broken_links(tmp_path) == ["README.md -> docs/IMPROVEMENTS.md"]


def test_a_release_is_committed_on_top_of_the_previous_one(dev_repo, user_clone, tmp_path) -> None:
    release.commit_release(exported(dev_repo, tmp_path), user_clone, VERSION, "notes")
    assert git(user_clone, "log", "--format=%s").splitlines() == [
        f"Materials Kitchen {VERSION}",
        "v0.1.0",
    ]


def test_a_file_removed_from_the_dev_repo_leaves_the_next_release(
    dev_repo, user_clone, tmp_path
) -> None:
    release.commit_release(exported(dev_repo, tmp_path), user_clone, VERSION, "notes")
    assert git(user_clone, "ls-files").splitlines() == ["AGENTS.md", "README.md"]


def test_the_release_is_tagged(dev_repo, user_clone, tmp_path) -> None:
    release.commit_release(exported(dev_repo, tmp_path), user_clone, VERSION, "notes")
    assert git(user_clone, "tag", "--list") == VERSION


def test_a_clone_with_uncommitted_changes_is_refused(dev_repo, user_clone, tmp_path) -> None:
    (user_clone / "README.md").write_text("edited\n")
    with pytest.raises(SystemExit, match="uncommitted"):
        release.commit_release(exported(dev_repo, tmp_path), user_clone, VERSION, "notes")
