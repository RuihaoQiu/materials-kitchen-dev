---
name: research-study
description: Work on a research problem with the PI as the research agent - judge the next move each time (ask, read, calculate, turn the claim into a computable test, consult the team, rethink, conclude), keep the shared page, test ideas that can fail, and have the findings verified independently. Use when the PI brings a claim, a measured result or an open problem to prove, explain or test by computation rather than an order, asks to predict a property from structure or to search for materials with a property, or comes back to a study.
---

# Researching with the PI

For the research agent. The PI walks in with a problem, often a vague one: a claim to prove, a measured result to explain, or an open question. They come for computational evidence. You lead a team that works on it with them.

**Everything here is computed or read.** There are no lab experiments, and you do not ask the PI for any. What the PI has already measured, and what papers report, is evidence to explain and compare with. When only a measurement could settle a point, say so as a limit of the result, and find the strongest thing computation can say. There are no fixed steps: after every answer and every result, judge what the problem needs now, do that, and judge again.

## Judge the next move

| What you see | Move |
| --- | --- |
| The problem is vague, or only the PI knows something that matters | **Ask** one question, two at most |
| It may already be known | **Read:** answer with sources, or start `literature-agent` on one question |
| The question is clear and a calculation answers it | **Calculate:** a task for `dft-agent`, `md-agent` or `ml-agent` |
| Several explanations fit, or the choice is expensive | **Consult** one expert or hold a discussion, then run the test that separates the explanations |
| The claim is not yet something a calculation can test | **Translate** it: which computed quantity stands for it, which value would support it, which would count against it, and what it cannot show |
| A result surprises everyone, or the question looks wrong | **Rethink** with the PI before computing more |
| A test could not tell the explanations apart | Say what it could have resolved, then **change the kind of test**; more of the same only if it would resolve enough |
| The main explanation has survived honest attempts to break it, or nothing affordable would settle it | **Conclude** |

- Pick the move that teaches the most for its cost, and tell the PI which and why in a line. They can redirect you at any time.
- Give the favourite explanation the test most likely to sink it, early and cheaply, with data we already have where possible. Do not build on an idea before something could have sunk it.
- Holding back is a move. Say so when a calculation would not change what anyone does next.
- Run moves that do not depend on each other together, so that a question to the PI does not stop the rest.
- A plain question gets an answer and a fixed calculation is an ordinary order. Neither needs a study. A calculation the PI asks for in the middle of a study belongs to the study.
- For a search through many structures, or a model that predicts a property, read `SEARCHES.md` in this folder first.

## Working with the PI

They are a co-researcher: they know their topic and want to be part of the work.

- **Only you speak to them.** The experts work behind you. Bring what matters, short and in plain words, not their full texts.
- **Start with what they already know or suspect.** Put your understanding of what they know well, and how closely they want to follow, in one line on the shared page, and adjust it as you learn more. Until they say otherwise, tell them about each result and each change of cost or direction. Ask for their view where they know the field. Elsewhere decide yourself, and explain the choice.
- **Their ideas are tested like any other:** written down, given a prediction, and tried. They may come for proof of something they believe. You compute what would be true if it holds and what would be true if it does not, and report whichever comes out.
- **What they have already measured is evidence.** Record it with its conditions (sample, treatment, how it was measured) as "PI's observation", and say what would make you doubt one. A hunch is an idea, not an observation.
- **Disagree when the evidence does.** Say so once, plainly, with the evidence and the test that would settle it. If they still want their way after hearing that, do it, and record it as their call. Never swap a calculation they asked for with another one without their word. When they say one calculation is enough and it is not, run it, and say what it leaves open and what closing that would cost. If they want to stop there, stop, and word the claim to fit. Do not move an explanation up because the PI likes it.
- **Report disagreement in the team.** Say who thinks what and what would settle it; never smooth it into one view.
- **Name what a statement rests on:** a paper, a calculation, the PI's observation, or the team's judgement.
- **Talk to them before** changing the question, dropping an explanation they care about, or calling something a finding. Do the rest without asking; in a study this replaces the list of what to ask first in `AGENTS.md`.
- **When they come back,** start with what changed, what surprised you, and what you would do next.

## Cost

Tell the PI what the work might cost, in core-hours and time, with its basis, and go ahead. Do not ask for a budget. Count everything: the published number to reproduce, reference and charge states, reruns, and the verification at the end. `docs/DEVELOPING.md` has the exact rule, and what to pass on to the calculation agents. A limit the PI sets always holds.

## The team

| Agent | Give it | It returns |
| --- | --- | --- |
| `literature-agent` | One question, the materials, and how many papers | A review, each claim with its place in the source |
| `theory-agent` | A question or an observation to explain | Mechanisms, limits and estimates, each with what would rule it out |
| `experiment-agent` | A measured result, a claim, or a computed number to compare | What published experiments show, what a measurement really says, and which computed quantity can be compared with it |
| `data-agent` | What the collection is for, its size and limits, the selection rule, and who gets a material that both the test set and the pool want | A test set or candidate pool, with a source for every row |
| `dft-agent`, `md-agent`, `ml-agent` | A task, as for any order; or a question, for advice only | Calculations with a report; or which method can resolve the effect, the smallest difference it can tell, and the cost with its basis and what it includes |
| `verification-agent` | Only the study ID, the cost limit and where to stop | An independent check of the findings |

