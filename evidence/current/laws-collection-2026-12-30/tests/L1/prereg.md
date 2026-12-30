# PREREG L1: the repository's own Lean proof checker on formal/universal (written before the run)

Date (UTC): 2026-12-30. Run `python3 check_proofs.py --lean <lean 4.27.0-rc1 from the official GitHub release archive>` inside a scratch
clone of commit 4f1ea6198712233ea602472cf4925887bbb9adc7, directory formal/universal. The script compiles every project module into a
fresh temporary directory with Lean's bundled standard library and audits the transitive axioms (allowed: propext, Classical.choice, Quot.sound).
Predictions (pass/fail nodes, not claims of truth):
- L1.1  exit status 0.
- L1.2  no printed line contains `sorry`, `error`, or an axiom outside the allowed set.
- L1.3  the number of modules reported equals the number in the script's MODULES list (42, recorded not predicted if different).
Statuses: PASS / FAIL (first failing line verbatim) / BLOCKED(reason). Mathlib-based packages (adapters/MockThetaAnalytic, universal-cascade lean/general)
are not run here and are recorded BLOCKED(Mathlib source build or cache host not available).
