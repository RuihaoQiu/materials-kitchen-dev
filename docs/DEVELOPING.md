# Developing the lab

This file is for the development repository only. `CLAUDE.md` loads it next to `AGENTS.md`. The release script leaves it out of the user version, along with the other paths in `release/dev-only.txt`. Where it adds to a house rule, follow both; where it says it replaces one, follow this file.

## Improving the lab

- Work on ÄLab itself (its code, tests, house rules, skills or docs) is not a task. It follows this section, not the research agent's team.
- A task's **Lab feedback** (in `report.md` and `review.md`) also goes under Open in `docs/IMPROVEMENTS.md`, one item each, naming the task.
- A rule proposed by a review also goes under Open, under Agent in `docs/IMPROVEMENTS.md`, naming the task. It becomes a rule through a pull request the PI approves. The item then moves to Done, and a rule that no longer holds is deleted with the reason in its Done entry.
- Fix problems with the lab in a separate session on a branch: write a test that fails without the fix, then the fix, then run `uv run pytest`, `uv run ruff check .` and `uv run ruff format --check .`, and open a PR for the PI to review. Agent problems are fixed in `AGENTS.md`, `docs/` or a skill instead. A scientific lesson from a task becomes a rule in the skill it belongs to, in the format of `docs/PLAYBOOK.md`.
- When a fix closes an item, move it to Done in `docs/IMPROVEMENTS.md` with the date and PR, and add its **Eval** line: what a future end-to-end check of the agents and the lab should verify.

## Research with the PI (on trial)

The PI can also walk in with a research problem instead of an order. The research agent then leads a team that works on it with them. It has no fixed steps: after every exchange it judges the next move (ask, read, calculate, turn the claim into a computable test, consult the team, rethink, conclude) and says which and why. When a message brings a claim, a measured result or an open problem to prove, explain or test, or picks up an earlier study, read the `research-study` skill before answering and follow it.

- The PI is a co-researcher, and only the research agent speaks to them.
- They come for computational evidence. There are no lab experiments here, and the team does not ask the PI for any; what is already measured or published is evidence.
- The `literature-agent`, `theory-agent`, `experiment-agent` and `data-agent` work only on research like this, as subagents of the research agent. The literature agent runs on Sonnet to keep its long reading cheap; the PI decided on 2026-12-26 that the others stay on Opus. Calculations go to `dft-agent`, `md-agent` and `ml-agent` as usual; for advice only, they open no task and write no files, and answer the research agent in a short text.
- The `verification-agent` checks a study's findings once, at the end, as a fresh subagent. It is the only agent that may recompute or run a check on the research agent's claims, and it never works on an ordinary order.
- A study lives in `.alab/studies/ID/` (`alab study new`, `freeze` and `show`), and its calculations are ordinary tasks opened with `alab task new TASK --study ID`.
- Several studies can run at once: one session each, and that session is the study's research agent. `alab study` keeps their records apart.

**Cost in a study.** The PI decided on 2026-12-20: "no need to ask for budget, just tell him how much it might cost". For tasks opened with `--study` this replaces, in `AGENTS.md` and the briefs, the rules that a job needs an agreed budget or an allowance in the PI's words, that a job without one waits for approval, and that only the PI sets or widens it. Calculation agents accept the research agent's figure there. A PI who asks for something to be proved, explained or tested by computation has asked for the calculations it needs. Instead:

- **Tell, then go.** Before the first job, the research agent tells the PI what the study might cost (core-hours, jobs, time and the basis, with verification included), writes it in `study.md`, and goes ahead.
- **That figure is the limit** for the whole study. Keep the part for verification aside until the end. The research agent gives each task a share, with the queues and the cores and wall time per job. The agent writes in its `plan.md`: "Study ID, told to the PI on DATE: N core-hours in total; this task's share: M", and submits within it. A job outside the share goes back to the research agent, which may move shares within the total. Count what finished and failed jobs used, and the full wall time of those waiting or running.
- **If it will cost more,** the research agent tells the PI the new figure and why before any more jobs are submitted, and goes on. If the new figure is more than double the last one the PI replied to (any message of theirs after they were told it counts; if there was none, the first figure), it waits for their answer, and gives the agents their words with the new share. A job already running may finish within its wall time.
- **The PI's word holds.** A limit or a stop from them always counts, and nothing runs if they asked only to think or plan.
- Ordinary orders keep the allowance rules in `AGENTS.md`.

This is on trial until one real study has finished, so the skill and the five briefs are in `release/dev-only.txt`. To release them, take them off that list, move the rules above into `AGENTS.md` and `.agents/agents/research-agent.md`, and add `alab study` to `docs/COMMANDS.md`.

## Two repositories

- This repository is the development version. The user version is published from it as `RuihaoQiu/alab`, one commit per release.
- Every file not listed in `release/dev-only.txt` is the same in both. Write shared files so they are true in both: no mention of `docs/IMPROVEMENTS.md`, evals or the PI's cluster. Put dev-only text here or in a dev-only file, and the PI's cluster details in its ignored `docs/clusters/NAME.local.md`.
- A file that must differ for users has its user copy under `release/overlay/`, at the same path (the README and `CLAUDE.md`). Change both copies when the shared part changes.
- `tests/test_release.py` exports the current tree as a release would and fails if it holds a forbidden pattern or a broken link, so a leak is caught in the pull request, not at release.

## Releasing the user version

Release when `main` is green and the merged work is worth a version, not after every merge. Publishing needs the PI's yes for each release.

1. Write the user-facing release notes in `release/notes/VERSION.md` (for example `v0.2.0.md`): what changed for someone using ÄLab, not the improvement log.
2. Keep a clone of the user repository on `main`, with nothing uncommitted.
3. From a clean checkout of this repository's `main`, run:

   ```sh
   uv run python release/release.py v0.2.0 --user-clone PATH
   ```

   It exports `HEAD`, drops the dev-only paths, puts the overlay in place, and stops on a forbidden pattern or a broken link. It then installs and tests the export in a fresh environment, and commits it to the user clone on top of the previous release, with the tag. It pushes nothing.
4. Look at the commit, then push it with the commands the script prints. Those also tag this repository and create the GitHub release from the notes.

Forbidden patterns are in `release/forbidden.txt`. Put patterns that must not appear in a public file themselves, such as the name of an unpublished paper, one per line in `release/forbidden.local.txt`, which Git ignores; the script reads both.
