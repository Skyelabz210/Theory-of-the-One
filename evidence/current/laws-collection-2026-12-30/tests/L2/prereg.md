# PREREG L2: Lean sweep of every tracked .lean file outside the L1 modules (written and registered before the sweep runs)

Run kind: **offline exact-integer batch (not a CRAM run)**. The script loads no S6 and no sister through the contract module; it uses
integers only (times in integer ms), no floats, no random module, and no CRT reconstruction or modular-inverse routine of any kind.
Owner's rules apply unchanged (TESTSPEC section 1). The real repository is read only (`git ls-files`, `git rev-parse`, `git hash-object`
without -w, file reads); every Lean run happens on copies under S/tests/L2/work/.

Pilot disclosure (before registration): I ran only tool-behaviour pilots on toy files in S/tests/L2/work/pilot/ (message format of `lean`,
`lean --deps` with empty stub .olean files, `-o` with LEAN_PATH staging, one meta-level axiom-audit prototype on an olean built from a copy
of the L1 module CrankParityProduct, timing of `-j1` against default threads), and static greps and a static import closure of the repo
(imports, sha256 equality of same-named files, `native_decide` lines). No in-scope file outside the L1 modules has been compiled yet.

## 1. Window and definitions (fixed)
- W1 Repo /home/user/Theory-of-the-One @ 4f1ea6198712233ea602472cf4925887bbb9adc7, `git ls-files '*.lean'` = 251 files.
- W2 L1 set = the 42 module names of `MODULES` in formal/universal/check_proofs.py (read from its text, not imported).
- W3 Scope A (the brief's in-scope set) = 251 - 42 (L1) - 117 (adapters/**) = **92 files** = 10 formal/universal Smoke files + formal/controls/OrderTest.lean
  + 73 under evidence/current/cram-research-cycle + 4 under evidence/current/open-nodes-2026-12-26 + 4 under evidence/current/universal-cascade-2026-12-27.
  FRICTION to be recorded: the brief says "63 files" for cram-research-cycle; the tracked count is 73 (92 in total is unaffected: the brief's other counts are consistent with 73).
- W4 Scope B (outside the brief's scope) = adapters/** = 117 files (113 MockThetaAnalytic, 4 CRAMMockThetaBridge). They are classified, not assumed. A file of B whose
  closure has no external and no unresolved import is compile-eligible and is compiled as an extension. B is never mixed into the brief's L2.5 totals (reported apart, L2.9).
- W5 Toolchain S/lean_toolchain/lean-4.27.0-rc1-linux/bin/lean (version line printed). Every Lean run uses `-j 1`, 300 s timeout per run, and at most 2 Lean processes
  run at any moment in every phase of the sweep.
- W6 Archive members S/virtual/**/*.lean (105 files) are scanned as text only (L2.6), never compiled.

## 2. Method (fixed before the run)
- M1 Header parse: comment-stripped text (the repo's own `without_comments`, obtained by reading check_proofs.py and exec-ing only that function's source), then `import` lines.
  Oracle: `lean --deps` on every one of the 251 files with LEAN_PATH pointing to a directory of empty stub .olean files for the non-core module names; the module-name list
  printed by Lean must equal the parsed list (plus implicit Init).
- M2 Classification of each import edge, in this fixed order: (a) core: root Init, Std or Lean; (b) external: root in {Mathlib, Batteries, Aesop, Qq, ProofWidgets, Plausible,
  ImportGraph, LeanSearchClient, Cli, KElimination} (KElimination = the git `require` of adapters/CRAMMockThetaBridge/lakefile.toml, NINE65_v7, not in this repo);
  (c) project: first tracked file found by: same directory; package root (nearest ancestor holding a lakefile; adapters only differ here); `prerequisites/` subdirectory;
  other directory of the same research tree (first 3 path components, nearest by common prefix); formal/universal (L1 set or not); adapters/**;
  (d) unresolved: none of the above (then S/virtual archive members are searched and named, but they are not builders). Each project edge records the "where" kind, the provider
  path, whether the provider is in the L1 set, other tracked files with the same module path, and whether those are byte-identical.
- M3 Static status of each file: OK (compile-eligible) iff every import is core or a project provider that is itself OK (L1-set providers are OK through their prebuilt oleans);
  else BLOCKED(external import X via chain) or BLOCKED(unresolved module X), X = first leaf in depth-first import order.
- M4 Compile: each OK file once, in topological order: copy the source to a fresh build dir at its module path; stage the .olean files of its provider closure (L1-set modules
  from S/lean_build/universal/.lake/build/lib/lean, every other provider from its own build in this sweep; a module name mapped to two non-identical providers = conflict, recorded);
  `lean -j 1 -o out/<module>.olean <module path>.lean` with cwd = the build dir and LEAN_PATH = the stage dir only. A file is COMPILED_PASS iff exit 0 and zero `error` message lines.
  A dependency that failed makes its dependents NOT_ATTEMPTED(dependency failed). Per file record: exit status, error line count, first error line verbatim, warning count,
  `declaration uses 'sorry'` count, every `#print axioms` output, elapsed ms; raw logs kept in S/tests/L2/work/logs/.
- M5 Axiom audit of every COMPILED_PASS unit: a generated file (never edited sources) imports Lean and the unit's module and walks the module's own constants from the olean
  ModuleData (public and private), skipping auto-generated auxiliary names (components that start with `_`, or `match_<digits>`, `proof_<digits>`, `eq_<digits>`, `eq_def`)
  without calling `collectAxioms`, and calls `Lean.collectAxioms` on every other constant; one output line per constant (kind, aux flag, name, axioms).
  This covers `private theorem`, `lemma`, defs and instances, which check_proofs.py's pattern `^\s*theorem` does not query.
- M6 Static policy scan: on comment-stripped text, word-boundary counts of sorry, admit, unsafe, axiom, constant, opaque, native_decide, decide, partial, implemented_by, ofReduceBool,
  plus the repo's own line-start declaration regexes for axiom/constant/opaque. Two strippers: A = the repo's function; C = a string-literal-aware variant of mine
  (a `--` or `/-` inside a "string" does not start a comment; string contents are masked). The results of A and C are both printed.
- M7 Cross-check against S/work/lean_decls.jsonl per file (extracted declarations by kind, theorem+lemma count) against the number of `#print axioms` outputs and against the
  user-level theorem count found in the olean (information only).
- M8 Tables: S/tests/L2/lean_sweep_table.tsv (one row per file of A, then B) and S/tests/L2/lean_axioms.tsv (declaration, file, axioms, plus kind and flags).
  Structured results also go to S/tests/L2/work/data.json; the decisive numbers are all printed in out.txt.

## 3. Criteria (pass/fail nodes with gates)
- **L2.1 Import graph.** Claim: every import edge of the 92 scope-A files is classified into exactly one of core / project (with its where-kind) / external / unresolved; the parsed
  import lists equal Lean's own for all 251 tracked files; MockCompletion, ShadowConvergence, FOREvenRoot and Order34Source are found as tracked files in
  adapters/MockThetaAnalytic (so none is "unresolved"). Gate: PASS iff 0 mismatches against `lean --deps` over 251 files AND 0 unclassified edges AND the four names resolve as stated.
  FAIL otherwise (the mismatching files named). Recorded not predicted: class totals, where-kind totals, ambiguity counts.
- **L2.2 Compile sweep (scope A).** Claim: every compile-eligible scope-A file compiles (exit 0, zero error lines, <= 300 s) under Lean 4.27.0-rc1 `-j 1`.
  Gate: PASS iff COMPILED_FAIL = 0 and NOT_ATTEMPTED = 0 among the eligible files. FAIL otherwise: each failure reported with its first error line verbatim and a likely cause
  (missing prerequisite, stale copy, Lean-version or resource difference, genuine error); never described as a refutation of what the file states.
- **L2.3 Static policy scan (scope A, 92 files).** Claim: after comment stripping, the 92 files contain zero `sorry`, `admit`, `unsafe` and zero `axiom`/`constant`/`opaque` declarations
  (the six tokens check_proofs.py rejects). Gate: PASS iff all six are 0 in all 92 files under both strippers A and C (the line-start regex and the word count). FAIL names file:line.
  Recorded: native_decide, decide, partial, implemented_by, ofReduceBool counts per file; file:line of every sorry / axiom / native_decide hit.
- **L2.4 Cross-check and tables.** Claim: every one of the 92 files has exactly one status from {COMPILED_PASS, COMPILED_FAIL, BLOCKED(external import X), BLOCKED(unresolved module X),
  NOT_ATTEMPTED(reason)}, both TSV tables are written, and every theorem name printed by a file's own `#print axioms` appears in the audit of that file with the same axiom set.
  Gate: PASS iff 92 valid status rows AND both tables written AND 0 printed names missing or disagreeing. Recorded: per compiled file the extracted declaration count,
  the `#print axioms` output count, and the olean user-level theorem count.
- **L2.5 Totals.** Claim: the six totals (files in scope, compiled pass, compiled fail, blocked by external import, blocked by unresolved module, not attempted) add up. Gate: PASS iff
  pass + fail + blocked(ext) + blocked(unres) + not attempted = 92 and they equal the counts of the sweep table rows.
- **L2.6 Archive versus tracked.** Claim: the 10 `axiom` and 14 `sorry` found earlier are only in archive members of CRAM-Fluid-Complete.zip; no tracked file has one.
  Gate: PASS iff all 251 tracked files show 0 sorry and 0 axiom declarations under both strippers AND the rescan of S/virtual reproduces exactly 10 axioms and 14 sorry in the
  same 9 members that S/work/lean_files.tsv lists (per-file counts equal) and all 9 are members of CRAM-Fluid-Complete.zip. FAIL states the corrected counts and files.
- **L2.7 Axiom policy over the compiled files (scope A plus the B extension).** Claim: every audited declaration of every COMPILED_PASS unit, and every `#print axioms` result, depends only
  on {propext, Classical.choice, Quot.sound}: no sorryAx, no Lean.ofReduceBool, nothing else. Gate: PASS iff 0 audited declarations with an axiom outside the three.
  FAIL lists unit, declaration and the offending axioms (sorryAx and ofReduceBool flagged by name). A FAIL here is a policy observation about that file, not a statement about the
  mathematics it formalises.
- **L2.8 Instrument validation and controls.** Gate: PASS iff all of O1..O8 and C1..C8 below give the stated outcome.
- **L2.9 Adapters check (brief's assumption "adapters/** need Mathlib").** Claim: all 117 files of adapters/** are blocked by Mathlib. Gate: PASS iff all 117 are BLOCKED(external import Mathlib...).
  Recorded: per file the first external import line (file:line). The compile-eligible ones of B are compiled (extension) and reported with the same fields as scope A.

## 4. Predictions (each can fail; checked against the run, from the static pilot analysis and the register)
- P1 L2.1: unresolved edges in scope A = 0; no import name needs the archive members.
- P2 Static status counts: scope A: 62 compile-eligible, 30 BLOCKED(external import) (all with root Mathlib; 7 files with a direct Mathlib import line, 23 via a chain), 0 unresolved.
  Scope B: 3 eligible (adapters/CRAMMockThetaBridge/BridgeArithmetic.lean, adapters/MockThetaAnalytic/checks/Order34Readout.lean, adapters/MockThetaAnalytic/checks/Order34Query.lean),
  111 BLOCKED by Mathlib (55 with a direct Mathlib import line, 56 via a chain), 3 BLOCKED by external package KElimination (CRAMMockThetaBridge: MockThetaAdapter, BridgeAudit, BridgeSmoke).
  Hence L2.9 is predicted FAIL (6 of 117 are not Mathlib-blocked).
- P3 L2.3: all six repo-policy tokens are 0 in all 92 files; native_decide = 14 hits in exactly one file, evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean
  (lines 142-153 and 156-157); partial = implemented_by = ofReduceBool = 0. (Raw grep before registration found three files naming native_decide: two in comments, which stripping removes.)
- P4 Byte-identical files: 18 scope-A files are byte-identical to an L1 module (13 in c05-literal-crank/prerequisites, 3 in n02-live-crank/prerequisites, LaneLock and ShellExhaustion in
  open-nodes .../formal_universal); 5 same-named files differ from the L1 file (c05-literal-crank CrankParityProduct, CrankParitySectors, CrankParitySummation;
  n02-live-crank/prerequisites/CrankParityProduct; open-nodes .../SquaresStep). Prediction: each of the 18 compiles with 0 errors and 0 warnings and its audited theorem -> axioms map
  equals the L1 receipt's (S/tests/L1/receipt/verification.json) for the same module.
- P5 The 10 Smoke files each compile with exit 0 (formal/universal/README.md lists them as run with `lake env lean`); UniversalCascade.lean compiles with exit 0 (its header says so).
- P6 L2.7: exactly one unit violates the axiom policy, UniversalCascade.lean, with exactly 14 user-level theorems whose axiom set contains Lean.ofReduceBool; all other audited
  declarations of all other compiled units are within the allowed three; no sorryAx anywhere.
- P7 L2.6: tracked files 0 sorry / 0 axiom; archive rescan 10 axioms (Axioms.lean 6, BiotSavart 3, BiotSavartBound 1) and 14 sorry (Compactness 4, DKAM 2, Lemmas 3, Stretching 1, HSquared 2, ThreeStream 2).
- P8 L2.8: the audit tool reproduces all 581 (theorem, axiom set) rows of the L1 receipt; `#print axioms` and `collectAxioms` agree on every printed name.

## 5. Recorded, not predicted
Whether each of the 62 + 3 eligible files compiles other than those in P4, P5 (in particular the 5 variants of P4 and the heavier files); warning counts and kinds; elapsed ms; the
axiom sets of non-L1 files; counts of private declarations, defs and instances in the audit; the agreement between extraction (lean_decls.jsonl) and olean counts; the number of
auto-generated auxiliary constants skipped; whether C and A strippers differ on any real file; any closure conflict.

## 6. Instrument checks and controls (all must behave as stated; outputs printed)
- O1 repo identity: HEAD equals the commit; 251 files; the hash of each working-tree file (git hash-object, no write) equals its index blob.
- O2 L1 provenance: S/lean_build/universal/<M>.lean equals the repo file byte for byte (all 52 formal/universal files); the 16-hex sha prefixes equal S/tests/L1/receipt/modules.txt for the 42 modules; the 43 L1 oleans exist.
- O3 Stripper equality: my re-implementation B equals the repo function A (output text) on all 251 tracked files and all 105 archive members; the C variant differences are listed.
- O4 Import parse equals `lean --deps` on all 251 files (L2.1 gate).
- O5 The audit tool run on the 42 L1 oleans reproduces the 581 rows (name -> axiom set) of the L1 receipt exactly (every receipt name found, equal set).
- O6 For every compiled unit, `#print axioms` outputs equal the audit's `collectAxioms` sets on every printed name.
- O7 No closure conflict (one provider per module name in any stage), or each conflict is between byte-identical files.
- O8 Same bytes, same result: for each of the 18 byte-identical files the compile result and the audit equal the L1 receipt (P4).
- C1 false statement (`by decide` on 2 + 2 = 5): exit != 0 and >= 1 error line.  C2 `sorry`: exit 0, exactly 1 sorry warning, static sorry = 1 (A and C), audit axioms {sorryAx}.
- C3 `native_decide`: exit 0, static native_decide = 1, audit axioms contain Lean.ofReduceBool.  C4 `sorry` only inside line, block, nested block and doc comments: static 0, warnings 0.
- C5 `import` of a missing module: classified unresolved; compile exit != 0 with "unknown module prefix".  C6 copy of a real in-scope file with a false theorem appended: COMPILED_FAIL
  while the unmutated copy compiles.  C7 `axiom bad : False` plus a theorem using it: static axiom declaration = 1; audit flags `bad`.
  C8 a string literal "--" followed by `sorry` on the same line: stripper A counts 0, C counts 1, Lean warns 1 (demonstrates the limit of the repo's stripper; the L2.3 gate uses both).

## 7. DAG nodes (hedges turned into tests; created in result.json)
- L2-d1 Mathlib-dependent files (30 in A with root Mathlib, 111 in B): build Mathlib at rev 3bdc7047b97538f795b725dc0713c28c0f53ed10 (adapters lakefile) and compile them. Gate pass: exit 0 for each, axioms within the three; fail: first error. Status BLOCKED (no Mathlib source or cache host).
- L2-d2 CRAMMockThetaBridge/{MockThetaAdapter, BridgeAudit, BridgeSmoke}: fetch package KElimination (NINE65_v7 @ 64c1c89b191093dc12cf81b87da5fb1a02c46dc1, subDir lean4/CRAMUniversal) and compile. BLOCKED (outside the repo).
- L2-d3 UniversalCascade.lean uses native_decide (Lean.ofReduceBool): re-prove the 14 theorems with kernel-only tactics or declare the trust; rerun L2.7. PENDING (owner decision).
- L2-d4 Variants that differ from L1 (P4, the 5 files): if any fails to compile, diff against the L1 file and find the first changed declaration. Conditional, PENDING.
- L2-d5 Archive members (105 virtual Lean files, 9 with the 10 axioms and 14 sorry): they need Mathlib for most; static scan only here. BLOCKED(Mathlib).
- L2-d6 check_proofs.py audits only lines starting with `theorem`; the audit here also lists private theorems and defs for L1 modules: record how many L1 `private theorem` / `lemma`
  declarations have no axiom query (information; their axioms are in the closure of any public theorem that uses them). PENDING (owner decides whether to extend the gate).

Statuses used: PASS / FAIL (gate named) / BLOCKED(reason) / NOT_RUN(reason) per criterion; DAG nodes PENDING / PASS / FAIL / BLOCKED. A failing compile is never reported as a refutation.
