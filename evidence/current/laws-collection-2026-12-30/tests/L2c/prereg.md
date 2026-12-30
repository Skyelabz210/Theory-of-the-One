# PREREG L2c: kernel-only re-check of the 14 `native_decide` theorems of UniversalCascade.lean (written before the run)

Date (UTC): 2026-12-30. Follow-up to test L2 (node L2-d3: "UniversalCascade.lean uses native_decide for 14 theorems; two axioms Lean.ofReduceBool and
Lean.trustCompiler"). L2's registered statuses are not changed; this test adds to them.
Role: offline exact-integer batch (a Lean compile harness). No S6 reading and no sister is loaded, so this is not a CRAM run and the four CRAM controls do not apply;
the harness has its own controls (below). Integers only; times are integer milliseconds.

## Input and method
- Input: evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean of commit 4f1ea6198712233ea602472cf4925887bbb9adc7 (the harness checks that the file equals that
  commit's blob byte for byte). The repository checkout is not modified; every file the harness writes is under tests/L2c/work/.
- Lean 4.27.0-rc1 (the repository pin), `lean <file>`, no Mathlib, wall limit 900 s per compile, at most 2 Lean processes at a time.
- The file has exactly 14 lines of the form `theorem NAME : STATEMENT := by native_decide` (lines 142-153 and 156-157). For each theorem the harness writes one file:
  everything before the first theorem line (the definitions, 141 lines), the one theorem line, a `#print axioms NAME` line, and `end UC`.
  - CONTROL files C_NAME keep `native_decide`.
  - KERNEL files K_NAME replace only the tactic by `decide +kernel` (the statement text is untouched). `decide +kernel` asks Lean's kernel to evaluate the
    decision procedure and check `of_decide_eq_true (Eq.refl true)`; it uses no compiled code, so it does not rely on Lean.ofReduceBool or Lean.trustCompiler.
  - MUTANT files must be rejected: M1 `uvec 10 6 17 = [1, -44, -32, -5056, -227266, -10662761]` (the last term of the paper's list raised by 1) by `decide +kernel`;
    M2 `checkProp1 30 = false` by `decide +kernel`; M3 `checkProp1 30 = false` by `native_decide`.
- Scope of any result: these are the 14 FINITE instances (series truncated at N = 10 to 14). The all-orders, all-s forms are stated in words in the file and are not tested here.

## Criteria (each PASS or FAIL; FAIL names what did not hold; BLOCKED only if a tool is missing)
- L2c.1  Harness faithful: all 14 CONTROL files exit 0 with no `error` line, and each prints exactly `depends on axioms: [Lean.ofReduceBool, Lean.trustCompiler]` for its theorem
  (this reproduces L2.7 one theorem at a time).
- L2c.2  Negative controls: M1, M2 and M3 are each rejected (exit status not 0, at least one `error` line, not a timeout).
- L2c.3  Kernel-only: each of the 14 KERNEL files exits 0 with no `error` line within 900 s. (Reported per theorem: pass, error with its first error line verbatim, or timeout.)
- L2c.4  Axioms of the kernel versions: for every KERNEL file that compiles, the printed axiom report is `does not depend on any axioms` (no Lean.ofReduceBool,
  no Lean.trustCompiler, no sorryAx, no other axiom).
- L2c.5  Statement identity: for each theorem, the name and the statement text of the KERNEL file equal those of the original line (only the tactic differs).

## Predictions (pass/fail nodes, not claims of truth; confidence in whole percent)
- P1  L2c.1 PASS (95 percent).   P2  L2c.2 PASS (95 percent).   P5  L2c.5 PASS (99 percent, by construction; it guards against the harness altering a statement).
- P3  L2c.3 PASS for all 14 (65 percent). Failure modes I expect, in order: wall time over 900 s for thm9_s11 or thm9_s15 (N = 14, the largest windows);
  "maximum recursion depth" in the kernel; a stuck `Int` division in `binomInt`. The definitions use structural recursion only (List.range, foldl, powT by pattern matching,
  no termination_by), which the kernel can reduce.
- P4  L2c.4 PASS for every file that compiles (90 percent).
- P6  The slowest KERNEL file is thm9_s11 or thm9_s15 (60 percent). Recorded, not a criterion.

## Testing DAG
| node | claim | test | inputs | gate | next if it fails |
|---|---|---|---|---|---|
| L2c-n1 | the harness reproduces L2.7 per theorem | C_ files | the 14 control files | L2c.1 | fix the harness before reading anything else |
| L2c-n2 | the harness can reject a false statement under both tactics | M1, M2, M3 | 3 mutant files | L2c.2 | a PASS elsewhere is not believed until this holds |
| L2c-n3 | each finite instance is kernel-checkable | K_ files | 14 kernel files | L2c.3 | per failing theorem: record the first error line; new test L2d with `set_option maxRecDepth` raised and a 3600 s limit, own preregistration |
| L2c-n4 | kernel-checked means no extra axiom | `#print axioms` | the compiling K_ files | L2c.4 | name the axiom and the theorem |
| L2c-n5 | the statements were not weakened | text comparison | 14 pairs | L2c.5 | harness defect: discard the run |
If L2c.3 and L2c.4 both hold for all 14, the reason for L2's FAIL on L2.7 (trust in the compiler) is removable by changing one tactic in the repository file; whether to change the
file is the owner's decision (not made here), and L2c adds the kernel-checked status to the 14 theorems with the scope above.
