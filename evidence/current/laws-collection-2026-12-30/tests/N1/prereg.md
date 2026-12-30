# PREREG N1: Phase 1 of the nine-phase agenda, sequential atom removal (drop one lane at a time) as negative controls

Written before any run of run.py. Date (UTC): 2026-12-30. Owner's source: section 5 "Expanded Nine-Phase Verification and Testing Agenda", Phase 1, of
S/uploads_txt/2b252e83-5th_operator_dec_30.txt (read in full, with sections 1 to 4 for the law names). Register items: U03-fifth-operator:0011, 0094 to 0103, 0002, 0021,
0082, 0090 to 0093; contract items docs-root-01:0016, 0018, 0034 to 0036, 0043, 0055, 0061 to 0066, 0076, 0081 to 0083; core-laws-01:0044, 0046, 0055, 0062, 0063.
Run kind: CRAM run (contract preflight for every configuration used, four controls printed before any data). Some sections are plain residue arithmetic over
S6 (an exact-integer batch inside the CRAM script); each section header in out.txt says which. Python: the venv python with `python -I`; numpy is used only as int64
arrays in N1.2b (exact integer arithmetic, no float dtype), checked there against pure Python. No float, no random module (integer LCG), no Garner, no Fermat inverse
(pow(x, -1, m) is extended Euclid), no stored K, no X += step.
No earlier draft existed: tests/N1/ was empty when this attempt started (the earlier engineer wrote nothing to disk).

## 0. Frame (the owner's rules that govern this test)
The Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030 is closed. Every "drop a lane" below is a NEGATIVE CONTROL: it shows what the lane guards. It is never a candidate basis.
The corrected contract (AGENTS.md reference module, loaded unchanged) governs; mutants are copies written in this test directory (`admit_variant`), never edits.
Statuses are PASS / FAIL / BLOCKED / NOT_RUN for each node's own gate only. A FAIL at one lane, prime, family or window is reported as such, with what holds and
what is not observed in the window, and is never read as a refutation of the law, the program or the basis.
Friction noted before the run (to be repeated in result.json): the test ids T01..T49 (T21, T05, T04, T32, ...) belong to a ledger that is not in this repository
(git grep "T21" finds only a timestamp inside a URL), so the statements themselves are tested.

## 1. Configurations (contract preflight runs for each before its data)
- A  = sisters (260, 365, 584, 819, 242, 1332), no extension lanes: the owner's baseline schedule with the localization sister 1332. d = gcd(M, a): 130, 5, 2, 273, 22, 6.
- A5 = sisters (260, 365, 584, 819, 242): the schedule without 1332 (the localization control).
- B  = A plus the coprime sisters 23, 37, 73 plus extension lanes 17 and 19: used only for the Lane-1 binding tests (d = 1 readings: 30031, 30029, 23, 37, 73, 17, 19).
Source labels: genuine states use source "N1-base", event 0; foreign readings use source "N1-foreign", event 0 (event 1 for the stale-reading splices, see N1.5).

## 2. Windows and generators (all integers, fixed seeds)
LCG: s(n+1) = (6364136223846793005 * s(n) + 1442695040888963407) mod 2^64; value(n) = lo + ((s(n+1) >> 20) mod (hi - lo + 1)).
- W0 = every primary address X in [0, 30030): exhaustive. Used by N1.1 to N1.4 and N1.6 (fault universe 35 x 30,030 = 1,051,050, the same count the source states for T30).
- W1 = 28 fixed values {0, 1, -1, 2, -2, 29, 30029, 30030, 30031, -29, -30029, -30030, -30031, 60060, -60060, 15014, 15015, -15014, -15015, 12345, 54321, 1000000,
  -1000000, 100000000, -100000000, 400000000, -400000000, 450000000} plus 1,172 LCG values (seed 20261230, lo = -400000000, hi = 400000000): 1,200 signed values, all
  below the first star lift (|x| < 4.5 x 10^8; asserted: no state in W1 carries a lifted star).
- WL = {10^9, -10^9, 10^12, -10^12, 10^30, -10^30}: lifted states, recorded only (N1.2d).
- W5 = 20 fixed values {0, 1, -1, 2, 29, 12345, -12345, 30029, 30030, 30031, -30030, 54321, 60060, -60060, 100000, -100000, 1000000, -1000000, 100000000, -100000000}
  plus 280 LCG values (seed 20261231, lo = -100000000, hi = 100000000): 300 values (the Lane-1 window).
