# Parallel measurements from PR 42

[Source tree at a9de0962e9](https://github.com/Skyelabz210/Theory-of-the-One/tree/a9de0962e90ca79b7e605c45c67b6d7a709805aa/evidence/current/laws-collection-2026-12-30/) · [Primary tests](../../tests/) · [Primary connections](../../connections/)

These eight complete test folders preserve the source run, including its scripts, inputs within each test folder, outputs, criteria and preregistrations. The five connection files and [registration log](tests/PREREG_LOG.tsv) retain the run's own scope. N5b records a separate reconstruction of two blocked items. Its evidence does not change the status of the earlier observations. The historical primary register and the primary N5 draft are retained.

Compare by run, criterion, target, resolution, window and control. A different number of passes can reflect a different experiment even under the same ID. A failed prediction is part of the evidence.

From this directory, verify the recorded results and metadata with

```sh
python3 -I workbench/check_result.py N5 N5b N7 N8 N9a N9b P1 P2
```

Only the checker’s scratch root has been made relative. This verifies records. To reproduce a historical experiment that assumes its original surrounding tree, use the pinned source above and its workbench instructions.
