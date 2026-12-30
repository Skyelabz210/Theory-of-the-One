# PREREG N0: Baseline control, the unbroken Safe Basis graph (nine-phase agenda, section 5, "Baseline Control")

Test id: N0. Run kind: **CRAM run**. The script loads S6 and the sister schedules through the contract module (S/tests/cram_preflight.py, which loads
/home/user/Theory-of-the-One/AGENTS.md unchanged) and prints the setup and the four controls (T05, T08b, O8, T03f) before any data, once for each
schedule. Parts that are pure arithmetic over residues (address tuples, gcd tables, lcm, set algebra) are exact-integer checks inside the same script and
are labelled as such in out.txt. Mutants are in-memory copies or subclasses made by the script; nothing in the repo or the contract is edited.
Exactness: Python integers only; no floats, no random module (no pseudo-random numbers are used; there is no seed), pow(a, -1, m) only (extended Euclid),
no Fermat inverse, no Garner / mixed radix / DynCRT, no stored K or epoch, no X += step accumulation on any tray (oracle integers appear only as
verification values and are named as such).
Checks of the repository done before writing this file: `git grep -w` at 4f1ea6198712233ea602472cf4925887bbb9adc7 finds no occurrence of T21, T07s or T06i;
T05, T08b, T03f, O8 occur only as the contract's control names (AGENTS.md, docs/reviews, evidence/current/compendium-audit). The ledger T01..T49 that the
source cites is therefore not in the repository (stated once here, carried as FRICTION F1); the statements themselves are tested.
Pilot note: the gate definitions of N0.5, N0.6 and N0.7 (my additions) and the guard-sensitivity mutants of N0.2 were exercised on small windows
before registration, to make sure my own predictions (the lock-modulus classification of section 2) are well posed; no value of a claim of the source
(N0.1 to N0.4) was altered by that pilot.

## 1. Source statement and register items

Doc /tmp/claude-0/s/331309591101/scratchpad/uploads_txt/2b252e83-5th_operator_dec_30.txt, lines 319-325 ("Baseline Control"), quoted without TeX:
"Establish the passing baseline against config = (S6, Lane 1, A_ADJ = 30,031) paired with the full-coverage composite schedule {260, 365, 584, 819, 242}
plus 1332 for fault localization. All 30,030 primary addresses must map 1-to-1 onto distinct six-tuples (T21), all four state admission gates
(O8, T05, T03f, T08) must pass with zero violations, and single-lane fault signatures across {2, 3, 5, 7, 11, 13} must be pairwise distinct
({260, 584, 242, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819})."
Supporting statements of the same doc: lines 89-93 (schedule and Coverage Gate), 129-131 (R = lcm_i(A_i / gcd(M, A_i))), 374-376 (R = 9,636,
L = 289,369,080 for {260, 365, 584, 819, 242}), 381-387 (Phase 4 text that lists the controls differently), 239-242 and 250-252 (T30 counts).
Register items (shards in S/collect): U03-fifth-operator:0001 0002 0010 0011 0025 0026 0034 0067 0082 0083 0087; U05-fifth2-offbyone:0013 0055 0056 0064;
docs-root-01:0032 0035 0043 0050 0051 0052 0061 0067 0068 0079 0081 0082 0083 0084. (The agenda text of section 5 has no register item of its own; the
statements above are tested at their source lines.)

## 2. Definitions used by every node

S6 = (2, 3, 5, 7, 11, 13), M = 30030, A_ADJ = 30031 = 59 x 509, A_LOW = 30029 (prime); both are coprime to M (d = 1, they guard no lane).
SIX = (260, 365, 584, 819, 242, 1332); FIVE = (260, 365, 584, 819, 242). d_A = gcd(M, A); a_A = A / d_A.
Guard rule (contract section 3/4): sister A guards lane p iff p divides d_A. Lock rule (contract): a sister reading s fails against a shell reading g iff
(s - g) mod d_A != 0.
Fault model (the brief's): for a written address x in [0, M), a lane p in S6 and a fault value u in 1..p-1, the faulted shell reading is
g' = (x + e_p * u) mod M with e_p = (M/p) * ((M/p)^-1 mod p) (extended Euclid), so g' = x + u (mod p) and g' = x (mod q) for every other q in S6 (the
change is confined to lane p). Sister readings are the genuine s_A = x mod A. Number of faults = 30030 * (1+2+4+6+10+12) = 1,051,050.
Lock-visible modulus of a sister in a schedule: Lambda_A = lcm(d_A, gcd(A, B) for every other sister B, gcd(A, 30029)) (the contract's primary lock and
its pairwise locks). Prediction rule for a sister reading that is wrong by delta (mod A) while every other tray is genuine: refused at gate (T05) iff
Lambda_A does not divide delta; refused at gate (T03f) iff Lambda_A divides delta and A does not; admitted iff A divides delta (the reading is then not wrong).
Lambda for SIX = (260, 365, 292, 819, 22, 36) for the sisters in schedule order; for FIVE = (260, 365, 292, 273, 22).