- X4 = [-30030, 60060): 90,090 signed values for the sheet-index comparison (N1.4).

## 3. Fault models and mutants (defined once)
E_p = (M/p) * ((M/p)^-1 mod p): the CRT idempotent of lane p (E_p = 1 mod p, 0 mod every other prime of S6; checked exhaustively before use).
- F1(X, p, f), f in 1..p-1: a lane-p-only fault of the shell: g' = (g + f*E_p) mod M, and the lane-p register of the primary tray set to g' mod p (so the primary tray is
  self-consistent and only the sister locks, the defect check or the lifted lock can see it). The other five lane readings and every sister reading are untouched.
  35 fault values per address (1+2+4+6+10+12).
- F2(X, p, f): a register-only fault: lanes[p] shifted by f, g untouched (only the primary-lane gate can see it).
- admit_variant(st; switches): a line-for-line copy of State.admit with switches: bind_source, bind_event, prim_skip (lanes skipped in the primary-lane gate), lock_drop = p
  (the sister lock uses gcd(M/p, a) instead of gcd(M, a): the tray with lane p removed), lock_on, pairwise_on, lifted_on, defect_on. With every switch at its default it must
  return the same outcome string as the module's State.admit on every state of the corpus (node N1.0).
  V0 = module admit (lane present). V1 = lock_drop = p, defect_on = False (isolates the T05 sister-lock gate). V2 = lock_drop = p, defect_on = True (everything else kept).
  V3 = prim_skip = (p,) (the lane-p register gate ignores lane p).
  B1 = source compared only, B2 = event compared only, B3 = no binding comparison (all other gates on).
- diag(st): the set of sisters whose lock fails, evaluated with the module's own expression (s.val - g.val) % gcd(M, s.mod) != 0 for every sister (the module itself stops at the first).

## 4. Nodes (claims as pass/fail nodes, with gates)

N1.0  Harness faithfulness (my implementation against the module as oracle).
  Gate PASS iff admit_variant with default switches returns the module's outcome (admitted, or the same refusal string) on every state of: all of W1 (genuine states, F1 and
  F2 faults, and a +1 off-by-one on each reading), all N1.5 splice instances, and W0 genuine states plus the F1 faults at every address x = 0 mod 11; 0 mismatches. FAIL
  otherwise (then no mutant count below is trusted). Also exhaustive: E_p is 1 mod p and 0 mod every other prime, for the six lanes.

N1.1  T21 universal address collision (source: Phase 1 first bullet; register 0011, 0095). Offline exact-integer section, exhaustive over W0, per p in S6.
  Claim: on S6 minus {p} the 30,030 addresses give exactly 30,030/p distinct tuples (15015, 10010, 6006, 4290, 2730, 2310 for p = 2, 3, 5, 7, 11, 13), every fibre has size p,
  and X = 0 collides with X = 30,030/p.
  Gate PASS iff for all six p: (i) distinct tuples = 30030/p; (ii) the set of fibre sizes = {p}; (iii) tuple(0) = tuple(30030/p) and 30030/p is the least positive x with
  tuple(x) = tuple(0); (iv) an independent count (distinct values of x mod (30030/p)) agrees; and the unbroken six-lane map has 30,030 distinct tuples.
  Recorded, not claimed: the Lane-1 row (dropping the modulus-1 lane leaves 30,030 distinct tuples, fibre size 1), and the total 6 x 30,030 + 30,030 = 210,210 against the
  source's "210,210 checks in T21" (printed side by side).
  Mutants that must fail: (m1) the claim "30,030 distinct tuples after dropping p" is false for all six p; (m2) the 15 two-lane drops {p,q} give 30030/(pq) tuples with fibre
  size pq, so the single-drop gate (count = 30030/p) fails for all 15 pairs.

