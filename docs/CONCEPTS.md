# Concepts: the lab and its tools

ÄLab is a computational materials lab. You are the PI (principal investigator), a team of AI agents does the research, and the lab's tools, the `alab` command, are what they share. Older records use the kitchen words the lab started with: Materials Kitchen or MK for ÄLab and its tools, the `mk` command for `alab`, `.kitchen/` for `.alab/`, cooking for running jobs, Kitchen feedback for Lab feedback and `MATERIALS_*` settings for `ALAB_*` (before 2026-12-26); owner for PI, head chef for research agent, and DFT, MD and ML chef for the calculation agents (before 2026-12-20).

## Who decides what

| Role | Who | Decides |
| --- | --- | --- |
| **PI** | You | The goal, the budget, whether any job may run, and whether a result is good enough |
| **Agents** | The AI team | Every scientific choice: which structures and sources, functional, cutoffs, k-points, potentials, protocols, whether a result looks converged, and what to change next |
| **Tools** | `alab` | Nothing scientific. It fetches what it is asked for, converts formats, enforces the house rules and records facts |

**The tools make no scientific decisions.** `alab prepare` writes a structure and a *draft* template with `<SELECT>` placeholders rather than silently choosing a cutoff; `alab inspect-output` reports a completion marker and says that it does not establish convergence. Reading the rest of an output is the agent's job: the agent searches the output itself (with `vasp-outcar`, `lammps-log` or `ase-log`) and decides what the lines mean. A default hidden in code would be a decision nobody sees. Named presets are acceptable only when the agent selects one explicitly and the task records that choice. Factual checks ("SCF did not converge in 60 steps") are facts, not decisions.

## The team

The team has a research agent and several calculation agents. The PI gives orders to the research agent, which is the default role of any session opened in this project (in the Claude desktop app or a plain `claude`). It splits them into tasks, hands each to a calculation agent as a subagent, brings every job to the PI for approval, and reviews each result before calling it done. The research agent never runs calculations, so its review stays independent of them. Calculation agents work only on their own tasks. Where the CLI works, the PI can also start any agent directly with `claude --agent NAME`.

| Agent | Runs as | Field |
| --- | --- | --- |
| Research agent | any session in this project | Takes orders, splits them into tasks for the other agents, passes on allowances, reviews results; never runs calculations |
| DFT agent | subagent `dft-agent` | VASP and CP2K: relaxations, electronic structure, reference data |
| MD agent | subagent `md-agent` | LAMMPS (GPUMD prepared only): equilibration, production runs, properties |
| ML agent | subagent `ml-agent` | MACE, CHGNet, SevenNet, NEP: choosing, checking and fitting potentials |

The briefs live in `.agents/agents/`; Claude Code finds them through the `.claude/agents` link. Every agent shares the same tools, house rules and ledger. Each brief names the model its agent runs on, in the `model:` line at its top; the agents here use Opus, since they make and check the scientific choices. A subagent always runs on its brief's model. A session opened in this project uses the model chosen for the session instead (in the Claude desktop app's model menu, or `claude --model opus`), so pick Opus there for the research agent.

## How a task goes

| Step | What it uses | Commands |
| --- | --- | --- |
| Take an order | Task | `alab task new ID --goal "…"` |
| Fetch from sources | Sources | `alab source ID … --save --task ID` |
| Prepare | Engine templates | `alab prepare ENGINE BUNDLE --task ID` (or a file with `--derived-from BUNDLE`), `alab attempt add` for other saved files, then `alab attempt record ID PATH...` for the files the agent writes |
| Choose a device | Local and remote hardware | `alab inventory`, `alab remote-inventory` |
| Run | Remote engines | `alab queues`, `alab attempt estimate TASK …`, `alab preview TASK SCRIPT`, then `alab submit TASK SCRIPT` (LSF or Slurm; within the compute allowance the PI sets) |
| Follow the job | Scheduler | `alab status TASK`, `alab cancel TASK` |
| Check the outputs | Output inspection | `alab collect TASK FILE...` (with the job report, so the actual use is recorded), `alab inspect-output ENGINE FILE --task ID`; `grep` with the `vasp-outcar`, `lammps-log` or `ase-log` skill; then `alab attempt outcome TASK passed\|failed --note` |
| Change something and rerun | A new attempt, starting from the last one's inputs | `alab attempt new ID --change "…" --reason "…" [--use vasp/POSCAR=vasp/CONTCAR] [--use-remote vasp/CHGCAR=vasp/CHGCAR]`; `alab attempt compare ID A B` shows what differs |
| Save the result | Key numbers, checks and plots | `alab attempt result TASK FILE.json`, then `alab attempt outcome TASK passed\|failed --note "…"` |
| Review | The task's history | `alab task show ID` |
| Look up earlier work | Past tasks with their verdict and cost | `grep` the goals and notes, then `alab task list ID...` for the ones that fit |
| Follow along | The live page | `alab watch` (the PI follows every step in a browser; view only) |

## Tasks, attempts and the ledger

```text
<storage>/tasks/<task-id>/
  task.json          goal, constraints, budget
  plan.md            the agent's plan
  decisions.md       the agent's reasoning for each choice
  report.md          the outcome, for the PI
  ledger.jsonl       append-only log of every alab action
  code/              the agent's own scripts
  attempts/
    1/  attempt.json  inputs/  outputs/
    2/  attempt.json  inputs/  outputs/    derived_from 1, with change and reason
```

- **Attempt.** One set of inputs to run. Attempt 1 is created with the task. Every later attempt is a rerun: it names its parent, *what* changed and *why*. Without `--from`, the parent is the latest attempt. Each attempt is stamped when it is created with the ÄLab commit, whether the checkout had uncommitted changes, and a checksum of the house rules, agent briefs and skills (`AGENTS.md` and `.agents/`), so a result can be tied to a release. `alab task show` lists the stamp as `lab` (as `kitchen` for attempts before 2026-12-26).
- **Ledger.** Each command run with `--task` appends one line: the time, action, attempt, safe arguments, input and output files with SHA-256 checksums, and any reported result. Files the agent writes itself, such as an INCAR, KPOINTS or a script in `code/`, enter the ledger through `alab attempt record`. Lines are never rewritten. Query-string values and parameters whose names look secret (key, token, secret, password, signature) are kept out of it.
- **Facts versus judgement.** The ledger and attempt records hold facts. The agent's reasoning goes into `decisions.md` and each attempt's `reason`. Reading `alab task show` together with `decisions.md` shows what was run, from which sources, and why each change was made.

## House rules

The tools enforce these regardless of the agent: bounded HTTPS retrieval (2 MiB, no redirects), credentials only sent to their own source, licensed files presence-checked only, provenance on everything saved, and model weights and scientific execution only on approved remote servers. Running a job will always need the PI's explicit approval. The tools cannot tell a command typed by the PI from one run by the agent, so that gate lives in the agent's permission settings, and the ledger records each approval.
