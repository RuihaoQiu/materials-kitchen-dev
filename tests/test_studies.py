"""Studies: a folder for a piece of research, its frozen files and the tasks run under it."""

import json
from pathlib import Path

import pytest

from materials_kitchen import cli, storage, studies, tasks

STUDY = "gap-search"
NOTES = ("study.md", "literature.md", "register.md", "findings.md", "verification.md")
PREDICTION = "predictions/copper-soft.md"


@pytest.fixture
def root(storage_root: Path) -> Path:
    root = storage.ensure_layout()
    folder = studies.create_study(root, STUDY, direction="find wide-gap oxides")
    (folder / PREDICTION).parent.mkdir()
    (folder / PREDICTION).write_text("copper comes out at least 10% too soft\n")
    return root


def prediction(root: Path) -> Path:
    return studies.study_folder(root, STUDY) / PREDICTION


def frozen(root: Path) -> list[tuple[str, bool]]:
    return [(f["file"], f["unchanged"]) for f in studies.summary(root, STUDY)["frozen"]]


def test_a_new_study_has_its_direction_and_notes(root: Path) -> None:
    folder = studies.study_folder(root, STUDY)
    shown = studies.summary(root, STUDY)
    assert (shown["direction"], [(folder / name).is_file() for name in NOTES]) == (
        "find wide-gap oxides",
        [True] * len(NOTES),
    )


def test_an_existing_study_is_never_overwritten(root: Path) -> None:
    with pytest.raises(FileExistsError):
        studies.create_study(root, STUDY, direction="another")


@pytest.mark.parametrize("study_id", ["../x", "a/b", ""])
def test_unsafe_study_ids_are_rejected(storage_root: Path, study_id: str) -> None:
    with pytest.raises(ValueError):
        studies.create_study(storage.ensure_layout(), study_id, direction="x")


def test_a_frozen_file_that_was_not_touched_shows_as_unchanged(root: Path) -> None:
    studies.freeze(root, STUDY, [prediction(root)])
    assert frozen(root) == [(PREDICTION, True)]


def test_a_frozen_file_edited_later_shows_as_changed(root: Path) -> None:
    studies.freeze(root, STUDY, [prediction(root)])
    prediction(root).write_text("a prediction rewritten after the results\n")
    assert frozen(root) == [(PREDICTION, False)]


def test_each_freeze_keeps_the_text_as_it_was(root: Path) -> None:
    for text in ("first\n", "amended\n"):
        prediction(root).write_text(text)
        studies.freeze(root, STUDY, [prediction(root)])
    prediction(root).write_text("edited without asking\n")
    copies = [Path(f["copy"]) for f in studies.summary(root, STUDY)["frozen"]]
    assert [copy.read_text() for copy in copies] == ["first\n", "amended\n"]


def test_an_amended_prediction_frozen_again_keeps_the_first_freeze_on_record(root: Path) -> None:
    studies.freeze(root, STUDY, [prediction(root)])
    prediction(root).write_text("amended before the test\n")
    studies.freeze(root, STUDY, [prediction(root)])
    assert frozen(root) == [(PREDICTION, False), (PREDICTION, True)]


def test_a_bare_file_name_is_read_from_the_study(root: Path) -> None:
    studies.freeze(root, STUDY, [Path("study.md")])
    assert frozen(root) == [("study.md", True)]


def test_a_file_outside_the_study_cannot_be_frozen(root: Path, tmp_path: Path) -> None:
    outside = tmp_path / "elsewhere.md"
    outside.write_text("x\n")
    with pytest.raises(ValueError, match="inside the study"):
        studies.freeze(root, STUDY, [outside])


def test_the_study_lists_every_task_opened_under_it_and_no_other(root: Path) -> None:
    tasks.create_task(root, "baseline", goal="reproduce", study=STUDY)
    tasks.create_task(root, "unrelated", goal="another order")
    tasks.create_task(root, "round-1", goal="candidates", study=STUDY)
    assert [task["task"] for task in studies.summary(root, STUDY)["tasks"]] == [
        "baseline",
        "round-1",
    ]


@pytest.mark.parametrize("study", ["missing", "../tasks"])
def test_a_task_cannot_join_a_study_that_does_not_exist(root: Path, study: str) -> None:
    with pytest.raises(ValueError, match="no study"):
        tasks.create_task(root, "orphan", goal="x", study=study)
    assert not (root / "tasks" / "orphan").exists()


def test_the_command_line_opens_freezes_and_shows_a_study(
    storage_root: Path, capsys: pytest.CaptureFixture
) -> None:
    cli.main(["study", "new", STUDY, "--direction", "find wide-gap oxides"])
    cli.main(["task", "new", "baseline", "--study", STUDY])
    cli.main(["study", "freeze", STUDY, str(storage_root / "studies" / STUDY / "study.md")])
    capsys.readouterr()
    cli.main(["study", "show", STUDY])
    shown = json.loads(capsys.readouterr().out)
    assert (shown["frozen"][0]["unchanged"], shown["tasks"][0]["task"]) == (True, "baseline")
