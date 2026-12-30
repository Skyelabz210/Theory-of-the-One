# PREREG L2b: cross-module resolution of the printed `#print axioms` names, and the axiom sets of the L1 constants that check_proofs.py does not query (written and registered before this run)

Run kind: **offline exact-integer batch (not a CRAM run)**. No Lean process is started. The script only reads files that test L2 produced under
S/tests/L2/ (logs, data.json, out.txt) and the L1 receipt S/tests/L1/receipt/verification.json; it uses integers and string matching only (no floats, no random module,
no modular arithmetic of any kind). Owner's rules apply unchanged (TESTSPEC section 1). Nothing outside S/tests/L2b/ is written.

## 0. Why L2b exists (disclosure)
L2 was registered (sha256 6a77a31e6a302a4071098d9943b7fe03b94d50a153748cb1ed983b3e0db86bde) with the gate L2.4 / O6 "every theorem name printed by a file's own `#print axioms` appears
in the audit of that file with the same axiom set". The L2 run printed 504 `#print axioms` outputs, 73 of them not in the audit of the printing file, 0 with a differing set, so L2.4 and L2.8
are FAIL as registered and are left so. The registered gate compared with the wrong object: my audit walks only the constants of the unit's own module, and audit-style files print theorems
of imported modules. The claim that has to be tested is the corrected one (printed name versus the audit of the module that owns the name). A claim change goes to a new TID, so this is L2b.
Before registering L2b I read L2's out.txt and ran one exploratory, unregistered matching of the 73 names against all audits: it found each of them in at least one other audit with an equal
axiom set (no mismatch, no name found nowhere). I did NOT look at the axiom sets of the L1 constants of section 3, criterion L2b.2. L2b.1 therefore replicates a seen result under a registered gate with
mutant controls; L2b.2 is a first look.

## 1. Inputs (pinned)
- S/tests/L2/out.txt sha256 72c6225ee23c2a788fbf07b8ae4efa5261dfd0cf8c9eaa591f4b5eb637eddc8d; S/tests/L2/work/data.json sha256 8a48263dc248361f3e3b8f387381cd6576ddb8b61e4788752bd8535fe12b41ff.
  The run refuses (exit status 1, prints REFUSED) if either hash differs.
- S/tests/L2/work/logs/<uid>.compile.log (65 files, one per compiled unit; `<uid>` from data.json "units"), <uid>.audit.log (65), l1_<Module>.audit.log (42, one per module of check_proofs.py MODULES).
- S/tests/L1/receipt/verification.json: 581 (qualified theorem name, axiom list) rows in 42 modules.
- Audit line format (written by L2's run.py): `L2AUDIT<TAB>kind<TAB>aux(0/1)<TAB>private(0/1)<TAB>rawName<TAB>userName<TAB>axioms` with axioms a comma list or `-` for skipped auxiliary constants.
- Printed outputs: Lean's `'N' depends on axioms: [a, b]` or `'N' does not depend on any axioms`, parsed with the same pattern as L2 (a list may wrap lines).

## 2. Method (fixed before the run)
- M1 Parse every compile log for printed outputs (name, sorted axiom set) and every audit log for non-auxiliary rows (user name -> sorted axiom set; raw name kept too).
- M2 Classify each printed output (unit u, name n, set s): OWN iff n (user or raw name) is a non-auxiliary row of u's own audit; then it must have the same set (OWN_EQUAL) else OWN_DIFF.
  Otherwise OTHER iff n is the user name of a non-auxiliary row in some other audit among the 65 unit audits and the 42 L1 audits (the owners); OTHER_EQUAL iff every owner's set equals s, else OTHER_DIFF.
  Otherwise NOWHERE. Also count the owners per OTHER name and which kind of module owns it (L2 unit or L1 module).
- M3 The 152-constant set E of L2b.2: for each L1 module M, the non-auxiliary rows of l1_M.audit.log with kind theorem whose user name is not among the receipt names of M. For each, its axiom set; classify as
  private (private flag 1) / auto-generated (last name component in {sizeOf_spec, inj, injEq}) / other, as in L2.
- M4 Mutants (applied to in-memory copies, never to files): K1 remove the first element of the first non-empty printed set; K2 append `_x` to the first printed name; K3 take the first OTHER name and delete every
  audit row with that user name from all audits; K4 add `sorryAx` to the first axiom set in E. The gate function of each criterion is rerun on the mutated data and must FAIL (K1 -> L2b.1 OWN_DIFF or OTHER_DIFF >= 1,
  K2 and K3 -> NOWHERE >= 1, K4 -> L2b.2 outside-the-three >= 1) while the unmutated data gives the registered result.

## 3. Criteria (pass/fail nodes with gates)
- **L2b.1 Printed names against the owning audits.** Claim: each of the printed `#print axioms` outputs in the 65 compile logs names a declaration that is audited (in its own unit or in the unit or L1 module that owns it)
  with exactly the printed axiom set. Gate: PASS iff OWN_DIFF = 0 and OTHER_DIFF = 0 and NOWHERE = 0. FAIL lists each offending (file, name, printed set, audited sets).
- **L2b.2 Axiom sets of the constants outside check_proofs.py's query (L2-d6).** Claim: every one of the user-level theorem constants of the 42 L1 modules that is not among the 581 receipt rows depends only on
  {propext, Classical.choice, Quot.sound}. Gate: PASS iff 0 constants of E with an axiom outside the three. FAIL lists constant, module, offending axioms. Also required: the receipt rows themselves are not re-judged here (L2 O5 did that, 581 of 581).
- **L2b.3 Controls.** Gate: PASS iff K1..K4 each make their gate fail and the unmutated data gives the L2b.1 and L2b.2 results.
- **L2b.4 Reconciliation with L2's printed numbers.** Claim: this analysis reproduces L2's own counts. Gate: PASS iff printed outputs = 504, own-audit hits = 504 - 73, differing = 0 (the numbers on L2's O6 line,
  read from out.txt by pattern) and |E| = 152 with 88 private (the numbers on L2's O5 lines).

## 4. Predictions (each can fail)
- P1 L2b.1: printed 504; OWN_EQUAL 431; OTHER_EQUAL 73 (printed outputs by number of owners: 1 owner 32, 2 owners 26, 3 owners 15); OWN_DIFF = OTHER_DIFF = NOWHERE = 0.
- P2 L2b.2: |E| = 152 (88 private, 40 auto-generated, 24 other); all 152 within the three allowed axioms (PASS).
- P3 L2b.3: all four mutants are caught.
- P4 L2b.4: all four numbers reproduce.

## 5. Recorded, not predicted
The axiom-set histogram of E; the number of E constants with an empty set; which L1 modules and which units own the 73 names; per printing file the counts of OWN and OTHER names; for every OTHER name with
two or more owners, whether the source files of all its owners are byte-identical (sha256 of S/lean_build/universal/<M>.lean for an L1 owner, of the repo file for a unit owner; the file of a unit is the key of data.json "units").

## 6. DAG nodes touched (created or closed in result.json)
- L2-d8 (L2 result.json): closes iff L2b.1 PASS. L2-d6: L2b.2 supplies the axiom sets; the owner still decides whether to extend the check_proofs.py gate.

Statuses used: PASS / FAIL (gate named) / BLOCKED(reason) / NOT_RUN(reason) per criterion.
