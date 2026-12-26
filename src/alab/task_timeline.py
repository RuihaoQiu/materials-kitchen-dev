"""The steps of a task as its record tells them: who does each, and how far each has come.

A task's steps are not fixed. Each attempt adds its own prepare, run and result, and a step
that never happened, such as the run of an attempt that sent no job, is left out.
"""

from typing import Any

PI = "pi"
CLUSTER = "cluster"
RESEARCH_AGENT = "research-agent"
FINISHED = "finished"
DROPPED = "dropped"
# The step a task is working on at each stage of its latest attempt.
STEP_OF_STAGE = {
    "planning": "Plan",
    "preparing": "Prepare",
    "waiting": "Run",
    "running": "Run",
    "cancelled": "Run",
    "ended": "Result",
    "analysing": "Result",
    "judged": "Result",
    "reviewing": "Review",
}
# An attempt at one of these stages has a result to show, judged or not.
RESULT_STAGES = ("ended", "analysing", "judged")
BEFORE_RESULT = ("Plan", "Prepare", "Run")
# The plan and the review belong to the task; the other steps to one attempt.
TASK_STEPS = ("Plan", "Review")


def timeline(attempts: list[dict[str, Any]], task_stage: str, agent: str | None) -> list[dict]:
    """The task's steps in order, each with its attempt, who does it and its state.

    Each attempt is a dict with its number, stage, whether it sent a job, and its verdict.
    A state is done, now, later or failed.
    """
    doer = agent or "agent"
    now = _step_now(attempts[-1], task_stage)
    steps = [_step("Order", None, PI), _step("Plan", None, doer)]
    for attempt in attempts[:-1]:
        steps += _earlier_steps(attempt, doer)
    steps += _latest_steps(attempts[-1], doer, now)
    steps.append(_step("Review", None, RESEARCH_AGENT))
    return _with_states(steps, now, task_stage)


def _step(name: str, attempt: int | None, actor: str, failed: bool = False) -> dict[str, Any]:
    return {"name": name, "attempt": attempt, "actor": actor, "failed": failed}


def _step_now(latest: dict[str, Any], task_stage: str) -> tuple[str, int | None] | None:
    """The step being worked on, or where a dropped task stopped; none once finished."""
    if task_stage == FINISHED:
        return None
    name = STEP_OF_STAGE[latest["stage"] if task_stage == DROPPED else task_stage]
    # A rerun starts from the plan already made, so it starts by preparing.
    if name == "Plan" and latest["number"] > 1:
        name = "Prepare"
    return name, None if name in TASK_STEPS else latest["number"]


def _earlier_steps(attempt: dict[str, Any], doer: str) -> list[dict[str, Any]]:
    number = attempt["number"]
    steps = [_step("Prepare", number, doer)]
    if attempt["job"]:
        steps.append(_step("Run", number, CLUSTER, failed=attempt["stage"] == "cancelled"))
    if attempt["verdict"] or attempt["stage"] in RESULT_STAGES:
        steps.append(_step("Result", number, doer, failed=attempt["verdict"] == "failed"))
    return steps


def _latest_steps(
    latest: dict[str, Any], doer: str, now: tuple[str, int | None] | None
) -> list[dict[str, Any]]:
    """The latest attempt's steps, those still to come included; no run once past it without one."""
    number = latest["number"]
    steps = [_step("Prepare", number, doer)]
    if latest["job"] or (now is not None and now[0] in BEFORE_RESULT):
        steps.append(_step("Run", number, CLUSTER, failed=latest["stage"] == "cancelled"))
    steps.append(_step("Result", number, doer, failed=latest["verdict"] == "failed"))
    return steps


def _with_states(
    steps: list[dict[str, Any]], now: tuple[str, int | None] | None, task_stage: str
) -> list[dict[str, Any]]:
    keys = [(step["name"], step["attempt"]) for step in steps]
    position = len(steps) if now is None else keys.index(now)
    if task_stage == DROPPED:
        steps, position = steps[: position + 1], position + 1
    shown = []
    for index, step in enumerate(steps):
        state = "done" if index < position else "now" if index == position else "later"
        if step.pop("failed") and state != "later":
            state = "failed"
        shown.append(step | {"state": state})
    return shown
