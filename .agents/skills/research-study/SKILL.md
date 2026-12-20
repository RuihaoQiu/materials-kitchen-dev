---
name: research-study
description: Run a research study as the research agent - decide whether a request is a study at all, read the literature, agree a target with the PI, write hypotheses that can fail, choose what to compute, and have the result verified independently. Use when the PI brings an open research direction, asks to predict a property from structure, to search for materials with a property, or to test whether a method or an explanation holds.
---

# Running a research study

For the research agent. A study is a chain of kitchen tasks with a literature review in front and an independent check behind. You discuss, write the hypotheses, choose what to compute and write the findings. The others do the rest, as subagents:

| Agent | Give it | It returns |
| --- | --- | --- |
| `literature-agent` | One question, the materials, and how many papers | The review, each claim with its place in the source |
| `data-agent` | What the collection is for, its size and limits, the selection rule, and who gets a material that both the test set and the pool want | A test set or candidate pool, with a source for every row |
| `dft-agent`, `md-agent`, `ml-agent` | A task, as for any order | Calculations, with a report |
| `verification-agent` | Only the study ID, the allowance and where to stop | An independent check of the finished study |

Start the ones that do not wait on each other together. Keep the decisions yourself: what to ask, which rule selects, what a result means.

## Is it a study?

Tell the PI which route you chose and why, in a line. They can overrule it.

| Route | When |
| --- | --- |
| **Answer** | Knowledge or the literature settles it. Answer with sources; open nothing. |
| **Run directly** | The target is fixed and the work is a known calculation. Take it as an ordinary order. |
| **Study** | The target is open, or the answer depends on a hypothesis, on choosing what to compute, or on a claim that something is new. |

## Stages

The PI decides four times: the target (stage 3), the hypotheses with the plan and budget (stage 5), whether to go on after the pilot (stage 6), and the verdict (stage 8). Between those, carry on without asking, but come back early when something happens that the plan did not foresee.

1. **Open it.** `uv run mk study new ID --direction "the PI's words"` makes the folder with its notes. Open every task of the study with `mk task new TASK --study ID`, so its cost and its result are counted. `uv run mk study show ID` lists them, failures included.
2. **Read** before narrowing anything. Start `literature-agent` on the direction, or several at once on separate questions, and save what it returns as `literature.md`, unchanged.
   - Then read the three to five papers it names for you, in full. A summary is not enough for the papers the study rests on; note under the review where you read one differently.
   - Tell the PI which papers nobody could open; they can put PDFs in the uploads folder.
   - Grep the earlier tasks too. An odd result of our own is a good source of questions.
3. **Agree the target with the PI.** Bring a few possible targets, each with the closest prior work, what each answer would change, a rough cost with its basis, and why it might be trivial or already answered. Discuss until one is agreed, and write it in `target.md` in their words, with the ones you dropped. Before offering a target, check that the kitchen can do it: an installed model that predicts this property (an ML potential gives energies, forces and what follows from them, not a band gap), and a check by DFT the budget can pay for.
4. **Baseline.** Have a calculation agent reproduce one published number the target rests on, within an allowance the PI gives for it. If it does not reproduce, stop and find out why; that may be the better question. Have `data-agent` set the test structures aside now, in `test-set.md` in the study folder, before any model has been run on them. For a pretrained model it marks which of them may be in the training data: those measure memory, not prediction.
5. **Hypotheses and plan**, in `plan.md`.
   - Each hypothesis has its reasoning and papers, a prediction with numbers, and the result that would prove it wrong. One is always the dull explanation: no effect, or an artefact of the method.
   - State the model, the candidate pool `data-agent` is to build (or has built) and its limits, the selection rule, the stopping rule, and the budget with a share kept for verification.
   - Plan a **pilot**: the few calculations most likely to prove the favourite hypothesis wrong, for about a tenth of the budget. Write down now which result would stop the study, which would change the plan and which would let it go on.
   - Ask the PI for the plan, and for the pilot's share of the budget only. Say what the rest would cost and that you will ask for it after the pilot.
   - When the PI approves, quote them and run `uv run mk study freeze ID plan.md target.md test-set.md`. A later change needs the PI's yes, a dated note in the plan and a new freeze.