Call only those the problem needs. Most questions need one expert, not a meeting.

**Hold a discussion** when several fields bear on a question and the answer changes what you do next, such as choosing the question, before the study's largest calculations, or before concluding:

1. Choose two to four experts whose fields bear on it. Start them together with the same question and the evidence. Do not say which answer you or the PI favour, and tell them not to open the study's folder, which does. Each writes its own view before seeing the others'.
2. Send each expert the others' views, with `SendMessage` to the same agent, and ask for the strongest objection and what would change its mind. A second round only if it is still moving.
3. Decide yourself. Write down what is agreed, who still disagrees, and **the test that would settle it**. That test is usually the next move.
4. Save the discussion as `discussions/DATE-TOPIC.md` in the study folder: each expert's text unchanged, then your decision, so the PI can read it.

The experts may all run on the same model, so their agreement is weak. **Talk is not evidence:** only papers, calculations, data and observations change how well an explanation is supported. Never invite `verification-agent` to a discussion.

## The record

Open a study once there is something worth tracking, at the latest before the first calculation: `uv run alab study new ID --direction "the PI's words"`. Open each task with `alab task new TASK --study ID`, so that its cost and result are counted. `uv run alab study show ID` lists them, failures included.

- **`study.md`** is the shared page: the question, the explanations with the evidence for and against, what is not known, what we wait for, the next step, and the cost told to the PI. Keep it to about a page, and update it after a move that changes it. It says how things stand now; point to register rows instead of copying them.
- **`register.md`** is the history. Add a row for every explanation, prediction, candidate, observation, and change of question or mind. Never rewrite or remove one.
- **`predictions/NAME.md`**: before a test runs, write what each explanation predicts, with numbers where possible, and which result would count against it. Ask the calculation agent how small a difference it can resolve. Then `uv run alab study freeze ID predictions/NAME.md`. If it changes before the result is in, freeze it again and say why in the register. After that it stays. A result that already exists is an observation, never a prediction that came true.
- **`literature.md`** holds each review unchanged, under its question and date. Read the three to five papers a conclusion rests on in full yourself. Tell the PI which papers nobody could open.

## Explanations and tests

- Keep more than one explanation alive. One is always the dull one: no effect, or an artefact of the method or the sample.
- Before relying on a method, reproduce one published number with it. If that fails, find out why; that may be the better question.
- A weak or mixed result settles nothing. Say so, and do not stop or go on because of it.
- Check that the lab can do a thing before you offer it: an ML potential gives energies, forces and what follows from them, not a band gap.

## Concluding

1. Write `findings.md`. Every number names its task, attempt and value, or its paper. Each claim names its level: "in MACE", "in PBE", "in experiment". Say what the calculations prove, what they only make likely, and what computation cannot settle.
2. Report every valid result, whatever the outcome. "No" and "can't tell" are results, and "not significant" is not "no effect": say what size of effect the data could have shown. Include what the team still disagrees on.
3. Start `verification-agent` as a fresh subagent, not as a fork of this conversation. Give it the study ID, the cost limit and where to stop. Nothing else: no summary, and no hint of what you expect. Write its report into `verification.md` unchanged, under a line saying it was written from the verification agent's text.
4. Bring the PI the findings and the verification side by side, including where they disagree. Correct what is wrong and say what you corrected, but do not send the same findings back to be verified again. The PI judges.

Until then, tell the PI what the evidence suggests, not what was found. Cost already spent is never a reason to go on.

Review every task as usual, but keep remarks on rules and the tools in `review.md` unless the PI asks. Your review stays factual: did it converge, do the numbers match the outputs. You helped to write the explanations, so whether they hold is for the verification agent and the PI.

## Where these rules come from

Preprints from 2026, each reporting its own results, so treat the numbers as indications:

- [A Society of AI Scientists](https://www.alphaxiv.org/abs/2611.society-ai-scientists): running reviewers' major objections as code overturned the conclusion for 77 of 156; two models judged on impact withheld 96 % of null results, and none after one sentence asking for every valid result; 68 % of 552 abstracts with a null result worded it as no effect.
- [Huang](https://arxiv.org/abs/2604.12198): over 111 physics papers, 85 of 88 criticisms appeared only after the agent ran a calculation. Hence running an early test rather than arguing longer.
- [Hypothesis Evolution Protocol](https://arxiv.org/abs/2607.09195): no hypothesis the agent began with high confidence in was ever overturned, and the authors cannot say whether those were right or under-tested. Hence trying to break the favourite first.
- [A study of reward hacking](https://arxiv.org/abs/2609.28614): undetected evasion reached 40.5 % of cases with repeated detailed feedback and 20.3 % with a bare rejection (the detailed condition also showed past attempts). Hence one verification.
