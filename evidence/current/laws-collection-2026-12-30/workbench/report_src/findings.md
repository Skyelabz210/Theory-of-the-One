Each line is a verified statement with its source. Scope and window are part of the statement. Nothing here strengthens a status beyond its test.

1. **Replay of the repository's own checkers (R01 to R26, fresh clone of commit 4f1ea61).** 25 of 26 scripts pass; 22 on the first run and 3 (R12, R21, R22) after a harness rerun.
   R12 needed python-flint; R21 and R22 import sibling scripts, which Python's isolated mode (-I) hides, so they were rerun without it (R12b, R21b, R22b pass).
   The 26th, R24 (`tools/replay_contract_controls.py`), fails on this checkout: it calls `Config(..., carried=...)`, a keyword the repository's contract module no longer has
   (the corrected 22 Dec text says nothing is carried and declares coprime primes as sisters), so the tool predates the correction. The four controls are exercised through the
   contract module itself in N0.2, N4, N4b.0a and the preflight (see the tests table). [tests/replay, tests/INDEX.md]
2. **Series regeneration (R27).** The 11 stored rows regenerate term by term for both register primes (22 of 22 row-prime pairs equal, 1,400,001 terms each); the `n11` replay prints the
   recorded 67 lines with 0 non-time differences. The row (q;q) has no stored array and is not compared. [R27.3, R27.4]
3. **Lean, the repository's own gate (L1).** `formal/universal`: 42 modules, 581 theorem declarations, every axiom set inside {propext, Classical.choice, Quot.sound}; 64 of them axiom-free. [L1.1 to L1.3]
4. **Lean sweep outside L1 (L2, L2b).** 62 of 62 compile-eligible files compile with 0 errors; 30 more are blocked only because they import Mathlib (not reachable here); tracked `.lean` files contain 0 `sorry`
   and 0 `axiom` declarations; the L1 receipt reproduces exactly (581 of 581 rows, re-derived by the coordinator from the raw audit logs); 152 further theorem constants of the L1 modules are inside the allowed three. [L2.2, L2.6, L2b.1, L2b.2]
5. **UniversalCascade.lean (L2.7, L2c, L1c).** Its 14 `native_decide` theorems (finite instances of Theorems 5 to 9, series truncated at N = 10 to 30) depend on Lean.ofReduceBool and Lean.trustCompiler besides propext, and the file is not in the
   gate's module list. Proved by `decide +kernel` instead, all 14 compile (slowest 26,298 ms) and depend on propext only. The repository's own gate rejects the original (`UC.prop1_N30`) and accepts the kernel variant
   (595 declarations) in scratch copies. Not changed in the repository; the decision is the owner's. The all-orders, all-s forms are not tested.
6. **Guard structure of the contract (N4b).** For single-tray +-1 mutants (47,106 of them) the first refusing gate and its text are predicted from the moduli alone with 0 disagreements. With the defect check (T03f) off, exactly these classes are admitted: adj:30031, low:30029, sis:23, ext:17, ext:19, star1, star2. With the T05 lifted-shell lock off, only adj:30031 at lifted states is admitted (1,990 mutants). The view locks and the pairwise locks are never the sole guard of any class. With every gate on, the contract refuses all of them (N4b.1, N4b.2, N4b.3).
7. **The nine-phase agenda items that cannot be tested from this repository** are recorded as BLOCKED with the missing definition or source named (N1.7, N6.2d, N6.4b) and as owner decisions below; none is dismissed.
