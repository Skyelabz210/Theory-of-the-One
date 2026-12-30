# PREREG REPLAY-0 (written before any replay is run)

Date (UTC): 2026-12-30. Scope: the repository's own checkers under tools/, run unchanged from a fresh local clone of
commit 4f1ea6198712233ea602472cf4925887bbb9adc7 in a scratch directory, with `python -I` of a venv that has mpmath 1.3.0 and numpy.
Every script is run once with default arguments (plus --receipt PATH where the script offers it).

Prediction for every script R01..R26 (a pass/fail node, not a claim): exit status 0 and no output line starting with "FAIL".
Counts of PASS lines are recorded, not predicted.
Scripts not run, with the reason fixed in advance:
- tools/check_compendium_cram_runs.py needs --kernel (the active kernel cram_contract_v3_2.py, not in the repository)       -> BLOCKED(kernel not supplied)
- tools/verify_winding_engine.sh and tools/verify_order34_native.sh need the Mathlib-based Lake packages                   -> BLOCKED(Mathlib build)
- tools/baseline_hl.py is a baseline module, not a check                                                                    -> NOT_RUN(role)
Statuses allowed: PASS, FAIL, BLOCKED(reason), NOT_RUN(reason), TIMEOUT(limit 1800 s each).
A FAIL names the script and the first failing line verbatim; it is reported per script and never read as a refutation of a law.