N1.2  Sister-lock collapse matrix on the schedule {260, 365, 584, 819, 242, 1332} (source: Phase 1 matrix bullets; register 0082, 0093, 0097 to 0102).
  Doc sets (gcd): drop 2 {260, 584, 242, 1332}; drop 3 {819, 1332}; drop 5 {260, 365}; drop 7 {819}; drop 11 {242}; drop 13 {260, 819}.
 N1.2a  By gcd: {a in schedule : p | gcd(M, a)} equals the doc set for all six p. Recorded with it: d, the reduced lock modulus d/p after dropping p, which locks become vacuous
        (d = p: sister 365 for p = 5, sister 584 for p = 2), and the table of pairwise sister gcds (the mod 9 of the source is the pair (819, 1332), gcd 9, not a primary lock).
        Mutants: three wrong tables (swap 819 and 242 in the lane-7 set; add 365 to the lane-2 set; drop 1332 from the lane-3 set) must compare unequal to the gcd result.
 N1.2b  Full-period exhaustive lock arithmetic (offline section, numpy int64): for each sister a, every X in [0, lcm(M, a)) (every authentic primary/sister pair exactly once;
        periods 60060, 2192190, 8768760, 90090, 330330, 6666660, total 18,108,090), for each p and each f in 1..p-1 (35 faults): the lock (s - r_f) mod gcd(M, a) with
        r_f = (X mod M + f*E_p) mod M detects the fault at ALL X iff p | gcd(M, a) and at NO X otherwise (no partial cell); the lock with lane p ignored (gcd(M/p, a)) detects at
        no X for any (a, p, f). Evaluations: 35 x 18,108,090 = 633,783,150 per lock variant.
        Gate PASS iff there is no partial cell, the support equals the gcd sets, the lane-ignored variant detects 0 in every cell, and a pure-Python recomputation for sisters
        260 and 819 (all 35 faults) equals the numpy counts exactly.
 N1.2c  Contract level, lane present (CRAM section, configuration A). Exhaustive window W0 (1,051,050 F1 faults) and window W1 (42,000 F1 faults):
        Gate PASS iff the module's State.admit refuses every F1 fault (0 admitted) with a message beginning "gate 4 (T05): sister " (the sister-lock gate), the sister it names is
        the first failing sister in the configured order (260 for p = 2, 5, 13; 819 for p = 3, 7; 242 for p = 11), and diag(st) equals the doc set for the fault's lane in
        every instance; the genuine states of W0 and W1 are all admitted (control).
 N1.2d  Mutant admissions, lane removed from the admission (CRAM section, configuration A):
        Gate PASS iff (V1, lane-p lock ignored, defect gate off) admits every F1 fault of W0 and of W1 (admitted = N of N for each p), while V0 refuses the same N of N;
        and (V3, lane-p register gate ignored) admits every F2 fault of W1 (N of N) while V0 refuses the same N of N with a message beginning "gate 4 (T05): lane ".
        Recorded with a prediction, not part of the gate: V2 (lane-p lock ignored, defect gate kept) admits 0 of N, every refusal being gate 4 (T03f) (the defect gate is
        lane-agnostic: the fault is still caught, by the gate that does not depend on lane p). Recorded, not predicted: V1 on the lifted window WL (which gate refuses).
        Mutants that must fail (the comparison itself): each wrong table of N1.2a (3 of 3 unequal).

N1.3  Root orders dropped (source: Phase 1 matrix bullets; register 0097 to 0102). Offline exact-integer section, exhaustive over W0.
  Claim: for n in {6, 10, 14, 22, 26} (= 2p) x mod n is readable from the remaining lanes iff the dropped lane q does not divide n: drop 2 loses all five; drop 3 loses {6};
  drop 5 {10}; drop 7 {14}; drop 11 {22}; drop 13 {26}; drop 1 loses none.
  Gate PASS iff, for the dropped lane q in S6 and the five n: (i) x mod n is constant on every fibre of the remaining-lane tuple exactly when q does not divide n (so the lost
  sets equal the doc sets), and for the Lane-1 row (the modulus-1 lane carries no phase) all five n stay readable; (ii) where readable, the closed-form two-lane decoder
  (a_p + p*((a_2 - a_p) mod 2)) built from the remaining lanes equals x mod n for all 30,030 x (0 errors); (iii) where lost, the witnesses x = 0 and x = 30030/q (same tuple)
  have different x mod n; (iv) the decoder with the missing lane stuck at 0 is wrong at exactly 30030*(q-1)/q addresses for every lost cell (15015 for q = 2, 20020 for q = 3,
  24024 for q = 5, 25740 for q = 7, 27300 for q = 11, 27720 for q = 13); (v) the same fibre-constancy rule "readable iff q does not divide n" holds for all 64 divisors n of
  30030 and the six lanes of S6 (384 cells, 0 mismatches), and the Lane-1 row is readable for all 64 (64 cells).
  Mutants that must fail: three wrong loss tables (drop 3 loses {6, 10}; drop 13 loses {6}; drop 2 loses four) unequal to the computed ones.

