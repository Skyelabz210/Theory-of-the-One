# PREREG N4: Phase 4, mandatory fail-closed negative controls, including coverage failures (written before run.py exists)

Date (UTC): 2026-12-30. Owner: Anthony Diaz. Kind: **CRAM run** (the script loads S6 and sisters through the corrected contract module,
HEAD AGENTS.md of /home/user/Theory-of-the-One @ 4f1ea6198712233ea602472cf4925887bbb9adc7, read only, unchanged; it starts with
`cram_preflight.preflight(...)`, which prints the setup and runs the four controls T05, T08b, O8, T03f before any data and refuses the run if any fails).
Two blocks are plain exact-integer arithmetic inside the same run and are labelled so in the output: the toy-tray T03f count (N4.2d) and the
coverage-set oracle (N4.4). No floats, no random module (integer LCG only), no stored K / counter, no Garner, no Fermat inverse. Python 3.13, one process.

Sources read in full before this file: the brief S/work/briefs/N4.md; S/uploads_txt/2b252e83-5th_operator_dec_30.txt (all 535 lines; section 5, Phase 4 at
lines 381-387, the baseline at 319-325, Phase 1 lock lists at 327-350, the law table of section 4); the corrected contract (skill text) and the reference module
(AGENTS.md) in S/work/refs; the helpers cram_preflight.py, nt.py, prereg.py, check_result.py; TESTSPEC.md; for context only, the repo's own checker
tools/check_instance_contract.py and the repo audit docs/reviews/2026-12-22-compendium-audit.md with evidence/current/compendium-audit/ (it records the
earlier kernel's controls and traces the ledger number "26,040" to a toy tray, claims.json A23).

Register items under test (rid): U03-fifth-operator:0115..0119 (Phase 4 and its four controls), :0092 (baseline gates), :0026 and :0025 (Coverage Gate),
:0093 and :0097..0103 (single-lane signatures, Phase 1 lock lists, localization control), :0087 (defect D_a, "T03f 26,040 mutants"),
docs-root-01:0031,0032,0042,0061,0067,0082,0083,0084 (contract gates and controls).

## 1. Configurations and what the run prints first

MAIN (all data sweeps): sisters (260, 365, 584, 819, 242, 1332, 23, 37), extension lanes (17, 19). Overlapping sisters (d = gcd(M, a) > 1):
260 (d 130), 365 (5), 584 (2), 819 (273), 242 (22), 1332 (6). Coprime sisters (d = 1), declared like any other sister, nothing carried: 23, 37.
Coprime extension lanes: 17, 19. Star readings that exist in every state: 30,031 (A = M + 1) and 30,029 (A = M - 1); at a lifted state also the triple
(P, P + 1, P - 1) of the active rung. Twelve trays per state (six overlapping sisters, 23, 37, 17, 19, 30031, 30029), fifteen at a lifted state.
STD (contract default, used for the 4,294 relation): sisters (260, 365, 584, 819, 242), no extension. SIX: (260, 365, 584, 819, 242, 1332).
Further control configurations (N4.5): STD plus extension (17, 19); STD plus sisters 23 and 37; STD plus 11960. Baseline STD and MAIN are also run.
Starting offset: every state is a written integer x passed to State.ingest with source "src", event 0 (no lane starts at 0 by choice).
K reads and transductions this script runs: only those the contract itself makes in State.step_add (K_signed on the active star pair, and the transduction
that lifts the pair) and boundary_X() as the declared I/O-boundary readback in N4.0b. No other K read, no transduction to a target.

## 2. Windows of written states (exact integers; sizes are printed; duplicates across windows are removed and counted)

- WA: every integer x in [-1500, 1499], step 1: 3,000 states, both signs.
- WB: 2,400 states from the integer LCG s <- (6364136223846793005 s + 1442695040888963407) mod 2^64, seed 20261230, x = ((s >> 20) mod 900000001) - 450000000.
- WC: lift edges, x = sign (P (P // 2 + k) + e) for P in (M, M (M + 1), M (M + 1) (M (M + 1) + 1)), k in -3..3, e in -1, 0, 1, sign in +1, -1: 126 states.
- WD: deep states, x = sign 10^n for n in 9, 12, ..., 102 (32 magnitudes, includes 10^9, 10^12, 10^30), and x = sign (10^n + r_n) for n in 10, 13, ..., 100
  (31 magnitudes, r_n = successive outputs of the same LCG with seed 7): 126 states.
- WE: kappa-exhaustive window, x = k 30031 + ((7919 k + 12345) mod 30031) for every k in [-15015, 15014] (all 30,030 signed windings of the first rung).
- "Main windows" = WA + WB + WC + WD. N4.2 uses main windows + WE. The claimed total for "100% of off-by-one defects" is every signed state of the first
  rung, 30030 x 30031 = 901,830,930 states, plus every higher rung; the run prints states covered and covered x 10^6 // 901830930 (integer parts per million),
  and says that rungs above 10^102 are not observed.

## 3. Pass/fail nodes. Each is judged by its gate alone; a FAIL is reported with what holds, what was not observed, and the next test, never as a refutation.

Ground-truth oracle (independent of every gate): a state is admissible iff every reading r (S6 lanes, shell g, extension lanes, sisters, 30031, 30029, star
triple) satisfies r.val == x mod r.mod, and every tag equals (source, event). Contract verdict is "admitted" iff State.admit() returns. false_admit = oracle
inadmissible but admitted; false_reject = oracle admissible but refused.

**N4.0 Preconditions (not in the brief; they make the sweeps meaningful)**
- N4.0a. Gate: preflight(MAIN) returns, all four controls ran and passed. Fail: exception text printed, the run stops, every other node NOT_RUN.
- N4.0b. Gate: over all authentic states of WA..WE, State.ingest admits every one (0 ContractViolation) and boundary_X() == x (I/O readback) on every one.
  Predicted 0 and 0. Any refused state is listed, excluded from the mutation sweeps and counted.
- N4.0c. Gate (fidelity of my own implementation): (i) my replica of admit() with every gate on returns the same verdict and the same message as State.admit()
  on every mutant of the F1 sweep of N4.1 (disagreements 0); (ii) false_admit = 0 and false_reject = 0 against the oracle on every full-contract mutant of
  N4.1, N4.2 and N4.3.

**N4.1 (T08b) Advance exactly one tray alone while the others stay.** Headline gate: for each of the 12 trays (and each of the 3 star readings at lifted
states) and each sign (+1, -1), over the main windows, rejected/total = 100% and false_admit = 0 (counts printed per tray and sign; total = 2 (12 n_states + 3 n_lifted),
n_states and n_lifted printed). Orientations covered: both signs and both star orientations (30031 and 30029 each advanced alone), and positive and negative x.
- N4.1a. Six overlapping sisters, F1 shift +-1: 100% refused by gate T05 with exactly "gate 4 (T05): sister {a} out of lock mod {d}" (d = 130, 5, 2, 273, 22, 6).
- N4.1b. d = 1 readings: the lock mod d = 1 is vacuous; predicted gate at unlifted states: 23, 17, 19, 30029 exactly "gate 4 (T03f): defect D_{m} != 0"
  (m the tray modulus); 37 exactly "gate 4 (T05): sisters 1332 and 37 out of lock mod 37" (the pairwise lock to 1332 = 2^2 3^2 37, gcd 37, refuses it first);
  30031 label T03f (the view named in the message is recorded, not predicted: D_260 except at wrap states). At lifted states: 30031 exactly
  "gate 4 (T05): lifted shell out of lock mod 30031"; the other classes and the star triple are 100% refused and their labels are recorded, not predicted.
- N4.1c. A shift by a multiple of the tray's own modulus (a, -a, 7a) is a no-op on that tray: admitted 100% on all trays (oracle agrees).
- N4.1d. "Every tray but one" (the contract's own control form): st.step_add(v, event 0) for v = +1, -1, then one tray's reading is put back to its pre-step
  value. (i) left-behind tray refused 100% (labels as in N4.1a/b, exact messages for the six overlapping sisters); (ii) positive control: the all-trays step is
  admitted and every tray equals a fresh reading of x + v, for v in +1, -1, M, -M, 12345 (n/n); (iii) left behind after a step by v = the tray's own modulus:
  admitted 100%.
- N4.1e. Lane 1 (the event tag in the module): one tray alone carrying event 1 while the others carry event 0 (value unchanged, and value +1) is refused
  100% with exactly "gate 4 (O8): SameSource / event binding failed"; all trays moving to event 1 by step_add(v, 1) is admitted n/n.
- N4.1f. Lock-invisible displacement. For a sister t let L_t = lcm(gcd(M, a), gcd(a, a_j) over the other views j). Predicted from gcds: L = a for
  260, 365, 819, 1332 (every nonzero shift is seen by some lock); L = 292 for 584 and L = 22 for 242. For 584 and 242 every shift k L with k L mod a != 0 is
  admitted by the T05 gates alone (replica with T03f off admits 100%) and refused by the full contract with exactly "gate 4 (T03f): defect D_{a} != 0" (100%).
- N4.1g. Sensitivity (mutants that must fail; replica gate switches): (V1) sister-lock gates off (view locks, pairwise locks, lifted lock), T03f on: single-tray +-1
  refused 100%, all by T03f. (V2) T03f off, T05 on: admitted exactly the mutants no T05 gate sees; the count is predicted from the gcd model (a tray is T05-visible iff
  gcd(M, a) > 1, or it shares a factor with another view and the shift is not a multiple of that gcd, or it is the shell-type star reading / 30031 at a lifted
  state) and printed beside the observed count; equal means PASS. (V3) T05 locks and T03f both off (O8 and lane-vs-shell kept): admitted n/n of the single-tray +-1
  advances, so the 100% refusal in N4.1 is due to T05 and T03f. (V4) every gate off: admits everything (sanity).
- N4.1h. Primary-side single-tray steps (beyond the brief): shell g alone +-1: exactly "gate 4 (T05): lane 2 disagrees with the shell reading"; one S6 lane p alone +-1:
  exactly "gate 4 (T05): lane {p} disagrees with the shell reading"; g and all six S6 lanes moved +-1 with every sister left: exactly
  "gate 4 (T05): sister 260 out of lock mod 130". 100% each, over WA + WB.

**N4.2 (T03f) Off-by-one defect.** Headline gate: +1 and -1 on each of 30031, 30029, 23, 37, 17, 19 over main windows + WE, and on each star reading of the
lifted states, caught/total = 100% (caught = refused with a message beginning "gate 4 (T05)" or "gate 4 (T03f)"; no O8 is possible since the tag is unchanged).
- N4.2a. Past the first lift: the same on the lifted states with |x| >= 10^9 (explicit counts for |x| = 10^9, 10^12, 10^30, both signs; all 32 + 31 magnitudes to 10^102):
  caught/total = 100%.
- N4.2b. Relation to the contract's 4,294: (i) preflight on STD prints "T03f off-by-one caught 4294/4294"; (ii) recount: len(range(-100000, 100000, 97)) = 2062,
  34 deep states (n = 9..57 step 3, both signs), 4294 = 2 x 2062 + 5 x 34 (adj, low per state, plus 3 star readings at the 34 lifted states), +1 only;
  (iii) the same x-list with +1 and -1 on STD: 8588 = 2 x 4294, all caught; (iv) on MAIN the same list +-1: 25356 = 2 (6 x 2062 + 9 x 34), all caught. Pass iff all equal and caught.
- N4.2c. Sensitivity: with T03f off the coprime +-1 mutants are admitted except those a T05 gate sees (model count == observed count); with T05 and T03f off admitted n/n.
- N4.2d. Toy tray (plain integers, the ledger's 26,040; not the contract module): M = 30, A = 31, a in {4, 6, 10, 12}, X in [0, 930): authentic D_a = 0 on all
  930 x 4; every wrong r_a (930 x (3 + 5 + 9 + 11) = 26040) has D_a != 0 (26040/26040); two defective formulas (kappa sign-swapped; kappa without the factor A) must flag
  at least one authentic reading (they fail the authentic check).
- N4.2e. kappa-exhaustive: on WE (all 30,030 windings) +-1 on 30031 and 30029 refused 100% (the wrap cases of the signed kappa are all hit).
- N4.2f. Label attribution (register hint docs-root-01:0084), unlifted states of all windows: 30031, 30029, 23, 17, 19 refused by gate T03f 100%; 37 by T05 100%.

**N4.3 (O8) Foreign-source splice.** Headline gate: base event X = 0 (source "src", event 0); a reading of X' = 30,030 from a foreign tag spliced onto each coprime tray
(30031, 30029, 23, 37, 17, 19) one at a time, under three tags (source "foreign" event 0; source "src" event 1; source "foreign" event 1) = 18 splices, plus all six at once
under the three tags = 3: 21 of 21 refused at admission with a message containing "(O8)" (exactly "gate 4 (O8): SameSource / event binding failed"). Control: the unspliced X = 0 is admitted.
- N4.3a. Same over the main windows with X' = x + 30030 (so every primary lane, g and every d > 1 sister agree with x: only the coprime trays differ) on the six coprime trays and,
  at lifted states, the star readings P + 1 and P - 1 and P, three tags each: refused with "(O8)" 100% (n/n printed).
- N4.3b. Provenance, not value: the authentic value of x carried with a foreign tag is refused (O8) 100%; the authentic reading carried with the correct tag is admitted 100%.
- N4.3c. Sensitivity (what each guard lets through), on the 21 base splices and on WA: O8 off, T03f and T05 on: refused 100%; O8 and T03f off, T05 on: admitted except the
  trays a T05 gate sees (37 through the pairwise lock to 1332, and any splice that includes 37): on the 21 base splices predicted admitted 15, refused 6; O8, T03f and T05 all off:
  admitted 21/21. So "silently" (Phase 1, Drop Lane 1) needs more than the binding gate off.

**N4.4 Incomplete coverage (gate 3).** Oracle: guarded primes of a sister a = primes p in S6 dividing gcd(M, a), computed with my own Euclid loop and trial division
(cross-checked with p | a); union over the schedule; the message is rebuilt from the oracle as "gate 3 coverage: sisters guard {sorted union}, missing {sorted S6 minus union}".
- N4.4. Headline gate, single removals, the whole table printed. STD: drop 260, 365 or 584 covered; drop 819 refused, guards [2, 5, 11, 13], missing [3, 7]; drop 242 refused, guards
  [2, 3, 5, 7, 13], missing [11]. SIX: drop 260, 365, 584 or 1332 covered; drop 819 refused, guards [2, 3, 5, 11, 13], missing [7] (1332 guards lane 3); drop 242 refused, missing [11].
  The two un-dropped schedules are covered. All 13 verdicts and messages equal the oracle's: PASS. Coverage-critical sisters: STD 819 (lanes 3, 7) and 242 (lane 11); SIX 819 (lane 7) and 242 (lane 11).
- N4.4a. All 2^5 + 2^6 = 96 sub-schedules (including the empty one): Config refuses iff the union != S6, with the oracle message, 96/96; minimal covering sub-schedules and critical sisters printed.
- N4.4b. Lane hooks. The 64 guard sets G (one synthetic sister 23 prod(G) per subset G of S6): Config refuses exactly the 63 with G != S6, naming exactly S6 minus G (so a schedule without lane 2,
  or without lane 11, is refused and names it). The text "not hooked" must never appear (0 of 64 + 96 + variants): the lane-hook branch is unreachable because guarded == S6 already contains 2 and 11
  (reported as a friction, not as a failure of the gate). Extension lanes are not counted as guards: Config((260, 365, 584, 819), (242,)) is refused, missing [11].
- N4.4c. Guard table equals the source's lists: SIX lane -> sisters 2: {260, 584, 242, 1332}; 3: {819, 1332}; 5: {260, 365}; 7: {819}; 11: {242}; 13: {260, 819} (baseline signatures :0093 and
  Phase 1 lists :0097..0103), pairwise distinct; STD lanes 3 and 7 both -> {819} (localization control :0103).
- N4.4d. Sensitivity: a deliberately wrong coverage rule (primes of a / gcd(M, a) instead of gcd(M, a)) disagrees with Config on at least one sub-schedule (so the comparison can fail); count printed.

**N4.5 The contract's own run_controls on further configurations.** Gate: preflight completes (all four controls pass, 30030 distinct tuples, oracle agrees) on STD, STD + extension (17, 19),
STD + sisters 23 and 37, STD + 11960, and MAIN, and the printed "T03f off-by-one caught" total equals 2062 c + 34 (c + 3), c = 2 + (number of d = 1 sisters) + (number of d = 1 extension lanes):
STD 4294, ext 8486, 23/37 8486, 11960 4294, MAIN 12678. A control that raises in a further configuration is recorded with its message (FAIL for that configuration).

## 4. Mutants and controls that must fail (every positive sweep has one)
Gate-off replicas (N4.1g, N4.2c, N4.3c) must admit what the removed gate guarded; no-op shifts (N4.1c, N4.1d iii, N4.3b) must be admitted (a harness that refuses everything fails them);
wrong coverage rule (N4.4d); defective toy formulas (N4.2d); the wrong-label prediction is itself a test (N4.1b, N4.2f).

## 5. Recorded and not predicted
Counts of lifted states in WC and WD; the view named in the T03f message for 30031 mutants; the labels of the star triple at lifted states (except the 30031 prediction above);
labels of d = 1 trays at lifted states; whether any authentic state at a lift edge is refused (predicted 0); per-tray timings; the share of the claimed total covered.

## 6. Frictions expected from reading (verified or corrected by the run)
(1) The ledger T01..T49 is not in the repository; T03f "26,040" is traced to a toy tray (claims.json A23), a different object from the module's 4,294. (2) Source Phase 4 lists
T08b, T03f, O8 and incomplete coverage; the contract's mandatory four are T05, T08b, O8, T03f (preflight runs these; coverage is N4.4). (3) The source baseline names a gate "T08"; the module has none:
T08b fires through T05 (d > 1) or T03f (d = 1). (4) "Drop 819 names 3 and 7" holds for the five-sister schedule; with 1332 present only 7 is named. (5) Config's "lane not hooked" branch is unreachable.
(6) Sister 37 next to 1332 is pairwise-locked, so it is not guarded by T03f alone, unlike 23, 17, 19. (7) The module's Lane 1 is the (source, event) tag; Config performs no Lane 1 check, O8 does it per reading.

## 7. Output
out.txt keeps everything the run prints; the last block lists `NODE <id> <PASS|FAIL> | <observed>` lines; exit status 0 if all nodes PASS, 1 otherwise. result.json is assembled from those lines
by S/tests/N4/make_result.py (formatting only) after I read out.txt. Next test on a FAIL: N4b with its own prereg.
