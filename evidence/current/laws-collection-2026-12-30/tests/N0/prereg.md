# PREREG N0: Baseline control, the unbroken Safe Basis graph (nine-phase agenda, section 5, "Baseline Control")

Test id: N0. Run kind: **CRAM run**. The script loads S6 and the sister schedules through the contract module (S/tests/cram_preflight.py, which loads
/home/user/Theory-of-the-One/AGENTS.md unchanged) and prints the setup and the four controls (T05, T08b, O8, T03f) before any data, once for each of the two
schedules. Parts that are pure arithmetic over residues (address tuples, gcd tables, lcm, set algebra, the toy-ring count of N0.6f) are exact-integer checks
inside the same script and are labelled "offline exact-integer" in out.txt. Mutants are in-memory copies or subclasses made by the script (a guard of the
contract text replaced by `if False:` in a private copy, or a Config subclass that skips a gate); nothing in the repository or in the contract is edited.
Exactness: Python integers only; no floats; no pseudo-random numbers at all (every window is a range() with a fixed stride, so there is no seed); the only
inverses are pow(a, -1, m) (extended Euclid); no Fermat inverse; no Garner / mixed radix / DynCRT; no stored K or epoch; no `X += step` accumulation on any tray
(oracle integers are closed forms x + i*v, named as verification values). K is only ever read through State.K_signed() / boundary_X() at a declared read.

## 0. Provenance of this file, and what was piloted before registration

This file replaces an unregistered draft of an earlier engineer (stopped by a usage limit; kept unchanged in _pilot/prereg_DRAFT_earlier_attempt.md, sha256
8be7c1128c91b8a5449422858c29c3e8908c4f2c7a6a29a8adcd00324d1da610). The finishing engineer re-derived the numbers of the draft by independent small pilots
(scripts _pilot/pilot*.py in this directory; they are not part of the test) before registering. What the pilots touched, stated so that the record is honest:
 - Values of the source's own claims (N0.1 to N0.4: the 30,030 tuples, the six signature sets, the 1,051,050 faults, R = 9,636, L = 289,369,080, the coverage
   names) were fixed by the source and by arithmetic; the pilots only confirmed that the contract module reproduces them on small windows (none was altered).
 - Predicted counts of MY OWN additions (the lock-modulus rule Lambda, the gate classes of N0.2b, N0.5 to N0.7, the guard-off table of N0.2c, the missing-guard
   behaviour of N0.4e/f) were checked on small windows (a 100-state window, a 20-state window, 1/7 of the addresses). They are model predictions that the
   pilot confirmed to be well posed; the full windows below were NOT run before registration.
 - Corrected on the way: the draft said the agenda text of section 5 has no register item of its own. It has: U03-fifth-operator:0089 to 0093 (rule and Baseline
   nodes), 0111 to 0113 (Test 3B), 0115 to 0119 (Phase 4), see section 1.
 - Corrected on the way: the draft's first-lift edge arithmetic was not used; the edge of the first lift is 15015 * 30030 = 450,900,450 (M*M/2), not 450,915,450.
 - Found while piloting: the toy count "26,040" of T03f is in the repository (evidence/current/compendium-audit/claims.json, claim A23: (M=30, A=31,
   a in {4,6,10,12}), 26,040 = 930 * (3+5+9+11)); it is therefore testable here (N0.6f) instead of BLOCKED.

## 1. Source statement and register items