N1.4  Lane 11 and the 2,730 x 11 foliation (source: Phase 1 Lane 11 bullet; register 0021, 0101, 0020; contract rules 0018, 0076). CRAM section, configuration A.
  Gate PASS iff: (a) x -> (x mod 2730, x mod 11) is a bijection of [0, 30030) onto Z/2730 x Z/11 (30,030 distinct pairs, all 30,030 cells hit); (b) on X4 (90,090 signed
  values) the module's State.sheet11() (through State.ingest), the literal formula 6*((x mod 11) - (x mod 2730)) mod 11, and the independent formula (x mod 30030) // 2730 agree
  everywhere, and 2730*6 = 1 mod 11; (c) with lane 11 removed exactly 2,730 distinct tuples remain, every fibre has size 11 and contains all eleven sheet indices 0..10 (2,730
  of 2,730 fibres), so the sheet index is not a function of the remaining lanes; (d) the contract's own coverage gate, given the schedule A without sister 242 (the only
  sister that guards lane 11), raises ContractViolation naming the missing prime 11.
  Recorded, not predicted: what State.admit does when lanes[11] is absent (the module indexes lanes[p]; the observed exception type is printed).
  Mutants that must fail: the same formula with constant 2 and with constant 5 disagrees with the module at some x (counts printed).

N1.5  Lane 1: the SameSource / event (time) binding, gate O8 (source: Phase 1 Lane 1 bullet; register 0096, 0002; contract 0043, 0055, 0061, 0083). CRAM section,
  configuration B, window W5. Splice kinds (every spliced reading is taken from a second state; "value-identical" means the spliced reading equals the genuine one):
  S-A: coprime reading c in {30031, 30029, 23, 37, 73, 17, 19} replaced by the reading of a foreign-source state X' = X + c*k, k in {1, 2, 3, -1, -2} (reading X' mod c equals
       the genuine one): 7 x 300 x 5 = 10,500, value-identical, foreign source, same event.
  S-C: the whole primary tray (g and the six lanes) replaced by that of the foreign source at X + M*t, t in {1, 2, 3, -1, -2} (X + M is "30,030 into a 0 event": the same
       residues): 300 x 5 = 1,500, value-identical.
  S-D: stale reading: base state stepped by v = c (all trays move by the same map, event 1), then the event-0 reading of coprime c spliced back in (the reading is unchanged mod c):
       7 x 300 = 2,100, value-identical, same source, other event.
  S-E: both: the foreign reading of S-A spliced into the S-D stepped state: 10,500, value-identical, other source and other event.
  S-B: coprime reading c replaced by the foreign reading of X'' = X + M*t (for X = 0, t = 1 this is a foreign 30,030 into a 0 event): 10,500, value DIFFERENT (c does not divide M*t).
  Total 35,100 instances. Admission variants: V0 (module), B1 (source only), B2 (event only), B3 (no binding).
 N1.5a  Gate PASS iff for S-A, S-C, S-D and S-E: V0 refuses N of N with the message "gate 4 (O8)" (0 admitted) and B3 admits N of N (value-based gates see nothing).
 N1.5b  Gate PASS iff the half-binding pattern holds in counts: B1 refuses S-A, S-C, S-E (N of N) and admits S-D (N of N); B2 refuses S-D and S-E (N of N) and admits S-A and S-C (N of N).
 N1.5c  Gate PASS iff for S-B: V0 refuses N of N at "gate 4 (O8)" and B3 (binding removed) admits 0 of N (every instance is still refused, by a value-based gate). Recorded, not
        predicted: the split of those B3 refusals between gate 4 (T05) pairwise locks and gate 4 (T03f) defect check, per reading c. The report states plainly whether the defect
        check (with the pairwise lock) alone already catches the foreign-value splice (prediction: yes), so that the binding is needed only where the value is identical.
  Mutants that must fail: B3 on S-A/S-C/S-D/S-E (admits, which is what a missing guard lets through); B1 on S-D and B2 on S-A (the half-binding admits).

