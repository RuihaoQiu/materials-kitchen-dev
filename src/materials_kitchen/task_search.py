"""Find earlier tasks by words in their record and notes.

Only what is on record is searched and shown; whether an earlier task applies is the chef's call.
"""

import re
from pathlib import Path
from typing import Any

from materials_kitchen import cooking, task_view, tasks

# The head chef's review is no template note, but its findings are worth finding.
SEARCHED_NOTES = (*tasks.TASK_NOTES, "review.md")
GOAL = "goal"
ATTEMPTS = "attempts"
OUTCOME_NOTE_LIMIT = 300
CHEF_LINE = re.compile(r"\AChef: *(\S+)")


def find_tasks(root: Path, words: list[str]) -> list[dict[str, Any]]:
    """Tasks that hold every word, those with more of the words in their name or goal first."""
    patterns = [_pattern(word) for word in words]
    matches = []
    for row in task_view.task_list(root):
        history = tasks.summary(root, row["task"])["attempts"]
        texts = _texts(root, row, history)
        if not all(any(p.search(text) for text in texts.values()) for p in patterns):
            continue
        places = [name for name, text in texts.items() if any(p.search(text) for p in patterns)]
        in_goal = sum(bool(p.search(texts[GOAL])) for p in patterns)
        matches.append((in_goal, _case(root, row, history) | {"found_in": places}))
    return [case for _, case in sorted(matches, key=lambda match: match[0], reverse=True)]


def _pattern(word: str) -> re.Pattern[str]:
    """How a word is looked for: "Al" also finds TiAl but not "All"; "vacanc" finds Vacancies."""
    end = r"(?!\.?[0-9])" if word[-1:].isdigit() else ""
    if word[:1].isupper():
        return re.compile(re.escape(word) + (end or r"(?![a-z])"))
    return re.compile(r"(?<![a-z0-9])" + re.escape(word) + end, re.IGNORECASE)


def _texts(root: Path, row: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, str]:
    folder = tasks.task_folder(root, row["task"])
    said = [(a["change"], a["reason"], (a["outcome"] or {}).get("note")) for a in history]
    return {
        GOAL: f"{row['task']}\n{row['goal']}",
        ATTEMPTS: "\n".join(text for texts in said for text in texts if text),
    } | {name: _note(folder, name) for name in SEARCHED_NOTES}


def _note(folder: Path, name: str) -> str:
    """A note's text, or nothing when it is missing or still the empty template."""
    path = folder / name
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return "" if text == tasks.TASK_NOTES.get(name) else text


def _case(root: Path, row: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]:
    cost = cooking.task_core_hours(root, row["task"])
    chef = CHEF_LINE.match(_note(tasks.task_folder(root, row["task"]), "plan.md"))
    return {
        "task": row["task"],
        "goal": row["goal"],
        "chef": chef[1] if chef else None,
        "stage": row["stage"],
        "outcome": _latest_outcome(history),
        "jobs": sum("submit" in attempt["actions"] for attempt in history),
        "core_hours_used": cost["task_core_hours_used"],
        "jobs_without_usage": len(cost["jobs_without_usage"]),
        "updated_at": row["updated_at"],
    }


def _latest_outcome(history: list[dict[str, Any]]) -> dict[str, Any] | None:
    judged = [attempt for attempt in history if attempt["outcome"]]
    if not judged:
        return None
    outcome = judged[-1]["outcome"]
    note = outcome["note"]
    if len(note) > OUTCOME_NOTE_LIMIT:
        note = note[:OUTCOME_NOTE_LIMIT] + "…"
    return {"attempt": judged[-1]["number"], "verdict": outcome["verdict"], "note": note}
