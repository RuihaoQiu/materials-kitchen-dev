# Materials Kitchen

[![CI](https://github.com/RuihaoQiu/materials-kitchen-dev/actions/workflows/ci.yml/badge.svg)](https://github.com/RuihaoQiu/materials-kitchen-dev/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**A materials research lab staffed by AI agents. You are the PI.**

**[User version](https://github.com/RuihaoQiu/materials-kitchen)** · **[Website](https://ruihaoqiu.github.io/materials-kitchen-dev/)** · [Interactive map](https://ruihaoqiu.github.io/materials-kitchen-dev/kitchen-concept.html) · [Concepts](docs/CONCEPTS.md) · [Benchmark record](docs/evals/vaspbench-v0.md) · [Improvement log](docs/IMPROVEMENTS.md)

Bring an order or an open question. A team of AI agents plans the work, runs DFT, molecular dynamics and machine-learning-potential calculations on your cluster, and checks every result against the outputs. Materials Kitchen (MK) is the toolkit they share: it fetches, prepares, submits and records, and never makes a scientific choice. You set the compute allowance, judge the results and merge every change.

![The team at work on a study: you bring a question, the agents read, set a test aside, compute and verify, and you give the verdict](docs/images/team.svg)

*How the team takes on an open question. The numbers are real, but they come from separate tasks and trials, not from one study.*

## The lab

| Role | Who | What it does |
| --- | --- | --- |
| **PI** | You | Sets the direction and the compute allowance, and judges the result |
| **Research agent** | Your point of contact | Splits the work, forms the hypotheses and reviews every result. Never runs a calculation |
| **DFT, MD and ML agents** | One per field | Choose the method, run the jobs and check them, with a reason and a source for every choice |
| **Literature agent** (on trial) | For studies | Finds and reads papers, with the exact place in the source for each claim |
| **Data agent** (on trial) | For studies | Builds test sets and candidate pools from the databases, with a source for every row |
| **Verification agent** (on trial) | For studies | Checks a finished study once, independently, from the raw outputs |
| **Kitchen** | The `mk` tool | Fetches, prepares, submits and records. Decides nothing scientific |
| **Builder** | An AI session working on MK itself | Reads what went wrong and proposes the fix as a pull request |

You talk to the research agent, and it picks one of three routes:

- **Answer:** the literature settles it. You get an answer with sources, and nothing is run.
- **Run directly:** you know what you want calculated. It becomes one or more tasks for the calculation agents.
- **Study** (on trial): the question is open, such as predicting a property from a structure or searching for a material with that property.

## How a study goes

[![A study: direction, read, target, baseline, plan, rounds, verify, verdict](docs/images/study-loop.png)](https://ruihaoqiu.github.io/materials-kitchen-dev/#study)

You give the direction, then decide four times: the target, the plan with its budget, whether to go on after a small pilot, and the verdict. In between, the agents read, reproduce a published number, and work through rounds of predicting, selecting and computing. The pilot runs the few calculations most likely to prove the idea wrong, and the rest of the budget waits until you have seen it. The approved plan is frozen, and every result is reported, misses included. The full procedure is in the [research-study skill](.agents/skills/research-study/SKILL.md).

No real study has been run yet. Everything below comes from ordinary orders.

## Follow every calculation

<img src="docs/images/live-steps.svg" width="560" alt="How a task runs: plan, structure, input, resources, run, results, analysis">

This animation is drawn with the recorded numbers of a real task, the lattice constant and bulk modulus of aluminium. While the agents work, `uv run mk watch` shows the same seven steps for every task on a [live page](docs/COMMANDS.md#watch-a-task) in your browser.

## The improvement loop

[![The improvement loop: propose, run, record, review, fix, merge](docs/images/improvement-loop.png)](https://ruihaoqiu.github.io/materials-kitchen-dev/#loop)

A builder AI proposes test cases with their checks written first. The agents run them, MK records every step, and the research agent reviews each result against the outputs. Kitchen problems become code with a failing test first; agent problems become changes to [AGENTS.md](AGENTS.md) or a skill. You merge each fix, and the next round tests it.

[One order, start to finish](https://ruihaoqiu.github.io/materials-kitchen-dev/#example) follows a real task through its plan, run, review and the three fixes it led to.
[A second example](https://ruihaoqiu.github.io/materials-kitchen-dev/#example-tial) chains two agents: an ML potential screens 1013 Ti–Al structures and DFT checks the best of them ([full write-up](docs/cases/tial-filter.md)).

## Results so far

On release v0 the agents solved **32 of the 34 VASPBench tasks** ([AutoDFT](https://arxiv.org/abs/2605.26179)), with 69 jobs and 122 core-hours. A task counts as solved when the agent met criteria it wrote before the run and the research agent agreed after checking the outputs.

The score has limits: it is not comparable with AutoDFT's own, the reviewer is the same AI that builds MK, each task ran once, and a later version could be fitted to these tasks. The [full record](docs/evals/vaspbench-v0.md) has every task and caveat.

## Get started

You need [uv](https://docs.astral.sh/uv/) and [Claude Code](https://claude.com/claude-code), or another agent that reads `AGENTS.md`.

```sh
git clone https://github.com/RuihaoQiu/materials-kitchen-dev.git
cd materials-kitchen-dev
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
- No real study has finished; the literature, data and verification agents are on trial.
- The builder is started by hand; there is no automatic eval runner yet.

## More

- [Concepts](docs/CONCEPTS.md): the roles, the team and how a task goes.
- [Commands](docs/COMMANDS.md): every `mk` command.
- [AGENTS.md](AGENTS.md): the house rules every agent follows.
- [Developing](docs/DEVELOPING.md): how the kitchen is fixed, and how the user version is released.
- [Testing](docs/TESTING.md): `uv run pytest` and `uv run ruff check .`.

MIT licence; see [LICENSE](LICENSE) and the [third-party notices](docs/THIRD_PARTY_NOTICES.md).
