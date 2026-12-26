# ÄLab

[![CI](https://github.com/RuihaoQiu/materials-kitchen-dev/actions/workflows/ci.yml/badge.svg)](https://github.com/RuihaoQiu/materials-kitchen-dev/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**A computational materials lab staffed by AI agents. You are the PI.**

**[User version](https://github.com/RuihaoQiu/materials-kitchen)** · **[Website](https://ruihaoqiu.github.io/materials-kitchen-dev/)** · [Interactive map](https://ruihaoqiu.github.io/materials-kitchen-dev/lab-map.html) · [Concepts](docs/CONCEPTS.md) · [Benchmark record](docs/evals/vaspbench-v0.md) · [Improvement log](docs/IMPROVEMENTS.md)

Bring a claim to prove, a result to explain or an open problem. A team of AI agents works on it with you: it reads, argues, runs DFT, molecular dynamics and machine-learning-potential calculations on your cluster, and checks every result against the outputs. The evidence is computational; there are no lab experiments here. The lab's tools, the `alab` command, are what they share: it fetches, prepares, submits and records, and never makes a scientific choice. You steer the work, judge the results and merge every change.

![The team at work with you: you bring a claim, the lead picks the next move, the experts give their views, the claim becomes a test, the ML and DFT agents compute, you see the evidence, the verification agent checks, and you give the verdict](docs/images/team.svg)

*How the team works on a claim with you. The numbers are real, but they come from separate tasks and trials, not from one study.*

## The lab

| Role | Who | What it does |
| --- | --- | --- |
| **PI** | You | Brings the problem, works on it with the team and judges the result |
| **Research agent** | The lead, and the only one who talks to you | Judges the next move, calls in the others and reviews every result. Never runs a calculation |
| **DFT, MD and ML agents** | One per field | Choose the method, run the jobs and check them, with a reason and a source for every choice |
| **Literature agent** (on trial) | For studies | Finds and reads papers, with the exact place in the source for each claim |
| **Theory agent** (on trial) | For studies | Explains and estimates: what could cause this, how large it should be, and which test tells the causes apart |
| **Experiment agent** (on trial) | For studies | Reads published experiments, and says which computed quantity can fairly be compared with a measurement |
| **Data agent** (on trial) | For studies | Builds test sets and candidate pools from the databases, with a source for every row |
| **Verification agent** (on trial) | For studies | Checks the findings once, independently, from the raw outputs |
| **Tools** | The `alab` command | Fetches, prepares, submits and records. Decides nothing scientific |
| **Builder** | An AI session working on ÄLab itself | Reads what went wrong and proposes the fix as a pull request |

You talk to the research agent as you would to a colleague. A quick question gets an answer with sources. A calculation you have already decided on is run as an order, within a compute allowance you set. A claim, a result or an open problem becomes a **study** (on trial), which the team works on with you.

## How a study goes

[![A study: you bring a problem, the research agent judges the next move again and again, then the findings are verified and you give the verdict](docs/images/study-loop.png)](https://ruihaoqiu.github.io/materials-kitchen-dev/#study)

There are no fixed steps. After every answer and every result, the research agent judges what the problem needs now: ask you, read, turn the claim into a computable test, calculate, consult the team, or rethink. It tells you which and why, and you can redirect it.

- **You are a co-researcher.** Your ideas are tested like any other, and the agent has to say when the evidence goes against them or the team is split.
- **Cost is told, not requested.** You hear what the work might cost, then it goes ahead. If the figure more than doubles, it waits for your answer.
- **The rules that keep it honest:** each prediction is saved before its test, failures stay on record, and an agent with no part in the work checks the main claims before they are called findings.
- **The findings say** what the calculations prove, what they only make likely, and what computation cannot settle.

The full procedure is in the [research-study skill](.agents/skills/research-study/SKILL.md).

No real study has been run yet. Everything below comes from ordinary orders.

## Follow every calculation

<img src="docs/images/live-steps.svg" width="560" alt="How a task runs: plan, structure, input, resources, run, results, analysis">

This animation is drawn with the recorded numbers of a real task, the lattice constant and bulk modulus of aluminium. While the agents work, a [live page](docs/COMMANDS.md#watch-a-task) (`uv run alab watch`) shows the same steps for every task in your browser, from your order to the research agent's review, with who does each.

## The improvement loop

[![The improvement loop: propose, run, record, review, fix, merge](docs/images/improvement-loop.png)](https://ruihaoqiu.github.io/materials-kitchen-dev/#loop)

A builder AI proposes test cases with their checks written first. The agents run them, `alab` records every step, and the research agent reviews each result against the outputs. Problems with the tools become code with a failing test first; agent problems become changes to [AGENTS.md](AGENTS.md) or a skill. You merge each fix, and the next round tests it.

[One order, start to finish](https://ruihaoqiu.github.io/materials-kitchen-dev/#example) follows a real task through its plan, run, review and the three fixes it led to.
[A second example](https://ruihaoqiu.github.io/materials-kitchen-dev/#example-tial) chains two agents: an ML potential screens 1013 Ti–Al structures and DFT checks the best of them ([full write-up](docs/cases/tial-filter.md)).

## Results so far

On release v0 the agents solved **32 of the 34 VASPBench tasks** ([AutoDFT](https://arxiv.org/abs/2605.26179)), with 69 jobs and 122 core-hours. A task counts as solved when the agent met criteria it wrote before the run and the research agent agreed after checking the outputs.

The score has limits: it is not comparable with AutoDFT's own, the reviewer is the same AI that builds ÄLab, each task ran once, and a later version could be fitted to these tasks. The [full record](docs/evals/vaspbench-v0.md) has every task and caveat.

## Get started

You need [uv](https://docs.astral.sh/uv/) and [Claude Code](https://claude.com/claude-code), or another agent that reads `AGENTS.md`.

```sh
git clone https://github.com/RuihaoQiu/materials-kitchen-dev.git
cd materials-kitchen-dev
uv sync --locked --all-extras
claude   # or open the folder in the Claude desktop app
```

Then say **"set up the lab"**. The research agent takes you as far as you want:

| Level | You add | You can |
| --- | --- | --- |
| 1. Look around | nothing more | browse sources and models, plan tasks, prepare inputs |
| 2. Fetch data | your API keys in `.env` | fetch structures and reference data, saved with provenance |
| 3. Run jobs | an SSH connection to your cluster | have agents submit jobs within an allowance you set |

You type every key and password yourself. Running jobs also needs licences for the engines you use, such as VASP. To set things up by hand, see [install and configure](docs/CONFIGURATION.md).

## What is connected

- **Engines:** VASP, CP2K and LAMMPS on an LSF or Slurm cluster, and MACE on CPU ([cluster notes](docs/clusters/GUIDE.md)).
- **Sources:** Materials Project, AFLOW, COD, ICSD, NOMAD, OpenKIM and others; `alab catalog` lists them.
- **Models:** MACE, CHGNet, SevenNet and NEP ([remote runtimes](docs/REMOTE-RUNTIMES.md)).
- **Skills:** 14 guides the agents read before they work, in [`.agents/skills/`](.agents/skills/).

## Status

- This is the development version, where the loop runs. The version for users is [RuihaoQiu/materials-kitchen](https://github.com/RuihaoQiu/materials-kitchen); to use ÄLab rather than develop it, start there.
- Jobs have run on one LSF cluster. Slurm submission is tested only against a stand-in scheduler; no real Slurm job has run yet.
- No real study has been run. The literature, theory, experiment, data and verification agents are on trial.
- The builder is started by hand; there is no automatic eval runner yet.

## More

- [Concepts](docs/CONCEPTS.md): the roles, the team and how a task goes.
- [Commands](docs/COMMANDS.md): every `alab` command.
- [AGENTS.md](AGENTS.md): the house rules every agent follows.
- [Developing](docs/DEVELOPING.md): how the lab is fixed, and how the user version is released.
- [Testing](docs/TESTING.md): `uv run pytest` and `uv run ruff check .`.

MIT licence; see [LICENSE](LICENSE) and the [third-party notices](docs/THIRD_PARTY_NOTICES.md).
