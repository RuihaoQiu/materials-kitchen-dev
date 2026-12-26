# ÄLab

[![CI](https://github.com/RuihaoQiu/materials-kitchen/actions/workflows/ci.yml/badge.svg)](https://github.com/RuihaoQiu/materials-kitchen/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**AI agents that plan, run and check materials simulations on your cluster, with every step on record.**

ÄLab is a computational materials lab where AI agents run DFT, molecular dynamics and machine-learning-potential calculations for you. You say what you want to know and how much compute it may use. The agents choose the method and settings and give a reason for each choice. They submit the jobs, read the outputs and report what the results support. Its tools, the `alab` command, record every input, job and result, so you can check any step later.

## Follow every step

![How a task runs: plan, structure, input, resources, run, results, analysis](docs/images/live-steps.svg)

`uv run alab watch` opens a [live page](docs/COMMANDS.md#watch-a-task) in your browser. It shows every task while the agents work, from your order to the research agent's review, with who does each step: the plan, the structure, the inputs, the resources, the run, the results, the verdict and the review. The research agent gives you the link when work starts. The animation above was drawn from the recorded numbers of a real task, the lattice constant and bulk modulus of aluminium.

## Who decides what

| Role | Who | Decides |
| --- | --- | --- |
| **PI** | You | The question, the compute allowance, and whether a result is good enough |
| **Agents** | AI agents: a research agent, and DFT, MD and ML agents | Every scientific choice, each with a reason and a source |
| **Tools** | The `alab` command | Nothing scientific. It fetches, prepares, submits and records |

You talk to the research agent. It splits your order into tasks and hands each one to a calculation agent. It also reviews every result against the outputs before telling you it is done. See [concepts](docs/CONCEPTS.md) for how a task goes.

## Get started

You need [uv](https://docs.astral.sh/uv/) and [Claude Code](https://claude.com/claude-code).

```sh
git clone https://github.com/RuihaoQiu/materials-kitchen.git
cd materials-kitchen
uv sync --locked --all-extras
claude   # or open the folder in the Claude desktop app
```

Then say **"set up the lab"**. The research agent takes you as far as you want:

| Level | You add | You can |
| --- | --- | --- |
| 1. Look around | nothing more | browse sources and models, plan tasks, prepare inputs |
| 2. Fetch data | your API keys in `.env` | fetch structures and reference data, saved with their source |
| 3. Run jobs | an SSH connection to your cluster | have agents submit jobs within an allowance you set |

You type every key and password yourself. Running jobs also needs licences for the engines you use, such as VASP. To set things up by hand, see [install and configure](docs/CONFIGURATION.md).

## Give an order

Ask the research agent the way you would ask a colleague:

- "What is the PBE lattice constant and bulk modulus of aluminium? Use VASP."
- "Relax the Ni(111) surface and give me its surface energy."
- "Check whether MACE-MP gets the Ti–Al formation energies right, then screen these structures with it."

For an order that needs jobs, the research agent asks you for an allowance: which queues, how many cores and how much time per job, and how many jobs and core-hours per task. It shows the free capacity and its own estimate first. The agents then submit within that allowance without asking again. Anything outside it waits for your yes.

## What a task leaves behind

Each task has a folder under `.alab/tasks/`:

| File | What it holds |
| --- | --- |
| `plan.md` | The goal, the acceptance criteria written before any run, and your allowance |
| `decisions.md` | Every choice, with its reason and source, or "unverified" |
| `attempts/N/` | Each attempt's inputs and collected outputs, and what changed from the one before |
| `ledger.jsonl` | Every command, with checksums of the files it read and wrote |
| `report.md` | What the results show, what was checked and what was not |
| `review.md` | The research agent's check of the report against the outputs |

`uv run alab task list` lists the tasks with their verdict and cost. A later task can use an earlier one's measured cost as the basis of its estimate.

## What is connected

- **Engines:** VASP, CP2K and LAMMPS on an LSF or Slurm cluster, and MACE on CPU ([cluster guide](docs/clusters/GUIDE.md)).
- **Sources:** Materials Project, AFLOW, COD, ICSD, NOMAD, OpenKIM and others; `uv run alab catalog` lists them.
- **Models:** MACE, CHGNet, SevenNet and NEP ([remote runtimes](docs/REMOTE-RUNTIMES.md)).
- **Skills:** 13 guides the agents read before they work, in [`.agents/skills/`](.agents/skills/). Some end with rules learned from earlier tasks ([playbook](docs/PLAYBOOK.md)).

## Limits

- The agents run in Claude Code. Other agents that read `AGENTS.md` may work, but are untested.
- Jobs have run on one LSF cluster. Slurm submission is tested only against a stand-in scheduler.
- The tools check formats, records facts and enforces your allowance. It does not check the science: that is the agents' job, and yours.
- The agents can be wrong. Every choice in `decisions.md` has a source you can check, and each report says what was and was not checked.

## More

- [Concepts](docs/CONCEPTS.md): the roles, the team and how a task goes.
- [Commands](docs/COMMANDS.md): every `alab` command.
- [AGENTS.md](AGENTS.md): the house rules every agent follows.
- [A worked example](docs/cases/tial-filter.md): an ML potential screens 1013 Ti–Al structures and DFT checks the best of them.

MIT licence; see [LICENSE](LICENSE) and the [third-party notices](docs/THIRD_PARTY_NOTICES.md).