N1.6  Localization control, omit 1332, keep S6 (source: Phase 1 last bullet; register 0103, 0093). CRAM section, configurations A and A5, window W0 (1,051,050 F1 faults each).
  Gate PASS iff: (a) with 1332 (A) the six failing-sister signatures are exactly the doc sets and pairwise distinct (15 of 15 pairs distinct); (b) without 1332 (A5) the signatures are
  lane 2 {260, 584, 242}, lane 3 {819}, lane 5 {260, 365}, lane 7 {819}, lane 11 {242}, lane 13 {260, 819}: lanes 3 and 7 are the only coinciding pair (1 of 15), the other
  14 pairs are distinct, and every lane has a non-empty signature (detectable) in both schedules; (c) on contract states the observed failing set (diag) equals the gcd signature in
  every instance, for A and for A5, and every F1 fault is refused by the module (T05); for lanes 3 and 7 on A5, all 240,240 instances observe exactly {819}; (d) both schedules are
  valid configurations (coverage holds), and the genuine states are admitted.
  Recorded, not predicted: the module's refusal text for lanes 2, 5, 13 is the same string ("sister 260 out of lock mod 130") and for lanes 3, 7 the same string ("sister 819 out of
  lock mod 273") in A and in A5, because State.admit stops at the first failing sister: separation needs the full failing set (diag), not the first message. The omit-one-sister
  table (for each sister of A, whether the coverage gate still passes and which lane pairs then coincide).
  Mutants that must fail: the claim "lanes 3 and 7 are separable without 1332" (false in A5), the claim "lanes 3 and 7 are not separable with 1332" (false in A).

N1.7  Claims that cannot be tested here (recorded as BLOCKED with the reason; not dropped): "removes the rho(B_5) = 3 DKAM subcriticality floor" (lane 3), "removes the first
  Ramanujan congruence lane" (lane 5; the Ramanujan test is P2), "removes the central bridge lane" (lane 7; an owner's role label), "opens the weight-12 cusp seal dim S_12 = 1"
  (lane 13; test P3). run.py performs the repository search the brief asks for (read only: git grep -il dkam, and a read-only scan of the one archive it finds with zipfile)
  and prints what it finds. Status: BLOCKED(reason) with one DAG node per claim. Not a prediction but what the design-time search (before registration) already showed: exactly one
  tracked file mentions DKAM, evidence/current/cram-research-cycle/cram-fluid-loop/session-bundle/CRAM-Fluid-Complete.zip (Navier-Stokes Lean material; DKAM there is a subcriticality
  statement deg S = 2 < rho, with rho a Biot-Savart exponent equal to 3 in one development and min{7,11,13} = 7 in another), and neither defines rho on the lane set {3,5,7,11,13}.
  run.py repeats the search so that out.txt carries it. A definitional reading (rho(S) = min S, HYPOTHESIS) is printed as arithmetic only, never as a test of the claim.

## 5. What is recorded and not predicted
Per-lane counts for every sweep; the first sister the contract names per lane; the gate split of B3 refusals in S-B; the lifted-window WL outcomes of V1; the exception type when a primary
lane is absent from State; the omit-one-sister table; timing. Counts that match a number the source states are printed side by side with it (30,030/p tuples; 210,210; 1,051,050).
Any node that does not pass is reported with the first failing instance, what holds, what is not observed in the window, and the next test. Nothing here is a claim that the
basis can be changed: the dropped-lane states are negative controls only.

## 6. Planned DAG nodes (hedges turned into tests; they go to result.json)
D1 DKAM floor (lane 3) BLOCKED until rho is defined on lane sets; D2 first Ramanujan lane (lane 5) pending test P2; D3 central bridge (lane 7) pending P7; D4 cusp seal (lane 13)
pending P3; D5 sister redundancy of the lost root orders (does a covering sister restore them through transduction); D6 pairwise sister locks that outlive a dropped primary lane
(the 819-1332 lock mod 9); D7 lifted-state behaviour of the lane-ignored lock; D8 the module's own header calls Lane 1 = event tag "Claude's reading": owner confirmation.