## 3. Nodes

### N0.1  T21 baseline: the 30,030 addresses map one-to-one onto distinct six-tuples  (run: arithmetic over residues, exhaustive)
Window: every x in [0, 30030); Lane 1 arithmetic on x in [-30030, 30030). Register: U03-fifth-operator:0011, U05-fifth2-offbyone:0013, U03-fifth-operator:0001/0002.
PASS iff all hold:
 (a) number of distinct six-tuples (x mod 2, x mod 3, x mod 5, x mod 7, x mod 11, x mod 13) = 30030, and the set of tuples equals the full product set
     Z/2 x Z/3 x Z/5 x Z/7 x Z/11 x Z/13 (itertools.product, 30030 elements);
 (b) second formula (independent of (a)): for each of the 63 non-empty lane subsets T every residue pattern over T occurs exactly 30030 / prod(T) times;
     the number of (subset, pattern) pairs checked = prod(1 + p) - 1 = 96767;
 (c) Lane 1: with the coordinate x mod 1 prepended the number of distinct tuples is still 30030; x mod 1 = 0 and x // 1 = x on the Lane 1 window.
Mutants that must FAIL the distinctness gate (negative controls showing what each lane guards; never a basis): drop lane p for each p in S6:
 distinct tuples = 30030 / p = 15015, 10010, 6006, 4290, 2730, 2310 for p = 2, 3, 5, 7, 11, 13; every fibre has exactly p members; x = 0 and x = 30030 / p
 lie in one fibre; the gate returns FAIL for 6 of 6 mutants.
Recorded (not a claim): 210,210 = 7 x 30,030 = 6 x 30,030 (six prime-drop passes, each collapsing) + 30,030 (a seventh pass that drops Lane 1, which collapses
nothing because x mod 1 = 0). This reconciles the count the source gives (register item U03-fifth-operator:0011 already notes 180,180 versus 210,210);
it is a computed reconciliation, not a statement of what the ledger run T21 enumerated.

### N0.2  The four mandatory controls pass with zero violations, for SIX and for FIVE  (CRAM run)
Window: the contract's own: T05 and T08b on x = 12345 (event 0, source "ctl"), O8 against foreign x = 54321, T03f over x in range(-100000, 100000, 97)
(2062 states) plus s * 10^n for n = 9, 12, ..., 57 and s = +1, -1 (34 states, all past the first lift), 2096 states in all; oracle for transduction and boundary
read over range(-15000, 15000, 7) and range(-M(M+1), M(M+1), 2M(M+1)//2000). Register: docs-root-01:0079 0081 0082 0083 0084, U05-fifth2-offbyone:0064.
PASS iff all hold:
 (a) cram_preflight.preflight returns (no raise) for SIX and for FIVE; the report holds all four of T05, T08b, O8, T03f; the T03f entry is "a/b" with a = b > 0;
 (b) tight-tag accounting of the contract's T03f window (the contract itself accepts either gate with the loose tag "gate 4 (T0"; register item docs-root-01:0084
     suggests counting per class): for both schedules, +1 on the 30029 reading is refused at (T03f) for 2096 of 2096 states; +1 on the 30031 reading is refused at
     (T03f) for 2062 and at (T05) (the lifted-shell lock) for 34; +1 on the lifted shell reading P is refused at (T05) for 34 of 34; no mutant of any class is admitted
     (classes P + 1 and P - 1: recorded gate counts, 34 states each, refusal required);
 (c) guard sensitivity (the controls can fail): in-memory copies of the contract with exactly one guard turned off (each replaced snippet occurs exactly once in
     the source; the lane-versus-shell consistency check is kept): binding off => run_controls raises "control O8 failed"; locks off (primary lock, pairwise
     lock, lifted-shell lock) => run_controls raises "control T05 failed"; defect check off => run_controls raises "control T03f failed"; and with locks off the
     T08b mutant (a stale sister after a step of +1) is refused at (T03f) and not at (T05), so the T08b control, which demands (T05), would fail.
     All 4 expected failures must be observed.
