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
    "literature.md": """# Literature review

## What is known
<!-- Each claim from a paper: the link, its place in the paper, and how the paper was read
(full text, sections or abstract only). -->

## Where papers disagree

## What is open

## Searches run

## Papers I could not read
""",
    "target.md": """# Target

## What we agreed
<!-- In the PI's words, with the date: the property, the materials, what counts as success. -->

## Closest prior work

## Targets considered and dropped
""",
    "plan.md": """# Plan

## Baseline
<!-- The published value to reproduce first, its source, and how close counts as reproduced. -->

## Test structures set aside

## Hypotheses
<!-- For each: the reasoning and papers behind it, the prediction with numbers, and the result
that would prove it wrong. One is always the dull explanation: no effect, or an artefact of
the method. -->

## Model, candidates and selection

## Pilot
<!-- The few calculations most likely to prove the favourite hypothesis wrong, their share of
the budget, and which result would stop the study, change the plan or let it go on. -->

## Budget, and the shares for the pilot and for verification

## When to stop

## Approved by the PI
<!-- The PI's words and the date. Freeze this file then. -->
""",
    "register.md": """# Register

Every hypothesis and every candidate computed, including failures. Add rows; never rewrite or
remove one. A change of mind is a new row.

| Date | Hypothesis or candidate | Status | Evidence (task, attempt, value) | Why |
| --- | --- | --- | --- | --- |
""",
    "findings.md": """# Findings

## Each hypothesis
<!-- Supported, refuted or can't tell, with the task and value it rests on. -->

## Candidates

## How good the model was
<!-- The error on the test structures, the error on selected candidates, and the hit rate. -->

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
