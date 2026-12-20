# Searching for materials or predicting a property

For a study that fits or uses a model to score many structures. The rules in `SKILL.md` still hold.

- **Test structures come first.** `data-agent` sets them aside in `test-set.md` before any model has been run on them, and marks which may be in a pretrained model's training data: those measure memory, not prediction. Never fit or select with them.
- **Freeze the search before it starts,** as a prediction file: the model, the pool and its limits, the selection rule, and when to stop. Freeze `test-set.md` with it.
- **Each round:** `ml-agent` scores the pool. Take some of the best by the rule, some where the model is least sure, and a few rejected ones at random. `dft-agent` computes them with the settings of the reproduced number. Every one gets a row in the register.
- **Before computing candidates,** show the PI the list, with what `experiment-agent` finds published about making them or their relatives. Either may strike one out; give the reason in the register.
- **Only the DFT value counts** for a candidate. The model's number is why it was chosen.
- **Report the model's error on selected candidates apart from its error on the test structures.** A search finds the structures where the model's error flatters them. In our Ti–Al screen MACE was off by 43.5 meV/atom on known phases and 133.0 on the candidates it picked (`docs/cases/tial-filter.md`).
- **Calibrate against the same DFT that will confirm**, not a database's energies: those may mix functionals.
- **Stable** needs its own check, at least the energy above the hull of competing phases computed the same way. **New** needs the searches listed, in the literature and in more than one database.
- Give the hit rate, and say that recall is unknown beyond the random sample.