Recorded: the T03f a/b of FIVE; the star-reading classes P + 1 and P - 1.

### N0.3  Single-lane fault signatures are the stated sets and pairwise distinct (SIX); two ways plus the contract  (CRAM run for part (c))
Window: all 30030 addresses x every u in 1..p-1 x every p in S6 = 1,051,050 faults (the number the source gives for T30), per schedule; no sampling, no shard.
Register: U03-fifth-operator:0082, 0067, 0025, 0026.
Stated sets (SIX): 2 -> {260, 584, 242, 1332}; 3 -> {819, 1332}; 5 -> {260, 365}; 7 -> {819}; 11 -> {242}; 13 -> {260, 819}.
PASS iff all hold:
 (a) gcd route: for each lane p the sisters with p | gcd(M, A) equal the stated set; a second route (A mod p = 0) gives the same sets; the six sets are pairwise distinct (15 pairs);
 (b) injection route with the contract's lock rule: for every fault the confinement check holds (lane p content changed by exactly u, every other lane unchanged) and the failing
     set equals the stated set; per-lane fault counts 30030, 60060, 120120, 180180, 300300, 360360; exactly one distinct failing set per lane;
 (c) contract route: for every fault, State.admit() on the state that carries the faulted shell reading and lane-p reading (all else genuine) raises at gate (T05) with
     the message "sister A out of lock mod d", A being the first sister in schedule order guarded by p: lane 2 -> 260 mod 130; 3 -> 819 mod 273; 5 -> 260 mod 130;
     7 -> 819 mod 273; 11 -> 242 mod 22; 13 -> 260 mod 130, for 1,051,050 of 1,051,050 faults;
 (d) no-fault control (u = 0): empty failing set at 30030 of 30030 addresses;
 (e) decoder: the lane whose observed signature equals the observed failing set is unique and correct for 1,051,050 of 1,051,050 faults.
Mutants and controls that must FAIL or differ:
 - three mutated stated tables (lane 3 and lane 7 sets swapped; 1332 added to lane 13; 819 added to lane 11) match 0 faults of each altered lane and all faults of the unaltered lanes;
 - FIVE (the schedule without 1332, the "localization control"): lanes 3 and 7 both give {819}, so the pairwise-distinct gate FAILS for exactly one pair; the decoder is ambiguous for
   240240 of 1,051,050 faults (lane 3: 60060, lane 7: 180180); the other four lanes decode uniquely; the first-refusal names of (c) are the same as for SIX;
 - calibration of the fault model against the source's own count: a single check sister A = 11 under the same lock rule detects 300300 faults (lane 11 only) and misses 750750 of
   1,051,050; the source states "750,750/1,051,050 single-lane faults missed by A = 11" (T30). Both numbers are printed.

