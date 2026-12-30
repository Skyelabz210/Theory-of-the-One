# Test index (generated)

| criterion | status | claim | window |
|---|---|---|---|
| L1.1 | PASS | check_proofs.py exits with status 0 | formal/universal, fresh temporary build, bundled Std (no Mathlib), Lean 4.27.0-r |
| L1.2 | PASS | No printed line contains sorry, error or an axiom outside {propext, Classical.choice, Quot.sound} | all printed lines of the checker |
| L1.3 | PASS | The number of modules reported equals the number of modules in the script's MODULES list (42) | module_theorem_counts of the receipt |
| R27.1 | PASS | Both generated files exist with size 23 * 1,400,001 * 4 bytes | primes 2147145001 and 2147024881, N = 1,400,000 (gen_q_series.c, gcc -O3 -march= |
| R27.2 | PASS | sha256 of both generated files are listed in shared-series-arrays-sha256.txt | the two generated files |
| R27.3 | PASS | Every regenerated row equals the stored array term by term | rows f0, f1, psi0, psi1, F0, F1, chi0, chi1, G0, G1, G2 for both primes, 1,400,0 |
| R27.4 | PASS | n11_laws_on_the_long_window.py exits 0 and its printed output equals logs/laws_long_window_log.txt line for line, except time lines | full 1.4M window, 67 output lines |
| R28.1 | PASS | check_mandatory_controls.py on HEAD AGENTS.md prints the recorded RED result (line 1 FAIL, line 2 PASS with controls_passed absent) | AGENTS.md sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1e |
| R28.2 | PASS | mandatory_controls.patch applies cleanly to HEAD AGENTS.md and the patched copy prints the recorded GREEN result | patch made from main 67f008f; applied to 4f1ea61; patched sha256 c64a94c6e630804 |
| R28.3 | PASS | tools/check_instance_contract.py prints the same PASS lines on HEAD and on the patched copy | 6 configurations, 2062 off-by-one cases on sister 23, 361709 signed sources |
| R28.4 | PASS | compendium_checks.py output equals compendium_checks_output.txt byte for byte | 13 lines |
| R28.5 | BLOCKED(the script imports a2_arrow_suite from NINE65_v7/scr | ieee754_baseline.py (BASELINE ONLY) output equals ieee754_output.txt | not run past its import |
| R28.6 | BLOCKED(NINE65_v7 scripts not available) | census.py needs NINE65_SCRIPTS (the NINE65_v7 repository) and is BLOCKED without it | not run past its import |
