# Materials Kitchen

[![CI](https://github.com/RuihaoQiu/materials-kitchen-dev/actions/workflows/ci.yml/badge.svg)](https://github.com/RuihaoQiu/materials-kitchen-dev/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**AI agents that run materials simulations on a real cluster, and a loop that improves them from their own mistakes.**

**[User version](https://github.com/RuihaoQiu/materials-kitchen)** · **[Website](https://ruihaoqiu.github.io/materials-kitchen-dev/)** · [Interactive map](https://ruihaoqiu.github.io/materials-kitchen-dev/kitchen-concept.html) · [Concepts](docs/CONCEPTS.md) · [Benchmark record](docs/evals/vaspbench-v0.md) · [Improvement log](docs/IMPROVEMENTS.md)

Materials Kitchen (MK) is a workspace where AI agents plan, run and check DFT, molecular dynamics and machine-learning-potential calculations. MK records every step, and every result is checked against the outputs. What goes wrong becomes a fix to the kitchen or a rule for the agents. You set the compute allowance and merge every change.

## Follow every step

![How a task runs: plan, structure, input, resources, run, results, analysis](docs/images/live-steps.svg)

This animation is drawn with the recorded numbers of a real task, the lattice constant and bulk modulus of aluminium. While the agents work, `uv run mk watch` shows the same seven steps for every task on a [live page](docs/COMMANDS.md#watch-a-task) in your browser.

## The improvement loop

[![The improvement loop: propose, run, record, review, fix, merge](docs/images/improvement-loop.png)](https://ruihaoqiu.github.io/materials-kitchen-dev/#loop)

A builder AI proposes test cases with their checks written first. The agents run them, MK records every step, and the research agent reviews each result against the outputs. Kitchen problems become code with a failing test first; agent problems become changes to [AGENTS.md](AGENTS.md) or a skill. You merge each fix, and the next round tests it.

| Role | Who | Decides |
| --- | --- | --- |
| **PI** | You | The goal, the compute allowance, and every change that is merged |
| **Agents** | AI agents: a research agent, and DFT, MD and ML agents | Every scientific choice, with a reason and a source |
| **Kitchen** | The `mk` tool | Nothing scientific. It fetches, prepares, runs and records |
| **Builder** | An AI session working on MK itself | What to test next and how to fix what the tests found |

[One order, start to finish](https://ruihaoqiu.github.io/materials-kitchen-dev/#example) follows a real task through its plan, run, review and the three fixes it led to.
[A second example](https://ruihaoqiu.github.io/materials-kitchen-dev/#example-tial) chains two agents: an ML potential screens 1013 Ti–Al structures and DFT checks the best of them ([full write-up](docs/cases/tial-filter.md)).

## Results so far

On release v0 the agents solved **32 of the 34 VASPBench tasks** ([AutoDFT](https://arxiv.org/abs/2605.26179)), with 69 jobs and 122 core-hours. A task counts as solved when the agent met criteria it wrote before the run and the research agent agreed after checking the outputs.

The score has limits: it is not comparable with AutoDFT's own, the reviewer is the same AI that builds MK, each task ran once, and a later version could be fitted to these tasks. The [full record](docs/evals/vaspbench-v0.md) has every task and caveat.

## Get started

You need [uv](https://docs.astral.sh/uv/) and [Claude Code](https://claude.com/claude-code), or another agent that reads `AGENTS.md`.

```sh
git clone https://github.com/RuihaoQiu/materials-kitchen-dev.git
cd materials-kitchen
uv sync --locked --all-extras
claude   # or open the folder in the Claude desktop app
```

Then say **"set up the kitchen"**. The research agent takes you as far as you want:

| Level | You add | You can |
| --- | --- | --- |
| 1. Look around | nothing more | browse sources and models, plan tasks, prepare inputs |
| 2. Fetch data | your API keys in `.env` | fetch structures and reference data, saved with provenance |
| 3. Run jobs | an SSH connection to your cluster | have agents submit jobs within an allowance you set |

You type every key and password yourself. Running jobs also needs licences for the engines you use, such as VASP. To set things up by hand, see [install and configure](docs/CONFIGURATION.md).

## What is connected

- **Engines:** VASP, CP2K and LAMMPS on an LSF or Slurm cluster, and MACE on CPU ([cluster notes](docs/clusters/GUIDE.md)).
- **Sources:** Materials Project, AFLOW, COD, ICSD, NOMAD, OpenKIM and others; `mk catalog` lists them.
- **Models:** MACE, CHGNet, SevenNet and NEP ([remote runtimes](docs/REMOTE-RUNTIMES.md)).
- **Skills:** 14 guides the agents read before they work, in [`.agents/skills/`](.agents/skills/).

## Status

- This is the development version, where the loop runs. The version for users is [RuihaoQiu/materials-kitchen](https://github.com/RuihaoQiu/materials-kitchen); to use MK rather than develop it, start there.
- Jobs have run on one LSF cluster. Slurm submission is tested only against a stand-in scheduler; no real Slurm job has run yet.
- The builder is started by hand; there is no automatic eval runner yet.

## More

- [Concepts](docs/CONCEPTS.md): the roles, the team and how a task goes.
- [Commands](docs/COMMANDS.md): every `mk` command.
- [AGENTS.md](AGENTS.md): the house rules every agent follows.
- [Research studies](.agents/skills/research-study/SKILL.md) (on trial): how the research agent takes an open question from the literature to a verified answer.
- [Developing](docs/DEVELOPING.md): how the kitchen is fixed, and how the user version is released.
- [Testing](docs/TESTING.md): `uv run pytest` and `uv run ruff check .`.

MIT licence; see [LICENSE](LICENSE) and the [third-party notices](docs/THIRD_PARTY_NOTICES.md).
