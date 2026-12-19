---
name: research-study
description: Run a research study as the head chef - decide whether a request is a study at all, read the literature, agree a target with the owner, write hypotheses that can fail, choose what to compute, and have the result verified independently. Use when the owner brings an open research direction, asks to predict a property from structure, to search for materials with a property, or to test whether a method or an explanation holds.
---

# Running a research study

For the head chef. A study is a chain of kitchen tasks with a literature review in front and an independent check behind. You read, discuss, write the hypotheses and choose what to compute. The station chefs cook, as always; you never do.

## Is it a study?

Tell the owner which route you chose and why, in a line. They can overrule it.

| Route | When |
| --- | --- |
| **Answer** | Knowledge or the literature settles it. Answer with sources; open nothing. |
| **Run directly** | The target is fixed and the work is a known calculation. Take it as an ordinary order. |
| **Study** | The target is open, or the answer depends on a hypothesis, on choosing what to compute, or on a claim that something is new. |

## Stages

The owner decides three times: the target (stage 3), the hypotheses with the plan and budget (stage 5), and the verdict (stage 8). Between those, carry on without asking, but come back early when something happens that the plan did not foresee.

1. **Open it.** `uv run mk study new ID --direction "the owner's words"` makes the folder with its notes. Open every task of the study with `mk task new TASK --study ID`, so its cost and its result are counted. `uv run mk study show ID` lists them, failures included.
2. **Read** before narrowing anything, and write `review.md`.
   - Each claim carries its link and the sentence it rests on. Say whether you read the full text or the abstract only. Never cite a search snippet.
   - Look for where papers disagree, not only for what they agree on. List the searches, and the papers you could not get; the owner can put PDFs in the uploads folder.
   - Grep the earlier tasks too. An odd result of our own is a good source of questions.
3. **Agree the target with the owner.** Bring a few possible targets, each with the closest prior work, what each answer would change, a rough cost with its basis, and why it might be trivial or already answered. Discuss until one is agreed, and write it in `target.md` in their words, with the ones you dropped. Before offering a target, check that the kitchen can do it: an installed model that predicts this property (an ML potential gives energies, forces and what follows from them, not a band gap), and a check by DFT the budget can pay for.
4. **Baseline.** Have a chef reproduce one published number the target rests on, within an allowance the owner gives for it. If it does not reproduce, stop and find out why; that may be the better question. Set the test structures aside now, in `test-set.md` in the study folder, before any model has been run on them. For a pretrained model, say which of them may be in its training data: those measure memory, not prediction.
5. **Hypotheses and plan**, in `plan.md`.
   - Each hypothesis has its reasoning and papers, a prediction with numbers, and the result that would prove it wrong. One is always the dull explanation: no effect, or an artefact of the method.
   - State the model, where candidates come from, the selection rule, the stopping rule, and the budget with a share kept for verification.
   - When the owner approves, quote them and run `uv run mk study freeze ID plan.md target.md test-set.md`. A later change needs the owner's yes, a dated note in the plan and a new freeze.
6. **Loop**, until the stopping rule says so.
   - **Predict:** a chef scores the candidates with the model.
   - **Select:** by the frozen rule, take some of the best, some where the model is least sure, and a few rejected ones at random. Give the favourite hypothesis the test most likely to sink it.
   - **Compute:** a chef runs DFT on those, with the settings of the baseline.
   - **Learn:** add a row to `register.md` for every candidate and every change in a hypothesis. Show the owner the plot that carries the result.
7. **Verify once.** Write `findings.md`, then start `verifier` as a fresh subagent (below).
8. **Verdict.** Bring the owner the findings and the verification side by side, including where they disagree. Do not edit the findings to satisfy the verifier and verify again: correct what is wrong, say what you corrected, and let the owner judge.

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
- Your review of a task in a study stays factual: did it converge, do the numbers match the outputs. You wrote the hypotheses, so whether the claims hold is for the verifier and the owner.

## Starting the verifier

Give it the study ID, the owner's allowance for verification in their words, and where to stop. Nothing else: no summary, no opinion on which claims are strong, no hint of what you expect. Start it fresh, not as a fork of this conversation. It ends with its full report as text; write that into `verification.md` unchanged, under a line saying it was written from the verifier's text.

## Where these rules come from

Preprints from 2026, each reporting its own results, so treat the numbers as indications:

- [A Society of AI Scientists](https://www.alphaxiv.org/abs/2611.society-ai-scientists): running reviewers' major objections as code overturned the conclusion for 77 of 156; two models judged on impact withheld 96 % of null results, and none after one sentence asking for every valid result; 68 % of 552 abstracts with a null result worded it as no effect.
- [Huang](https://arxiv.org/abs/2604.12198): over 111 physics papers, 85 of 88 criticisms appeared only after the agent ran a calculation. Hence the baseline.
- [Hypothesis Evolution Protocol](https://arxiv.org/abs/2607.09195): no hypothesis the agent began with high confidence in was ever overturned, and the authors cannot say whether those were right or under-tested. Hence the hard test for the favourite.
- [A study of reward hacking](https://arxiv.org/abs/2609.28614): undetected evasion reached 40.5 % of cases with repeated detailed feedback and 20.3 % with a bare rejection (the detailed condition also showed past attempts). Hence one verification.
