"""Studies: the folder for a piece of research and the tasks run under it.

The kitchen records facts here: which files were frozen, whether they have changed since, and
which tasks belong to the study. The research itself is the agent's, in the notes.
"""

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from materials_kitchen import storage, task_index, tasks

STUDY_RECORD = "study.json"
LEDGER = "ledger.jsonl"
FREEZE = "freeze"
FROZEN_COPIES = "frozen"
# Note templates give structure only; every entry in them is the agent's to write.
STUDY_NOTES = {
    "study.md": """# The study now

<!-- The shared page: about one page, updated after every move. History goes in register.md. -->

## The question
<!-- As it stands now, in the PI's words. -->

## Working together
<!-- One line: what the PI knows well, what is new to them, when they want to hear from us. -->

## Explanations
<!-- For each: whose idea it is, the evidence for and against with its source, and how well
supported it is. One is always the dull explanation: no effect, or an artefact of the method or
the sample. -->

## Not known yet

## Waiting for
<!-- Jobs running, or an answer from the PI. -->

## Next move
<!-- What, and why this rather than something else. -->

## Cost told to the PI
<!-- The date, the figure and its basis. Add a line when it changes. -->
""",
    "literature.md": """# Literature

<!-- One section per question, with its date: the literature agent's review, unchanged. -->
""",
    "register.md": """# Register

Every explanation, prediction, candidate and observation, and every change of question or mind,
including failures. Add rows; never rewrite or remove one.

| Date | What | Status | Evidence (task, attempt, value, or source) | Why |
| --- | --- | --- | --- | --- |
""",
    "findings.md": """# Findings

## Each explanation
<!-- Supported, refuted or can't tell, with the task and value or the source it rests on. -->

## Candidates, and how good the model was
<!-- For a search: the error on the test structures, the error on selected candidates, and the
hit rate. -->

## Where the team still disagrees

## What computation cannot show here

## Not checked
""",
    "verification.md": """# Verification

<!-- Written from the verification agent's report, unchanged. -->
""",
}


def create_study(root: Path, study_id: str, direction: str) -> Path:
    folder = _study_path(root, study_id)
    folder.mkdir(parents=True, exist_ok=False)
    details = {"direction": direction, "created_at": storage.utc_now()}
    storage.write_json(folder / STUDY_RECORD, details)
    for name, template in STUDY_NOTES.items():
        (folder / name).write_text(template, encoding="utf-8")
    (folder / LEDGER).touch()
    return folder


def study_folder(root: Path, study_id: str) -> Path:
    folder = _study_path(root, study_id)
    if not folder.is_dir():
        raise ValueError(f"no study {study_id}; create it with mk study new")
    return folder


def freeze(root: Path, study_id: str, paths: list[Path]) -> dict[str, Any]:
    """Keep a copy and the checksum of study files, so a later edit shows. Nothing is locked.

    A path that does not exist from here is read from the study's folder.
    """
    folder = study_folder(root, study_id).resolve()
    files = []
    for path in (path if path.exists() else folder / path for path in paths):
        if not path.resolve().is_relative_to(folder):
            raise ValueError(f"{path} must be inside the study's folder, {folder}")
        name = path.resolve().relative_to(folder).as_posix()
        files.append({"file": name, "sha256": _sha256(path)})
    for file in files:
        copy = _frozen_copy(folder, file)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(folder / file["file"], copy)
    entry = {"time": storage.utc_now(), "action": FREEZE, "files": files}
    with (folder / LEDGER).open("a", encoding="utf-8") as ledger:
        ledger.write(json.dumps(entry, sort_keys=True) + "\n")
    return entry


def summary(root: Path, study_id: str) -> dict[str, Any]:
    """The study's direction, its frozen files and whether each still matches, and its tasks."""
    folder = study_folder(root, study_id)
    details = json.loads((folder / STUDY_RECORD).read_text(encoding="utf-8"))
    rows = _task_rows(root, study_id)
    return {
        "study": study_id,
        "direction": details["direction"],
        "folder": str(folder),
        "frozen": _frozen_files(folder),
        "core_hours_used": round(sum(row["core_hours_used"] for row in rows), 3),
        "tasks": rows,
    }


def _frozen_files(folder: Path) -> list[dict[str, Any]]:
    text = (folder / LEDGER).read_text(encoding="utf-8")
    entries = [json.loads(line) for line in text.splitlines() if line]
    return [
        {
            "file": file["file"],
            "frozen_at": entry["time"],
            "unchanged": _matches(folder, file),
            "copy": str(_frozen_copy(folder, file)),
        }
        for entry in entries
        for file in entry["files"]
    ]


def _frozen_copy(folder: Path, frozen: dict[str, str]) -> Path:
    """Named by checksum, so freezing an amended file never replaces the earlier copy."""
    return folder / FROZEN_COPIES / frozen["sha256"] / frozen["file"]


def _matches(folder: Path, frozen: dict[str, str]) -> bool:
    path = folder / frozen["file"]
    return path.is_file() and _sha256(path) == frozen["sha256"]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _task_rows(root: Path, study_id: str) -> list[dict[str, Any]]:
    """The study's tasks in the order they were opened."""
    records = [
        (json.loads(path.read_text(encoding="utf-8")), path.parent.name)
        for path in (root / "tasks").glob(f"*/{tasks.TASK_RECORD}")
    ]
    members = [
        (task["created_at"], name) for task, name in records if task.get("study") == study_id
    ]
    names = [name for _, name in sorted(members)]
    if not names:
        return []
    rows = {row["task"]: row for row in task_index.task_rows(root, names)}
    return [rows[name] for name in names]


def _study_path(root: Path, study_id: str) -> Path:
    if not tasks.TASK_ID.fullmatch(study_id):
        raise ValueError("study ID must contain only letters, digits, underscores or hyphens")
    return root / tasks.STUDIES / study_id