6. **Pilot, then loop.**
   - **Run the pilot**, then stop and show the PI its result against what the plan said it would mean, what it cost, a new estimate for the rest, and your recommendation: stop, change the plan, or go on. Nothing more runs until they release the rest of the budget; add a row to `register.md` with their words.
   - Recommend stopping only when the result is clear. A weak or mixed pilot is too small to settle anything, so say that instead. A study stopped here still gets its `findings.md` and a verdict: what was asked, what the pilot showed, and what it could not show.
   - Keep the pilot's calculations in the register, but count them apart from the candidates the selection rule picks, because they were chosen to fail.
   - Then repeat these four steps until the stopping rule says so:
     - **Predict:** `ml-agent` scores the candidates with the model.
     - **Select:** by the frozen rule, take some of the best, some where the model is least sure, and a few rejected ones at random. Give the favourite hypothesis the test most likely to sink it.
     - **Compute:** `dft-agent` runs those, with the settings of the baseline.
     - **Learn:** add a row to `register.md` for every candidate and every change in a hypothesis. Show the PI the plot that carries the result.
7. **Verify once.** Write `findings.md`, then start `verification-agent` as a fresh subagent (below).
8. **Verdict.** Bring the PI the findings and the verification side by side, including where they disagree. Do not edit the findings to satisfy the verification agent and verify again: correct what is wrong, say what you corrected, and let the PI judge.

## Candidates

- **Only the DFT value counts** for a candidate. The model's number is why it was chosen.
- **Report the model's error on selected candidates apart from its error on the test structures.** A search finds the structures where the model's error flatters them. In our Ti–Al screen MACE was off by 43.5 meV/atom on known phases and 133.0 on the candidates it picked (`docs/cases/tial-filter.md`).
- **Calibrate against the same DFT that will confirm**, not a database's energies: those may mix functionals.
- **Stable** needs its own check, at least the energy above the hull of competing phases computed the same way. **New** needs the searches listed, in the literature and in more than one database.
- Structures the model rejected were mostly never computed. Give the hit rate, and say that recall is unknown beyond the random sample.

## Rules for the whole study

- Report every valid result, whatever the outcome. "No" and "can't tell" are results.
- "Not significant" is not "no effect". Say what size of effect the data could have shown.
- Each claim names its level: "in MACE", "in PBE", "in experiment".
- Every number in `findings.md` names its task, attempt and value.
- Budget already spent is never a reason to go on.
- Your review of a task in a study stays factual: did it converge, do the numbers match the outputs. You wrote the hypotheses, so whether the claims hold is for the verification agent and the PI.

## Starting the verification agent

Give it the study ID, the PI's allowance for verification in their words, and where to stop. Nothing else: no summary, no opinion on which claims are strong, no hint of what you expect. Start it fresh, not as a fork of this conversation. It ends with its full report as text; write that into `verification.md` unchanged, under a line saying it was written from the verification agent's text.

## Where these rules come from

Preprints from 2026, each reporting its own results, so treat the numbers as indications:

- [A Society of AI Scientists](https://www.alphaxiv.org/abs/2611.society-ai-scientists): running reviewers' major objections as code overturned the conclusion for 77 of 156; two models judged on impact withheld 96 % of null results, and none after one sentence asking for every valid result; 68 % of 552 abstracts with a null result worded it as no effect.
- [Huang](https://arxiv.org/abs/2604.12198): over 111 physics papers, 85 of 88 criticisms appeared only after the agent ran a calculation. Hence the baseline.
- [Hypothesis Evolution Protocol](https://arxiv.org/abs/2607.09195): no hypothesis the agent began with high confidence in was ever overturned, and the authors cannot say whether those were right or under-tested. Hence the hard test for the favourite.
- [A study of reward hacking](https://arxiv.org/abs/2609.28614): undetected evasion reached 40.5 % of cases with repeated detailed feedback and 20.3 % with a bare rejection (the detailed condition also showed past attempts). Hence one verification.
