"""Finding earlier tasks by words in their record and notes."""

import json
from pathlib import Path

import pytest

from materials_kitchen import attempts, cli, storage, task_search, tasks


@pytest.fixture
def root(storage_root: Path) -> Path:
    root = storage.ensure_layout()
    tasks.create_task(root, "al-eos", goal="Bulk modulus of fcc Al with PBE")
    tasks.create_task(root, "tial-hull", goal="Convex hull of ordered TiAl phases")
    tasks.create_task(root, "cu-vacancy", goal="Vacancy formation energy of Cu")
    return root


def write_note(root: Path, task_id: str, name: str, text: str) -> None:
    (tasks.task_folder(root, task_id) / name).write_text(text, encoding="utf-8")


def record_job(root: Path, task_id: str, attempt: int, core_hours_used: float | None) -> None:
    tasks.record(
        root,
        task_id,
        attempt,
        "submit",
        arguments={"core_hours": 8.0},
        result={"job_id": str(attempt)},
    )
    if core_hours_used is not None:
        usage = {"core_hours_used": core_hours_used}
        tasks.record(root, task_id, attempt, "usage", result=usage)


def found(root: Path, *words: str) -> list[str]:
    return [row["task"] for row in task_search.find_tasks(root, list(words))]


def row(root: Path, task_id: str) -> dict:
    return next(row for row in task_search.find_tasks(root, []) if row["task"] == task_id)


def test_without_words_every_task_is_listed(root: Path) -> None:
    assert sorted(found(root)) == ["al-eos", "cu-vacancy", "tial-hull"]


def test_an_element_is_found_inside_a_formula(root: Path) -> None:
    assert sorted(found(root, "Al")) == ["al-eos", "tial-hull"]


def test_an_element_is_not_found_in_ordinary_words(root: Path) -> None:
    write_note(root, "cu-vacancy", "report.md", "All forces are small (Mishin et al.). Also fine.")
    assert "cu-vacancy" not in found(root, "Al")


def test_a_lower_case_word_matches_any_case_and_ending(root: Path) -> None:
    write_note(root, "al-eos", "decisions.md", "Vacancies are out of scope.")
    assert sorted(found(root, "vacanc")) == ["al-eos", "cu-vacancy"]


def test_every_word_must_be_found(root: Path) -> None:
    assert found(root, "Al", "hull") == ["tial-hull"]


def test_a_setting_is_found_as_written(root: Path) -> None:
    write_note(root, "cu-vacancy", "decisions.md", "| ISMEAR | -2 |\n| KSPACING (1/A) | 0.15 |")
    assert (found(root, "-2"), found(root, "(1/A)")) == (["cu-vacancy"], ["cu-vacancy"])


def test_a_number_is_not_found_inside_another_number(root: Path) -> None:
    write_note(root, "cu-vacancy", "decisions.md", "Force limit 1e-2; shift -20; ENCUT 5200.")
    assert (found(root, "-2"), found(root, "520")) == ([], [])


def test_an_untouched_note_template_is_not_searched(root: Path) -> None:
    assert found(root, "unverified") == []


def test_tasks_about_the_words_come_before_tasks_that_mention_them(root: Path) -> None:
    write_note(root, "cu-vacancy", "report.md", "The hull is not needed here.")
    assert found(root, "hull") == ["tial-hull", "cu-vacancy"]


def test_a_row_says_where_the_words_were_found(root: Path) -> None:
    write_note(root, "cu-vacancy", "review.md", "The smearing was not checked.")
    assert task_search.find_tasks(root, ["smearing"])[0]["found_in"] == ["review.md"]


def test_the_reason_for_a_recook_is_searched(root: Path) -> None:
    attempts.recook(root, "al-eos", change="ENCUT 520", reason="the stress was not converged")
    assert found(root, "stress") == ["al-eos"]


def test_a_row_gives_the_verdict_of_the_latest_judged_attempt(root: Path) -> None:
    attempts.recook(root, "al-eos", change="ENCUT 520", reason="stress")
    for attempt, verdict in ((1, "failed"), (2, "passed"), (1, "failed")):
        attempts.record_outcome(root, "al-eos", attempt, verdict, f"attempt {attempt}")
    expected = {"attempt": 2, "verdict": "passed", "note": "attempt 2"}
    assert row(root, "al-eos")["outcome"] == expected


def test_a_row_adds_up_the_cost_and_counts_jobs_without_a_report(root: Path) -> None:
    attempts.recook(root, "al-eos", change="ENCUT 520", reason="stress")
    record_job(root, "al-eos", 1, core_hours_used=1.5)
    record_job(root, "al-eos", 2, core_hours_used=None)
    shown = row(root, "al-eos")
    cost = (shown["jobs"], shown["core_hours_used"], shown["jobs_without_usage"])
    assert cost == (2, 1.5, 1)


def test_a_dropped_task_is_listed_as_dropped(root: Path) -> None:
    tasks.drop_task(root, "al-eos", "too costly")
    assert row(root, "al-eos")["stage"] == "dropped"


def test_the_command_prints_the_matching_tasks(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["task", "list", "hull"]) == 0
    assert [row["task"] for row in json.loads(capsys.readouterr().out)["tasks"]] == ["tial-hull"]


def test_a_search_value_may_start_with_a_dash(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_note(root, "cu-vacancy", "decisions.md", "| ISMEAR | -2 |")
    assert cli.main(["task", "list", "ISMEAR", "-2"]) == 0
    assert [row["task"] for row in json.loads(capsys.readouterr().out)["tasks"]] == ["cu-vacancy"]