### N0.4  Coverage gate and capacity; mutants  (CRAM run for the contract Config calls)
Window: SIX and FIVE; all 64 subsets of SIX; faults as in N0.3. Register: U03-fifth-operator:0025 0026 0034, U05-fifth2-offbyone:0055 0056, docs-root-01:0032 0050 0051 0052.
PASS iff all hold:
 (a) the contract Config accepts SIX and FIVE; the independent union of primes of gcd(M, A) = {2, 3, 5, 7, 11, 13}; lanes 2 and 11 are in it; the unique guards (lane 11: only 242; lane 7: only 819) are printed;
 (b) R(FIVE) = lcm(A / d_A) = 9636 by math.lcm and by an independent prime-exponent method; L = M * R = 289369080; the least positive multiple of M at which every reading of FIVE returns to 0
     is 289369080; (recorded for SIX: R = 356532, L = 10706655960);
 (c) two different R: Config.R of the contract also includes A_ADJ and A_LOW; Config.R(FIVE) = 9636 * 30031 * 30029 (30031 = 59 x 509, 30029 prime, pairwise coprime to each other and to 9636), and
     Config.R(SIX) = 356532 * 30031 * 30029; both numbers are printed next to the source's R;
 (d) mutants that must FAIL at Config (gate 3 coverage): FIVE without 242 names [11]; FIVE without 819 names [3, 7]; SIX without 242 names [11]; SIX without 819 names [7] (1332 guards lane 3; the brief's "{3, 7}" holds for FIVE);
     swap of one sister by the least larger integer coprime to M (a modulus that guards no lane): 242 -> 251 names [11]; 819 -> 821 names [3, 7] in FIVE and [7] in SIX; swaps of 260, 365, 584 (and 1332 in SIX) keep coverage;
     all 64 subsets of SIX: the contract result equals the independent oracle for 64 of 64; exactly 12 of 64 pass (those containing 242 and 819 and at least one of 260, 365); the message "lane not hooked" occurs 0 times;
 (e) what the missing guard lets through (MUTANT: a subclass of Config that skips the coverage gate, used for negative controls only): over all 1,051,050 faults for each of FIVE minus 242, FIVE minus 819, SIX minus 819:
     faults on a lane that no remaining sister guards are refused at the lock gate (T05) for 0 of them (lane 11: 0 of 300300; lanes 3 and 7: 0 of 240240; lane 7: 0 of 180180); every fault on a guarded lane is refused at (T05);
     the end-to-end admission refuses the unguarded-lane faults at gate (T03f) for all of them (predicted from the defect on the 30029 reading, which equals -2 * kappa mod 30029 with 0 < |kappa| <= 15015).
Recorded: pairwise gcd table of SIX, Lambda per sister, leave-one-out R and L, the guard count per lane.

### N0.5  Zero violations on clean states and under the Update Law (T08)  (CRAM run)
Window: every x in [0, 30030) for SIX and for FIVE; signed list {c * (M(M+1) // 8) + r : c in -24..24, r in -1, 0, 1, 12345} plus s * 10^n for n in 12, 21, 30, 45, 57, s = +1, -1 (206 states, crossing the first lift);
steps v in (1, -1, 2, 30030, 30031, -30030, 450915465, 901830930, 10^12) for SIX (270270 steps) and v in (1, 30030, 901830930) for FIVE (90090 steps); four chains of 500 steps (v = 1, -7, 30030, 450915465).
Register: docs-root-01:0068, U03-fifth-operator:0083.
PASS iff: State.ingest (which calls admit) raises for 0 of 60060 clean addresses and 0 of 206 signed states; boundary_X() = x and K_signed() = 0 on every address of [0, 30030); every step_add is admitted and
boundary_X() = x + v (oracle) for 360360 of 360360 steps; every chain step is admitted with boundary_X equal to the oracle sum for 2000 of 2000 steps.
Canary (the sweep can fail): for the 30 addresses x = 0 (mod 1001) a copy with sister 260 wrong by +1 is refused at (T05) for 30 of 30, per schedule.

### N0.6  The doc's literal control forms, tray by tray, including the cases that must be admitted  (CRAM run)
Register: docs-root-01:0081 0082 0083 0084, U03-fifth-operator:0087.
 (a) T05 sweep: states range(-60000, 60000, 1201) (100 states); every sister A, every delta in 1..A-1 added to its reading. PASS iff 0 admitted and every refusal matches the Lambda rule (T05 iff Lambda does not divide delta, else T03f):
     SIX: T05 354900, T03f 4700 (total 359600); FIVE: T05 225200, T03f 1300 (total 226500).
 (b) T08b sweep: states range(-60000, 60000, 6007) (20 states); every sister A, every step v in 1..A applied to all trays by step_add except that sister (event unchanged). PASS iff the outcome equals the Lambda rule
     (T05 iff Lambda does not divide v; T03f iff Lambda divides v and A does not; admitted iff A divides v): SIX: T05 70980, T03f 940, admitted 120; FIVE: T05 45040, T03f 260, admitted 100.
     The admitted cases are the expected-admitted controls (a tray that does not move by a multiple of its own modulus has not moved).
 (c) O8: base states x in range(0, 30030, 97) (310 states); foreign readings from x + 30030, x + 30031, x + 30029, x + 1 (source "foreign") spliced onto the 30031 reading and onto the 30029 reading: 2480 splices per schedule.
     PASS iff 2480 of 2480 are refused at (O8); the doc's literal case (0 event, foreign 30030) is refused at (O8) for the 30031 reading, the 30029 reading and both. With the foreign reading relabelled with the base tag (forged binding):
     refused at (T03f) when its value differs (1860 per schedule) and admitted when its value equals the genuine reading (620 per schedule); the doc's literal case relabelled is refused at (T03f).
     Stale event (same source, event 1) spliced on the same two readings: 620 of 620 refused at (O8).
 (d) T03f / off-by-one: states range(-100000, 100000, 97) (2062 states); +1 and -1 on each of the sisters, the 30031 reading, the 30029 reading, each prime-lane reading and the shell reading g. PASS iff 0 admitted and the gate classes are:
     sister readings T05 (24744 for SIX, 20620 for FIVE), 30031 reading T03f 4124, 30029 reading T03f 4124, lane readings T05 24744, shell reading T05 4124; the defect equation evaluated alone (independent function, validated against the contract on
     clean, +1 on 30031 and +1 on 30029 states) fires on every sister, 30031, 30029 and shell mutant; it does not read prime-lane readings (recorded, not a claim).
Event-advanced T08b (recorded gate): a stale sister carrying the old event tag after a step with event advanced is refused at (O8).

### N0.7  Lane to controls it activates (computed connection)
PASS iff the matrix assembled from N0.3, N0.5 and N0.6 has this structure: for every p in S6, a lane-p fault is refused at the lock gate (T05) for 100% of its faults, the defect equation evaluated alone fires through the 30029 view for 100% of its faults,
the sisters whose single-tray step (v = 1) shows a lock mismatch at lane p are exactly the signature of p (30030 of 30030 addresses each), and the binding gate (O8) fires for 0 of 1,051,050 lane faults (the tags are untouched);
for Lane 1 (the time / event tag, the contract's reading) tag-only mutants (foreign source, stale event, values unchanged) are refused at (O8) for 100% while the independent lock and defect evaluations fire for 0% of them.
Recorded: Config refuses a declared modulus 1 (sister or extension) at gate 1, so the contract carries Lane 1 by the tag and not by a modulus.

## 4. Recorded and not predicted
Failing defect views per lane fault (histogram); the T03f a/b of FIVE; gate counts of the star-reading classes; Lambda per sister; the pairwise gcd table; leave-one-out R and L; guard counts per lane; the set-union table of double-lane faults (pure set algebra, no injection);
timings (run_meta.json). Anything else printed that is not a gate above is a recorded observation.

## 5. Anticipated frictions (to be carried to result.json)
F1 ledger T01..T49 not in the repository. F2 the doc's baseline text lists (O8, T05, T03f, T08), Phase 4 lists (T08b, T03f, O8, incomplete coverage), the contract lists T05, T08b, O8, T03f: the contract is followed, coverage is run as configuration gate 3, T08 (update law) is tested in N0.5.
F3 two different R (the source's R = 9636 for FIVE; Config.R also holds 30031 and 30029). F4 the brief's "missing 819 names 3 and 7" holds for FIVE; with 1332 present only 7 is named. F5 210,210 versus six drops.
F6 the contract's explicit "lane 2 / lane 11 not hooked" branch cannot fire after the S6 coverage check. F7 the doc's "mod 9" and "mod 121" locks: the locks of the schedule are gcd(M, A) with the primary and gcd(A, B) between sisters (9 only between 819 and 1332; no 121 anywhere).
F8 the contract's T03f control accepts either gate with a loose tag.

## 6. Hedges converted to DAG nodes (in result.json)
H1 ledger T01..T49 absent (BLOCKED). H2 210,210 decomposition (computed). H3 Lane 1 carried as tag versus modulus 1. H4 localization by 1332 (decoder counts). H5 end-to-end refusal of unguarded-lane faults by the 30029 witness (coverage gate protects lock-level localization; N1.2 is the next test).
H6 double-lane faults alias single-lane signatures by set algebra (pending injection test).

## 7. Reporting rule
A node that does not pass is reported with what holds, what is not observed in the window, and the next test; it is never described as a refutation of the law, the program or the basis. The Safe Basis is closed; every drop or swap above is a negative control.
