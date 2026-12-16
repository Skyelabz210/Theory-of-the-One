# Integration replay

- Original bundle: all nine SHA-256 file checks passed before and after `python3 verify.py`. Regenerated traces, receipt and pole CSV are byte-identical to the upload.
- Parameterized prime-11 gate: both tracks match 2,063 complete trace rows each (step 0 through 2062), then refuse output 2063.
- Independent rerun of the original pulse at prime 29, capacity 252 and target 6: `CRAM_P=29 python3 -IB sweep.py pulses 252 6 3500 320 8 0`. Refusal 3276, zero exact-prefix, field, or scale mismatches; agrees with the archived larger requested horizon because this run had already refused.
- Independent rerun of the same pulse at prime 13: `CRAM_P=13 python3 -IB sweep.py pulses 252 6 12000 320 8 0`. Completed the horizon 12000, zero exact-prefix, field, or scale mismatches; 251 certified digits. That is a horizon stop, not an observed refusal.
- Independent local theorem replay: run `node replay.cjs`. See the checks in [proof notes](PROOFS.md).

Only these selections of the supplementary sweeps were re-run on integration; the other source logs are imported evidence. A targeted build passed for the two new Lean modules; see [the retained axioms](lean-axioms.txt). No full-project, broader spatial-mesh, or hosted CI result is claimed.