Doc /tmp/claude-0/s/331309591101/scratchpad/uploads_txt/2b252e83-5th_operator_dec_30.txt, lines 319-325 ("Baseline Control"), quoted without TeX:
"Establish the passing baseline against config = (S6, Lane 1, A_ADJ = 30,031) paired with the full-coverage composite schedule {260, 365, 584, 819, 242}
plus 1332 for fault localization. All 30,030 primary addresses must map 1-to-1 onto distinct six-tuples (T21), all four state admission gates
(O8, T05, T03f, T08) must pass with zero violations, and single-lane fault signatures across {2, 3, 5, 7, 11, 13} must be pairwise distinct
({260, 584, 242, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819})."
Supporting statements of the same doc: lines 41-44 (T21: 210,210 checks; 15,015 / 10,010 / 6,006 / 4,290 / 2,730 / 2,310), 89-93 (schedule and Coverage Gate),
129-131 (R = lcm_i(A_i / gcd(M, A_i))), 307-309 (defect D_a, T03f 26,040 mutants), 374-376 (R = 9,636, L = 289,369,080, pairwise locks), 381-387 (Phase 4 text that
lists the controls differently), 239-242 (T30: 750,750 of 1,051,050 faults missed by A = 11).
Register items (all verified to exist in S/register/records.jsonl): the Baseline and Test 3B / Phase 4 nodes U03-fifth-operator:0089 0090 0091 0092 0093 0111 0112
0113 0115 0116 0117 0118 0119; the statements U03-fifth-operator:0001 0002 0010 0011 0025 0026 0034 0067 0082 0083 0087; U05-fifth2-offbyone:0013 0055 0056 0064;
the contract items docs-root-01:0032 0035 0043 0050 0051 0052 0061 0067 0068 0079 0081 0082 0083 0084.
The ledger T01..T49 that the source cites is not in the repository (`git grep -w` at 4f1ea6198712233ea602472cf4925887bbb9adc7 finds 0 files for T21, T07s, T06i, T30;
the names T05, T08b, T03f, O8 occur in 92, 77, 99 and 94 files, as names of the contract's controls and of their replay receipts, and T03f also names claim A23 of
evidence/current/compendium-audit/claims.json); this is carried once as FRICTION F1 and the statements themselves are tested.

## 2. Definitions used by every node

