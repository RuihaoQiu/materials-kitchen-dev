# Developing the kitchen

This file is for the development repository only. `CLAUDE.md` loads it next to `AGENTS.md`. The release script leaves it out of the user version, along with the other paths in `release/dev-only.txt`. Where it adds to a house rule, follow both.

## Improving the kitchen

- Work on MK itself (its code, tests, house rules, skills or docs) is not a task. It follows this section, not the research agent's team.
- A task's **Kitchen feedback** (in `report.md` and `review.md`) also goes under Open in `docs/IMPROVEMENTS.md`, one item each, naming the task.
- A rule proposed by a review also goes under Open, under Agent in `docs/IMPROVEMENTS.md`, naming the task. It becomes a rule through a pull request the PI approves. The item then moves to Done, and a rule that no longer holds is deleted with the reason in its Done entry.
- Fix kitchen problems in a separate session on a branch: write a test that fails without the fix, then the fix, then run `uv run pytest`, `uv run ruff check .` and `uv run ruff format --check .`, and open a PR for the PI to review. Agent problems are fixed in `AGENTS.md`, `docs/` or a skill instead. A scientific lesson from a task becomes a rule in the skill it belongs to, in the format of `docs/PLAYBOOK.md`.
- When a fix closes an item, move it to Done in `docs/IMPROVEMENTS.md` with the date and PR, and add its **Eval** line: what a future end-to-end check of the agent and kitchen should verify.

## Research studies (on trial)

The research agent can also lead research, and decides for each request which of three routes it takes: **answer** it, **run it directly** as an ordinary order, or open a **study**. It tells the PI which and why, and the PI can overrule it. Before opening a study, read the `research-study` skill and follow it.

- A study lives in `.kitchen/studies/ID/` (`mk study new`, `freeze` and `show`), and its calculations are ordinary tasks opened with `mk task new TASK --study ID`.
- The `literature-agent` reads papers and the `data-agent` builds test sets and candidate pools, both as subagents of the research agent and only for studies.
- The `verification-agent` checks each study once, at the end, as a fresh subagent. It is the only agent that may recompute or run a check on the research agent's claims, and it never works on an ordinary order.
- Several studies can run at once: one session each, and that session is the study's research agent. `mk study` keeps their records apart.
- This is on trial until one real study has finished, so the skill and these three briefs are in `release/dev-only.txt`. To release them, take them off that list, move the routes above into `.agents/agents/research-agent.md`, and add `mk study` to `docs/COMMANDS.md`.

## Two repositories

- This repository is the development version. The user version is published from it as `RuihaoQiu/materials-kitchen`, one commit per release.
- Every file not listed in `release/dev-only.txt` is the same in both. Write shared files so they are true in both: no mention of `docs/IMPROVEMENTS.md`, evals or the PI's cluster. Put dev-only text here or in a dev-only file, and the PI's cluster details in its ignored `docs/clusters/NAME.local.md`.
- A file that must differ for users has its user copy under `release/overlay/`, at the same path (the README and `CLAUDE.md`). Change both copies when the shared part changes.
- `tests/test_release.py` exports the current tree as a release would and fails if it holds a forbidden pattern or a broken link, so a leak is caught in the pull request, not at release.

## Releasing the user version

Release when `main` is green and the merged work is worth a version, not after every merge. Publishing needs the PI's yes for each release.

1. Write the user-facing release notes in `release/notes/VERSION.md` (for example `v0.2.0.md`): what changed for someone using MK, not the improvement log.
2. Keep a clone of the user repository on `main`, with nothing uncommitted.
3. From a clean checkout of this repository's `main`, run:

   ```sh
   uv run python release/release.py v0.2.0 --user-clone PATH
   ```

   It exports `HEAD`, drops the dev-only paths, puts the overlay in place, and stops on a forbidden pattern or a broken link. It then installs and tests the export in a fresh environment, and commits it to the user clone on top of the previous release, with the tag. It pushes nothing.
4. Look at the commit, then push it with the commands the script prints. Those also tag this repository and create the GitHub release from the notes.

Forbidden patterns are in `release/forbidden.txt`. Put patterns that must not appear in a public file themselves, such as the name of an unpublished paper, one per line in `release/forbidden.local.txt`, which Git ignores; the script reads both.
