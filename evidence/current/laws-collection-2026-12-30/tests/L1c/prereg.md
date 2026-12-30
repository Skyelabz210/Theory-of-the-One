# PREREG L1c: the repository's own proof gate (formal/universal/check_proofs.py) applied to UniversalCascade.lean, original and kernel variant (written before the run)

Date (UTC): 2026-12-30. Follow-up to L2 (L2.7) and L2c (node L2c-d2). L1's, L2's and L2c's registered statuses are not changed.
Role: offline exact-integer batch (a Lean compile harness plus the repository's own checker); no S6 reading and no sister is loaded, so this is not a CRAM run.
Integers only; times are integer milliseconds.

## What is known before this run (stated so that nothing here is read as a blind prediction)
L2c measured, one theorem at a time, that the 14 native_decide theorems print [propext, Lean.ofReduceBool, Lean.trustCompiler] and that their `decide +kernel` twins print [propext].
The gate's allowed set is {propext, Classical.choice, Quot.sound}. L1c tests the GATE ITSELF (its own code path), not the axiom sets.

## Method (all in scratch copies under tests/L1c/work; the repository checkout is not modified)
- Four copies of the tracked files of formal/universal at commit 4f1ea6198712233ea602472cf4925887bbb9adc7 (`git ls-files`), each run with
  `python3 -I check_proofs.py --lean <Lean 4.27.0-rc1>` after the changes below. Limit 1800 s per run, at most 2 runs at a time.
  - V0 (control): nothing changed.
  - V1: MODULES gets one more entry, "UniversalCascade"; UniversalCascade.lean is added with `native_decide` kept and one line `#print axioms UC.NAME` inserted after each of its 14 theorem lines
    (the gate demands one axiom query per theorem, so this insertion is unavoidable for any file the gate is asked to accept).
  - V2: as V1, and the tactic of the 14 theorem lines changed from `native_decide` to `decide +kernel` (nothing else).
  - V3 (mutant): as V2, and one more theorem `cheat_native : checkProp1 30 = true := by native_decide` with its query appended before `end UC`.
- The only change to check_proofs.py in V1 to V3 is the one added MODULES entry (the harness records the unified diff).

## Criteria (each PASS or FAIL; BLOCKED only if a tool is missing)
- L1c.1  Control: V0 exits 0 and its verification.json equals the receipt of test L1 (tests/L1/receipt/verification.json): 581 declarations, and for all 42 files the same sha256, theorem count and
  (name, axiom list) rows.
- L1c.2  The original is rejected: V1 exits with status 1 and its last stderr line starts with `RuntimeError: Unexpected axioms in UC.` and names both Lean.ofReduceBool and Lean.trustCompiler.
- L1c.3  The kernel variant is accepted: V2 exits 0 with status PASS in its report, 595 theorem declarations (581 + 14), the 581 original rows equal to the receipt, and each of the 14 new rows has
  exactly the axiom list [propext].
- L1c.4  The gate is sensitive: V3 exits with status 1 and its last stderr line starts with `RuntimeError: Unexpected axioms in UC.cheat_native` and names Lean.ofReduceBool.
- L1c.5  Identity of the statements: deleting the 14 inserted query lines from V1's UniversalCascade.lean gives the original file byte for byte; V2's file differs from V1's on exactly 14 lines,
  each only by the tactic text; V1 to V3 check_proofs.py differs from V0's by exactly the one MODULES entry.

## Predictions (pass/fail nodes, not claims of truth; confidence in whole percent)
P1 L1c.1 PASS (97). P2 L1c.2 PASS (92); the first offending theorem named is UC.prop1_N30 (85). P3 L1c.3 PASS (88). P4 L1c.4 PASS (93). P5 L1c.5 PASS (99, by construction).
Risks I can name: the gate compares the printed names with the source's query names, so a name mismatch (UC. prefix) would make V2 fail with "Axiom output does not match queries"; I write the queries fully qualified (UC.NAME) for that reason.

## Testing DAG
| node | claim | test | inputs | gate | next if it fails |
|---|---|---|---|---|---|
| L1c-n1 | the scratch copies reproduce L1 | V0 | scratch copy, receipt of L1 | L1c.1 | stop; nothing below is believed |
| L1c-n2 | the gate rejects the native_decide original | V1 | scratch copy | L1c.2 | record the gate's actual outcome verbatim |
| L1c-n3 | the gate accepts the kernel variant | V2 | scratch copy | L1c.3 | first failing line verbatim; if a name mismatch, fix the harness and re-run as L1d |
| L1c-n4 | the gate cannot be satisfied by ignoring the new module | V3 | scratch copy | L1c.4 | the acceptance of V2 is not believed |
| L1c-n5 | only the intended lines differ | text diff | the four copies | L1c.5 | harness defect: discard the run |
If L1c.1 to L1c.5 hold: UniversalCascade.lean's 14 theorems pass the repository's own gate after one tactic change, and fail it as written; adding the file to MODULES and changing the tactic in the
repository is the owner's decision (not made here).