S6 = (2, 3, 5, 7, 11, 13), M = 30030, A_ADJ = 30031 = 59 x 509, A_LOW = 30029 (prime); both are coprime to M (d = 1, they guard no lane; the contract carries both).
SIX = (260, 365, 584, 819, 242, 1332), FIVE = (260, 365, 584, 819, 242), in this order. d_A = gcd(M, A); a_A = A / d_A.
Guard rule (contract sections 3 and 4): sister A guards lane p iff p divides d_A. Lock rule (the contract's): a sister reading s fails against a shell reading g iff
(s - g) mod d_A != 0.
Stated signatures (SIX): lane 2 -> {260, 584, 242, 1332}; 3 -> {819, 1332}; 5 -> {260, 365}; 7 -> {819}; 11 -> {242}; 13 -> {260, 819}. Stated signatures for FIVE
are these with 1332 removed (the doc's localization control).
Fault model (the brief's): for a written address x in [0, M), a lane p in S6 and a fault value u in 1..p-1, the faulted shell reading is g' = (x + e_p * u) mod M with
e_p = (M/p) * ((M/p)^-1 mod p) (extended Euclid), so g' = x + u (mod p) and g' = x (mod q) for every other q in S6 (the change is confined to lane p). The brief's
form g + (M/p) * w (w in 1..p-1) gives the same set of faulted shell values (w = (M/p)^-1 u mod p); that equality of sets is checked exactly in N0.3b. Sister readings are
the genuine s_A = x mod A. Number of faults = 30030 * (1+2+4+6+10+12) = 1,051,050 per schedule; per lane 30030, 60060, 120120, 180180, 300300, 360360.
Lock-visible modulus of a sister in a schedule: Lambda_A = lcm(d_A, gcd(A, B) for every other sister B, gcd(A, 30029), and gcd(A, P_t - 1) for the lifted reading P_t - 1
when the state is lifted) (the contract's primary lock and its pairwise locks). Prediction rule for a sister reading that is wrong by delta (mod A) while every other tray is
genuine: refused at gate (T05) iff Lambda_A does not divide delta; refused at gate (T03f) iff Lambda_A divides delta and A does not; admitted iff A divides delta (the reading is
then not wrong). Lambda (non-lifted) for SIX = (260, 365, 292, 819, 22, 36) in schedule order; for FIVE = (260, 365, 292, 273, 22).
"Gate of a refusal" = the tag in the ContractViolation message: "(O8)", "(T05)" or "(T03f)".

## 3. Nodes

### N0.1  T21 baseline: the 30,030 addresses map one-to-one onto distinct six-tuples  (offline exact-integer parts of the CRAM run; the contract's own tuple check is printed by the preflight)
Window: every x in [0, 30030); Lane 1 arithmetic on x in [-30030, 30030). Register: U03-fifth-operator:0091 0095 0011 0001 0002, U05-fifth2-offbyone:0013.
PASS iff all hold:
 (a) number of distinct six-tuples (x mod 2, x mod 3, x mod 5, x mod 7, x mod 11, x mod 13) = 30030, and the set of tuples equals the product set
     Z/2 x Z/3 x Z/5 x Z/7 x Z/11 x Z/13 (itertools.product, 30030 elements);
 (b) second formula (independent of (a)): for each of the 63 non-empty lane subsets T every residue pattern over T occurs exactly 30030 / prod(T) times and there are prod(T) patterns;
     the number of (subset, pattern) pairs checked = prod(1 + p) - 1 = 96767;
 (c) Lane 1: with the coordinate x mod 1 prepended the number of distinct tuples is still 30030; x mod 1 = 0 and x // 1 = x for all 60060 x in [-30030, 30030); on that window every
     six-tuple occurs exactly twice (60060 = 2 * 30030);
 (d) mutants that must FAIL the distinctness gate (negative controls showing what each lane guards; never a basis): drop lane p for each p in S6: distinct tuples =
     30030 / p = 15015, 10010, 6006, 4290, 2730, 2310 for p = 2, 3, 5, 7, 11, 13; every fibre has exactly p members; x = 0 and x = 30030 / p lie in one fibre; the gate
     "distinct == 30030" returns FAIL for 6 of 6 mutants (and PASS for the unmutated six-tuple).
Recorded, not a claim: 210,210 = 7 * 30,030 = seven passes (the six prime drops of Phase 1 and the drop of Lane 1, which collapses nothing because x mod 1 = 0), 180,180 = 6 * 30,030 for
the prime passes; the run performs the seven passes and prints 210,210 evaluations. This reproduces the number the source states (U03-fifth-operator:0011 notes 180,180 versus 210,210);
it is a computed reconciliation, not a statement of what the ledger run T21 enumerated (DAG H1, H2).

### N0.2  The four mandatory controls pass with zero violations, for SIX and for FIVE; the controls can fail  (CRAM run)
Window: the contract's own: T05 and T08b on x = 12345 (event 0, source "ctl"), O8 against foreign x = 54321, T03f over x in range(-100000, 100000, 97) (2062 states) plus
s * 10^n for n = 9, 12, ..., 57 and s = +1, -1 (34 states, all past the first lift), 2096 states in all; oracle for transduction and boundary read over range(-15000, 15000, 7) and
range(-M(M+1), M(M+1), 2M(M+1)//2000). Register: U03-fifth-operator:0115 0116 0117 0118, docs-root-01:0079 0081 0082 0083 0084, U05-fifth2-offbyone:0064.
PASS iff all hold:
 (a) cram_preflight.preflight returns (no raise) for SIX and for FIVE; the report holds all four of T05, T08b, O8, T03f; the T03f entry is "a/b" with a = b > 0 (predicted 4294/4294 for both:
     2062 plain states * 2 mutants (30031, 30029; no coprime sister, no extension lane) + 34 lifted states * 5 mutants (30031, 30029, P, P+1, P-1) = 4124 + 170);
 (b) tight-tag accounting of the contract's T03f window (the contract itself accepts either gate with the loose tag "gate 4 (T0"; register item docs-root-01:0084 suggests counting per class),
     for both schedules: +1 on the 30029 reading is refused at (T03f) for 2096 of 2096 states; +1 on the 30031 reading is refused at (T03f) for 2062 and at (T05) (the lifted-shell lock) for 34;
     +1 on the lifted shell reading P is refused at (T05) for 34 of 34; +1 on the (P+1) reading at (T03f) for 34 of 34; +1 on the (P-1) reading at (T03f) for 34 of 34; no mutant of any class is admitted;
 (c) guard sensitivity (the controls can fail): in-memory copies of the contract with guards turned off (each replaced snippet occurs exactly once in the source; checked by count), for SIX and FIVE:
     (c1) binding guard off => run_controls raises "control O8 failed"; (c2) the three lock guards off together (primary lock, pairwise lock, lifted-shell lock) => run_controls raises
     "control T05 failed: mismatched sister admitted"; (c3) defect guard off => run_controls raises "control T03f failed: 4226 of 4294 mutants admitted" (the 68 still caught are the lifted-shell
     lock cases); (c4) with the three locks off, the T08b mutant (a stale sister after a +1 step, event unchanged) over x in range(0, 30030, 97) (310 states) and every sister is refused at (T03f) and at
     (T05) for none (1860 of 1860 for SIX, 1550 of 1550 for FIVE), so the T08b control, which demands (T05), would fail on such a copy. All of c1 to c4 must be observed.
Recorded (pilot-observed single-guard table, not a gate): with one guard off alone, run_controls still passes all four controls when the primary lock alone, the pairwise lock alone or the lane-versus-shell
consistency check alone is off (the primary and pairwise locks cover each other for the T05 control; no control exercises the lane-versus-shell check, see N0.6e); with the lifted-shell lock alone off
run_controls raises "control T03f failed: 34 of 4294 mutants admitted"; the full table is printed.

### N0.3  Single-lane fault signatures are the stated sets and pairwise distinct (SIX); two ways plus the contract  (CRAM run for part c)
Window: all 30030 addresses x every u in 1..p-1 x every p in S6 = 1,051,050 faults (the number the source gives for T30), per schedule (SIX and FIVE); no sampling, no shard. Part f: x in range(0, 30030, 101)
(298 addresses) x all 15 lane pairs x all (u, w) = 462 * 298 = 137,676 double faults. Register: U03-fifth-operator:0093 0103 0082 0067 0025 0026 0113.
PASS iff all hold (for SIX unless stated):
 (a) gcd route: for each lane p the sisters with p | gcd(M, A) equal the stated set; a second route (A mod p = 0) gives the same sets; the six sets are pairwise distinct (15 pairs);
 (b) injection route with the contract's lock rule: for every fault the confinement check holds (lane p content changed by exactly u, every other lane unchanged) and the failing set equals the stated set;
     per-lane fault counts 30030, 60060, 120120, 180180, 300300, 360360; exactly one distinct failing set per lane; for each lane the set of faulted shell values {e_p u mod M} equals {(M/p) w mod M};
 (c) contract route: for every fault, State.admit() on the state that carries the faulted shell reading and the lane-p reading (both consistent with each other, all else genuine) raises at gate (T05) with the
     message "sister A out of lock mod d", A being the first sister in schedule order guarded by p: lane 2 -> 260 mod 130; 3 -> 819 mod 273; 5 -> 260 mod 130; 7 -> 819 mod 273; 11 -> 242 mod 22;
     13 -> 260 mod 130, for 1,051,050 of 1,051,050 faults;
 (d) no-fault control (u = 0): empty failing set at 30030 of 30030 addresses, and State.admit() returns for 30030 of 30030 states;
 (e) decoder: the lane whose stated signature equals the observed failing set is unique and correct for 1,051,050 of 1,051,050 faults;
 (f) double-lane faults (window above, injection route): the failing set equals the union of the two single-lane signatures for 137,676 of 137,676 (the lock rule gives it by set algebra: a prime r | d_A
     fails iff r is one of the two faulted lanes); recorded: which of the 15 unions equal a single-lane signature and which coincide with another pair's union (H6).
Mutants and controls that must FAIL or differ:
 - three mutated stated tables (lane 3 and lane 7 sets swapped; 1332 added to lane 13; 819 added to lane 11) match 0 faults of each altered lane and all faults of the unaltered lanes;
 - FIVE (the schedule without 1332, the "localization control"): the stated sets are SIX's with 1332 removed; the gcd route and the injection route agree with them for 1,051,050 faults; lanes 3 and 7 both give {819},
   so the pairwise-distinct gate FAILS for exactly one pair (3, 7); the decoder is ambiguous for 240240 of 1,051,050 faults (lane 3: 60060, lane 7: 180180); the other four lanes (810,810 faults) decode
   uniquely; the first-refusal names of (c) are the same as for SIX for 1,051,050 of 1,051,050 faults;
 - calibration of the fault model against the source's own count: a single check sister A = 11 under the same lock rule detects 300300 faults (lane 11 only) and misses 750750 of 1,051,050; the source states
   "750,750/1,051,050 single-lane faults missed by A = 11" (T30). Both numbers are printed.

### N0.4  Coverage gate and capacity; mutants; what a missing guard lets through  (CRAM run for the contract Config calls)
Window: SIX and FIVE; all 64 subsets of SIX; faults as in N0.3. Register: U03-fifth-operator:0025 0026 0034 0111 0112 0119, U05-fifth2-offbyone:0055 0056, docs-root-01:0032 0050 0051 0052.
PASS iff all hold:
 (a) the contract Config accepts SIX and FIVE; the independent union of primes of gcd(M, A) = {2, 3, 5, 7, 11, 13}; lanes 2 and 11 are in it; the unique guards (lane 11: only 242; lane 7: only 819) are printed;
 (b) R(FIVE) = lcm(A / d_A) = 9636 by math.lcm and by an independent prime-exponent method; L = M * R = 289369080; the least positive multiple of M at which every reading of FIVE returns to 0 (brute force over
     t = 1, 2, ...) is 289369080 = lcm(M, 260, 365, 584, 819, 242); recorded for SIX: R = 356532, L = 10706655960 (same two methods and brute force);
 (c) two different R: Config.R of the contract also includes A_ADJ and A_LOW; Config.R(FIVE) = 9636 * 30031 * 30029 = 8689753462764 (30031 = 59 x 509, 30029 prime, pairwise coprime to each other and to 9636), and
     Config.R(SIX) = 356532 * 30031 * 30029 = 321520878122268; both numbers are printed next to the source's R;
 (d) mutants that must FAIL at Config (gate 3 coverage): FIVE without 242 names [11]; FIVE without 819 names [3, 7]; SIX without 242 names [11]; SIX without 819 names [7] (1332 guards lane 3; the brief's
     "{3, 7}" holds for FIVE); swap of one sister by the least larger integer coprime to M (a modulus that guards no lane: 260 -> 263, 365 -> 367, 584 -> 587, 819 -> 821, 242 -> 251, 1332 -> 1333): 242 -> 251 names [11];
     819 -> 821 names [3, 7] in FIVE and [7] in SIX; the swaps of 260, 365, 584 (and 1332 in SIX) keep coverage; all 64 subsets of SIX: the contract result equals the independent oracle for 64 of 64; exactly 12 of 64
     pass (those containing 242 and 819 and at least one of 260, 365); the message "lane not hooked" occurs 0 times;
 (e) what the missing guard lets through (MUTANT: a subclass of Config that skips the coverage gate, used for negative controls only): over all 1,051,050 faults for each of FIVE minus 242, FIVE minus 819, SIX minus 819:
     faults on a lane that no remaining sister guards are refused at the lock gate (T05) for 0 of them (lane 11: 0 of 300300; lanes 3 and 7: 0 of 240240; lane 7: 0 of 180180); every fault on a guarded lane is refused at
     (T05) (750750, 810810, 870870 respectively); the end-to-end admission refuses the unguarded-lane faults at gate (T03f) for all of them (300300, 240240, 180180), predicted from the defect on the 30029 reading, which
     equals -2 * (kappa' - j) mod 30029 with 0 < |kappa' - j| < 30030 and kappa' - j = +-30029 impossible;
 (f) expected-admitted control (MUTANT: a private copy of the contract with the defect guard off, plus the coverage-skipping Config): for the same three schedules, faults on the unguarded lanes are ADMITTED for all of them
     (300300, 240240, 180180 of the same counts) while faults on guarded lanes are refused at (T05) for all of them; and with the defect guard off on the complete schedules SIX and FIVE, the lock gate alone refuses
     1,051,050 of 1,051,050 faults at (T05).
Recorded: pairwise gcd table of SIX, Lambda per sister, leave-one-out R and L, the guard count per lane.

### N0.5  Zero violations on clean states and under the Update Law (T08)  (CRAM run)
Window: every x in [0, 30030) for SIX and for FIVE; the signed list {c * (M(M+1) // 8) + r : c in -24..24, r in -1, 0, 1, 12345} plus s * 10^n for n in 12, 21, 30, 45, 57, s = +1, -1 (206 states, crossing the first lift);
the edge window of the first lift: x in range(pos - 10, pos + 11) for pos in (15015 * M, -15014 * M, -15015 * M) (63 states: the plain/lifted boundary of the positive and negative sides, 450,900,450 and -450,870,420);
steps v in (1, -1, 2, 30030, 30031, -30030, 450915465, 901830930, 10^12) for SIX (270270 steps over all addresses) and v in (1, 30030, 901830930) for FIVE (90090 steps); steps v in (1, -1, 30030, -30030) from each edge state (252 steps per schedule);
four chains of 500 steps (v = 1, -7, 30030, 450915465, started at x = 12345, event = step index, oracle x + i*v in closed form) per schedule. Register: U03-fifth-operator:0092 0083, docs-root-01:0068.
PASS iff: State.ingest (which calls admit) raises for 0 of 30030 clean addresses per schedule (0 of 60060 over both), for 0 of 206 signed states and for 0 of 63 edge states per schedule; boundary_X() = x and K_signed() = 0 on every address of [0, 30030);
boundary_X() = x on the signed and edge states; every step_add is admitted and boundary_X() = x + v (oracle) for 270270 of 270270 address steps (SIX) and 90090 of 90090 (FIVE), 360360 in all, and for 252 of 252 edge steps per schedule; every chain step is admitted with
boundary_X equal to the oracle value for 2000 of 2000 steps per schedule; the plain/lifted boundary falls where predicted (x = 450,900,449 plain and 450,900,450 lifted; x = -450,870,420 plain and -450,870,421 lifted).
Canary (the sweep can fail): for the 30 addresses x = 0 (mod 1001) a copy with sister 260 wrong by +1 is refused at (T05) for 30 of 30, per schedule.

### N0.6  The doc's literal control forms, tray by tray, including the cases that must be admitted  (CRAM run, plus an offline exact-integer toy count in f)
Register: U03-fifth-operator:0116 0117 0118 0087, U05-fifth2-offbyone:0064, docs-root-01:0081 0082 0083 0084.
 (a) T05 sweep: states range(-60000, 60000, 1201) (100 states) and the 12 lifted states s * 10^n (n = 9, 12, 21, 30, 45, 57; s = +-1); every sister A, every delta in 1..A-1 added to its reading. PASS iff 0 admitted and every refusal
     matches the Lambda rule (T05 iff Lambda does not divide delta, else T03f; on lifted states Lambda also contains gcd(A, P_t - 1)): non-lifted SIX: T05 354900, T03f 4700 (total 359600); FIVE: T05 225200, T03f 1300 (total 226500);
     lifted SIX: T05 42588, T03f 564 (43152); FIVE: T05 27024, T03f 156 (27180);
 (b) T08b sweep: states range(-60000, 60000, 6007) (20 states); every sister A, every step v in 1..A applied to all trays by step_add except that sister (event unchanged). PASS iff the outcome equals the Lambda rule
     (T05 iff Lambda does not divide v; T03f iff Lambda divides v and A does not; admitted iff A divides v): SIX: T05 70980, T03f 940, admitted 120; FIVE: T05 45040, T03f 260, admitted 100.
     The admitted cases are the expected-admitted controls (a tray that does not move by a multiple of its own modulus has not moved); the T03f cases are the lock-compatible heterogeneous updates (same map on Z/d, different on Z/A);
 (c) O8: base states x in range(0, 30030, 97) (310 states); foreign readings from x + 30030, x + 30031, x + 30029, x + 1 (source "foreign") spliced onto the 30031 reading and onto the 30029 reading: 2480 splices per schedule.
     PASS iff 2480 of 2480 are refused at (O8); the doc's literal case (0 event, foreign 30030) is refused at (O8) for the 30031 reading, the 30029 reading and both. With the foreign reading relabelled with the base tag (forged binding):
     refused at (T03f) when its value differs (1860 per schedule) and admitted when its value equals the genuine reading (620 per schedule); the doc's literal case relabelled is refused at (T03f).
     Stale event (same source, event 1) spliced on the same two readings: 620 of 620 refused at (O8). Event-advanced T08b: a stale sister carrying the old event tag after a step with event advanced is refused at (O8) (310 of 310 per sister);
 (d) T03f / off-by-one: states range(-100000, 100000, 97) (2062 states); +1 and -1 on each of the sisters, the 30031 reading, the 30029 reading, each prime-lane reading and the shell reading g. PASS iff 0 admitted and the gate classes are:
     sister readings T05 (24744 for SIX, 20620 for FIVE), 30031 reading T03f 4124, 30029 reading T03f 4124, lane readings T05 24744, shell reading T05 4124; the defect equation evaluated alone (independent function, validated against
     the contract on clean states (no fire for 2062 of 2062), +1 on 30031 and +1 on 30029 (fires for 2062 of 2062 each)) fires on every sister, 30031, 30029 and shell mutant; it does not read prime-lane readings (recorded, not a claim);
 (e) what the lane-versus-shell guard guards (MUTANT: a private copy of the contract with that one check off): the 24744 prime-lane +-1 mutants of (d) are ADMITTED for 24744 of 24744 on the copy (SIX and FIVE), while the genuine contract refuses
     24744 of 24744 at (T05); on the copy all four controls still pass (run_controls returns), i.e. the four mandatory controls do not exercise this guard (recorded as an observation, F10);
 (f) toy-ring count of T03f (offline exact-integer, not a basis, not S6): on (M = 30, A = 31, a in {4, 6, 10, 12}) with X in [0, 930): authentic D_a = (r_a - s - A * (kappa mod a)) mod a = 0 with kappa = (g - s) mod M for 4 * 930 readings;
     the 930 pairs (g, s) are all realized; every wrong r_a (delta in 1..a-1) has D_a != 0: 26040 of 26040 refused (= 930 * (3 + 5 + 9 + 11)), and the +-1 subset 7440 of 7440; the repository's claim A23 states 26,040 of 26,040.

### N0.7  Lane to controls it activates (computed connection)  (CRAM run)
PASS iff the matrix assembled from the runs of N0.3, N0.5 and N0.6 and the extra passes below has this structure, for SIX and for FIVE: for every p in S6, a lane-p fault is refused at the lock gate (T05) for 100% of its faults
(N0.3c tallies); the defect equation evaluated alone (the independent function, applied to the faulted shell reading with all sisters genuine) fires through the 30029 view for 100% of 1,051,050 lane faults; the sisters whose single-tray
stale reading (v = 1, event unchanged, all x in [0, 30030)) shows a lock mismatch at lane p (the mismatch (s - g) mod p != 0 for p | d_A) are exactly the signature of p (30030 of 30030 addresses each lane); the binding gate (O8) fires for
0 of 1,051,050 lane faults (the tags are untouched); for Lane 1 (the time / event tag, the contract's reading) tag-only mutants (foreign source or stale event on exactly one reading, every reading of the state: adj, low, each sister, each lane,
the shell; values unchanged; base states x in range(0, 30030, 97)) are refused at (O8) for 100% (9300 of 9300 for SIX, 8680 of 8680 for FIVE) while the independent lock and defect evaluations fire for 0 of them, and on a private copy with the binding guard off
all of them are admitted (9300 of 9300, 8680 of 8680). Recorded: Config refuses a declared modulus 1 (a sister or an extension lane) at gate 1 ("gate 1: modulus 1 is not an integer >= 2"), so the contract carries Lane 1 by the tag and not by a modulus
(predicted and checked here, PASS needs it).

## 4. Recorded and not predicted
Failing defect views per lane fault (histogram of how many of the 7 defect views, six sisters and 30029, are nonzero); gate counts of the star-reading classes beyond those gated; Lambda per sister; the pairwise gcd table; leave-one-out R and L; guard counts per lane;
the alias table of double-lane faults; the single-guard table of N0.2c; timings (run_meta.json). Anything else printed that is not a gate above is a recorded observation.

## 5. Anticipated frictions (to be carried to result.json)
F1 ledger T01..T49 not in the repository. F2 the doc's baseline text lists (O8, T05, T03f, T08), Phase 4 lists (T08b, T03f, O8, incomplete coverage), the contract lists T05, T08b, O8, T03f: the contract is followed, coverage is run as configuration gate 3, T08 (update law) is tested in N0.5 and N0.6b.
F3 two different R (the source's R = 9636 for FIVE; Config.R also holds 30031 and 30029). F4 the brief's "missing 819 names 3 and 7" holds for FIVE; with 1332 present only 7 is named. F5 210,210 versus six drops (seven passes). F6 the contract's explicit "lane 2 / lane 11 not hooked" branch cannot fire after the S6 coverage check.
F7 the doc's "mod 9" and "mod 121" locks: the locks of the schedule are gcd(M, A) with the primary and gcd(A, B) between sisters (9 only between 819 and 1332; no 121 anywhere; the five-sister pairwise locks are mod 5, 4, 13, 2, 2, 73). F8 the contract's T03f control accepts either gate with a loose tag.
F9 the config names A_ADJ = 30,031 only; the contract also carries A_LOW = 30,029 (U03-fifth-operator:0090). F10 none of the four mandatory controls exercises the lane-versus-shell consistency guard (N0.2c, N0.6e). F11 "triples" of T03f are (g, s, r_a) on a toy ring (repository claim A23); the S6 window of the contract has 4294 mutants, a different window.
F12 the draft's statement that section 5 has no register item was wrong (corrected in section 0).

## 6. Hedges converted to DAG nodes (in result.json)
H1 ledger T01..T49 absent (BLOCKED). H2 the 210,210 decomposition (computed, N0.1). H3 Lane 1 carried as tag versus modulus 1 (N0.1c, N0.7). H4 localization by 1332 (decoder counts, N0.3). H5 end-to-end refusal of unguarded-lane faults by the 30029 witness
(coverage gate protects lock-level localization; N0.4e, N0.4f; next: N1 sequential atom removal). H6 double-lane faults alias single-lane signatures (window only; the full 13.9 million double faults are not run). H7 the toy count 26,040 (N0.6f).

## 7. Connections to record (in result.json; basis never strengthened)
Lane p -> its sister-fault signature (COMPUTED by N0.3; the source also STATES the six sets, quoted); lane p -> the controls it activates (COMPUTED by N0.7: T05 and the defect witness for every lane fault, T08b through the sisters of the signature, never O8); Lane 1 -> O8 binding (COMPUTED N0.7; the contract's
reading of Lane 1 is a Claude reading: MENTIONED/STATED as in the contract text); lanes 2..13 -> T21 collapse numbers (COMPUTED N0.1); lanes -> coverage (COMPUTED N0.4: lane 11 only by 242, lane 7 only by 819); M -> R and L (COMPUTED N0.4).

## 8. Reporting rule
A node that does not pass is reported with what holds, what is not observed in the window, and the next test; it is never described as a refutation of the law, the program or the basis. The Safe Basis is closed; every drop or swap above is a negative control.
