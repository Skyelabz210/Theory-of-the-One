# Formatting helper (offline exact-integer, not a test): builds result.json for N4 from the NODE lines of out.txt (observed copied verbatim)
# plus the claims, windows, notes, connections, DAG nodes and frictions written by me after reading out.txt in full.
import hashlib
import json
import re

D = "/tmp/claude-0/s/331309591101/scratchpad/tests/N4"
S = "/tmp/claude-0/s/331309591101/scratchpad"
out = open(D + "/out.txt", encoding="utf-8").read()
nodes = {}
for line in out.splitlines():
    m = re.match(r"^NODE (\S+) (PASS|FAIL) \| (.*)$", line)
    if m:
        nodes[m.group(1)] = (m.group(2), m.group(3))

WMAIN = ("main windows: 5652 distinct written states (WA 3000 = every x in [-1500, 1499]; WB 2400 = integer LCG seed 20261230; WC 126 lift edges of rungs 0-2; "
         "WD 126 = +-10^n n = 9..102 step 3 and +-(10^n + r) n = 10..100 step 3), 234 of them lifted (rungs 1-4); MAIN = sisters (260, 365, 584, 819, 242, 1332, 23, 37) + extension lanes (17, 19)")
WE = "main windows plus WE (30030 kappa-exhaustive states, one written state per winding of the first rung): 35682 distinct states, 237 lifted"
NOTREACH = "not observed: rungs above |x| = 10^102 in this test (N4b reaches rung 8, |x| near 10^2280), states between the sampled ones"
L = []


def crit(cid, claim, rids, window, note):
    st, obs = nodes[cid]
    L.append({"id": cid, "claim": claim, "rids": rids, "status": st, "window": window, "observed": obs, "note": note})


crit("N4.0a", "Preflight prints the setup and passes the four controls T05, T08b, O8, T03f on MAIN before any data (fail-closed); the four further configurations are run before any data too",
     ["docs-root-01:0042", "U03-fifth-operator:0090"], "MAIN, STD, STD + ext (17, 19), STD + sisters 23, 37, STD + 11960 (setup and controls printed at the top of out.txt)",
     "Holds: all four controls ran and passed on MAIN (T03f 12678/12678) before any data. Not observed: sister sets other than these five. Next: none.")
crit("N4.0b", "Precondition: every authentic written state is admitted by State.ingest and boundary_X() reads it back exactly (zero violations on authentic data, register baseline gates)",
     ["U03-fifth-operator:0092", "U03-fifth-operator:0090"], WMAIN + "; plus WE",
     "Holds in window: 35682 distinct authentic states admitted, 0 refused, 0 readback mismatches, including the lift edges. " + NOTREACH + ". Next: none.")
crit("N4.0c", "Fidelity of my own gate-switch replica of admit(): equals State.admit (verdict and text) on every F1 mutant, and an independent oracle (every reading equals x mod its modulus, tags equal) finds no false admit or false reject",
     [], WMAIN, "Holds: 0 disagreements on 137052 mutants; 0 false admits and 0 false rejects against the oracle across F1, no-op, left-behind, event, splice and tag-only sweeps. This validates the replica used by N4.1g, N4.2c, N4.3c.")
crit("N4.1", "T08b: advancing exactly one tray by +1 or -1 while the others stay is rejected on 100% of mutants (12 trays; 15 at lifted states; both signs; 30031 and 30029 each advanced alone)",
     ["U03-fifth-operator:0116", "U03-fifth-operator:0115", "docs-root-01:0082", "U03-fifth-operator:0083"], WMAIN,
     "Holds in window: rejected = total on every one of the 15 tray classes (printed per tray and sign). Not observed: shifts other than +-1 except the no-op multiples (N4.1c) and the lock-invisible ones (N4.1f); " + NOTREACH + ". Next: N4b gives the per-gate guard map.")
crit("N4.1a", "The six overlapping sisters (260, 365, 584, 819, 242, 1332), shifted by +-1 alone, are refused by gate T05 with exactly 'sister a out of lock mod d' (d = 130, 5, 2, 273, 22, 6)",
     ["U03-fifth-operator:0116", "docs-root-01:0082"], WMAIN,
     "Holds: 11304 of 11304 per sister, text exact, both signs, at unlifted and lifted states. Not observed: see N4.1. Next: none.")
crit("N4.1b", "d = 1 readings: 23, 17, 19 and 30029 are refused by T03f; 37 by the T05 pairwise lock with 1332 (gcd 37); 30031 by T03f at unlifted states and by the T05 lifted-shell lock at lifted states",
     ["U03-fifth-operator:0116", "docs-root-01:0067"], WMAIN,
     "Holds, with a correction to the brief: for d = 1 readings the lock cannot reject (mod 1 is vacuous), T03f rejects them, except 37, which is not a pure d = 1 tray next to 1332 and is refused by T05. "
     "Recorded at lifted states (not predicted in the prereg): 30031 T05 468/468; star0 T05 468/468; star1 T03f 468/468; ext:19 and star2 T05 at 84 mutants and T03f at 384 (the 84 are the 42 rung-4 states, where 19 divides P_4 - 1: post-hoc arithmetic in tests/N4/_explore/post_hoc_rungs.txt). Next: N4b.3 predicts these texts exactly (47106/47106).")
crit("N4.1c", "A shift by a multiple of the tray's own modulus (a, -a, 7a) is a no-op on that tray and is admitted (a harness that refused everything would fail this)",
     ["U03-fifth-operator:0083"], WMAIN, "Holds: admitted = total, 0 false rejects. Not observed: see N4.1. Next: none.")
crit("N4.1d", "'Every tray but one' (the contract's own form): after step_add(+-1) one tray put back is refused; the all-trays step is admitted and equals a fresh ingest of x + v for v in (1, -1, M, -M, 12345); a tray left behind after a step by its own modulus is admitted",
     ["U03-fifth-operator:0083", "docs-root-01:0082", "U03-fifth-operator:0116"], WMAIN,
     "Holds: Update Law consistent on every tray. 30 star-tray cases were skipped because the step itself lifted the pair (the star moduli changed), stated in out.txt. Not observed: sequential runs of more than one step. Next: none.")
crit("N4.1e", "Lane 1 as the module carries it (the (source, event) tag): one tray alone on event 1 (value unchanged or +1) is refused by exactly the O8 text; all trays moving to event 1 by step_add are admitted",
     ["docs-root-01:0061", "U03-fifth-operator:0096", "core-laws-01:0062"], WMAIN,
     "Holds for the module's tag gate. Not observed: a modulus-1 time lane (the module has none; the module's own header says Lane 1 is carried as the event tag, 'Claude's reading'): see DAG N4.D5. Next: define Lane 1 with the owner, then Drop-Lane-1.")
crit("N4.1f", "Lock-invisible displacements: shifts of 292k on 584 and 22k on 242 are seen by no T05 gate and are refused only by T03f (D_584, D_242); 260, 365, 819, 1332 and 37 have no such shifts",
     ["U03-fifth-operator:0083", "docs-root-01:0067"], WMAIN,
     "Holds: L = 292 for 584 and L = 22 for 242, equal to the gcd prediction; consequence: for these two sisters the lock gates alone leave a displacement of 292 or 22k unseen and T03f is the only gate that refuses it. Next: none.")
crit("N4.1g", "Gate-off sensitivity: with the three T05 sister-lock gates off every single-tray +-1 mutant is still refused, all by T03f (V1); T03f off admits exactly what no T05 gate sees (V2, gcd model); T05 locks and T03f off admits all (V3); every gate off admits all (V4)",
     ["U03-fifth-operator:0116", "U03-fifth-operator:0117"], WMAIN,
     "FAIL for the V1 part as registered: V1 admitted 468 of 137052, all of them adj:30031 at lifted states (468/468 of that class; 0 admitted in every other class and 0 admitted at any unlifted state); the 136584 refusals are all T03f. "
     "What holds: V2 56820 admitted = gcd-model 56820 (0 disagreements), V3 137052/137052, V4 137052/137052; the full contract refuses the same 468 (label T05, 'lifted shell out of lock mod 30031'), so no hole in the contract. "
     "Cause (visible in admit()): at a lifted state the defect check runs on the star pair with views = sisters, extension lanes, 30029, star[2:], and the original 30031 reading is not among them; there it is guarded only by the T05 lifted-shell lock. "
     "My prediction ('all by T03f') was wrong for that one class. Not observed: nothing else in V1. Next test: N4b (own prereg, registered after reading this out.txt): corrected V1 on fresh windows (1990 = 2 n_lifted admitted, exactly adj:30031 lifted) and the per-gate sole-guard map.")
crit("N4.1h", "Primary-side single-tray steps: g alone, one S6 lane alone, and S6 stepped alone with every sister left are refused by T05 with the exact texts",
     ["U03-fifth-operator:0116", "docs-root-01:0082"], "WA + WB (5400 unlifted states), both signs",
     "Holds: 10800/10800, 64800/64800, 10800/10800 exact. Not observed: lifted states for this sub-sweep. Next: N4b.4 shows the lanes-vs-shell gate is the only guard of an S6 lane.")
crit("N4.2", "T03f: +-1 on 30031, 30029, 23, 37, 17, 19 and on every star reading at lifted states is caught on 100% (message begins 'gate 4 (T05)' or 'gate 4 (T03f)')",
     ["U03-fifth-operator:0117", "U03-fifth-operator:0115", "docs-root-01:0084", "core-laws-01:0065", "docs-root-01:0067"], WE,
     "Holds in window: 429606/429606, 0 false admits. Not observed: the claimed total (every state of the first rung, 901830930, times every tray): the window is 35682 distinct states = 39 per million of it, and WE is one state per winding, not every (winding, residue); " + NOTREACH + ". Next: DAG N4.D3 (exhaustive shards or an algebraic proof).")
crit("N4.2a", "Past the first lift: the same on lifted states with |x| >= 10^9, explicitly 10^9, 10^12, 10^30 and both signs",
     ["docs-root-01:0084"], "lifted states with |x| >= 10^9 in the main windows (up to 10^102)",
     "Holds: 3780/3780; 18/18 for each of +-10^9, +-10^12, +-10^30. Next: none.")
crit("N4.2b", "Relation to the contract's own count: the standard schedule with +1 only reproduces 4294 = 2*2062 + 5*34 (the preflight prints 4294/4294); +-1 gives 8588; MAIN +-1 on the same list gives 25356 = 2 (6*2062 + 9*34)",
     ["docs-root-01:0084", "on-05:0015"], "the contract's list: range(-100000, 100000, 97) (2062 states) and +-10^n n = 9..57 step 3 (34 states)",
     "Holds: 4294/4294, 8588/8588, 25356/25356. The 4,294 is the module's count for this list; it is a different number from the source's 26,040 (N4.2d). Next: none.")
crit("N4.2c", "Sensitivity: with T03f off the coprime and star +-1 mutants are admitted except those a T05 gate sees (gcd model equals observation); with T05 and T03f off all are admitted",
     ["U03-fifth-operator:0117"], WMAIN, "Holds: 56820 admitted = model, 0 disagreements; 69228/69228 admitted with both off. So the 100% in N4.2 is T03f's (plus the T05 pairwise lock for 37 and for 19 at rung 4).")
crit("N4.2d", "Toy tray: the ledger's 26,040 = 930 x (3 + 5 + 9 + 11) wrong readings on M = 30, A = 31 with a in (4, 6, 10, 12) are all refused by D_a != 0 while the authentic D_a = 0; two defective formulas (kappa sign-swapped, kappa without the factor A) fail the authentic check",
     ["U03-fifth-operator:0087", "U05-fifth2-offbyone:0064"], "plain integers (not the contract module): X in [0, 930), a in (4, 6, 10, 12)",
     "Holds: 26040/26040 refused, authentic D_a != 0 on 0 of 3720, mutants flag 2542 and 930 authentic readings. FRICTION: the repo's own evidence (compendium-audit claims.json A23) ties '26,040' to this toy tray, not to the production tray (module counts 4294 / 8486 / 12678). Next: ask which tray the ledger number means.")
crit("N4.2e", "kappa-exhaustive: for every signed winding of the first rung (one written state each) +-1 on 30031 and 30029 is caught",
     ["docs-root-01:0067"], "WE: x = k*30031 + ((7919 k + 12345) mod 30031), k in [-15015, 15014] (30030 windings, one state each)",
     "Holds: 60060/60060 each. Not observed: the other 30030 residues of each winding (see N4.2). Next: DAG N4.D3.")
crit("N4.2f", "Attribution at unlifted states: 30031, 30029, 23, 17, 19 are refused first by T03f; 37 by T05 (pairwise lock with 1332)",
     ["docs-root-01:0084"], WE, "Holds: 70890/70890 in every class. Tighter than the register hint (docs-root-01:0084) which expected T03f for every coprime sister: 37 is the exception. Next: none.")
crit("N4.3", "O8: a reading of X' = 30030 injected into the X = 0 event on each coprime tray (30031, 30029, 23, 37, 17, 19) under three foreign tags, and on all six at once under three tags, is refused at admission by the binding gate (21 cases); the unspliced X = 0 is admitted",
     ["U03-fifth-operator:0118", "U03-fifth-operator:0115", "docs-root-01:0083", "docs-root-01:0061", "core-laws-01:0062"], "X = 0 (source src, event 0) against X' = 30030 (source foreign / event 1 variants)",
     "Holds: 21/21 with exactly the O8 text. Next: none.")
crit("N4.3a", "The same refusal for X' = x + 30030 over the main windows on the six coprime trays and the star readings at lifted states, three tags each",
     ["U03-fifth-operator:0118", "docs-root-01:0083"], WMAIN, "Holds: 103842/103842 exact. Not observed: see N4.1. Next: none.")
crit("N4.3b", "Provenance, not value: the authentic value with a foreign tag is refused by O8; the authentic reading with the correct tag is admitted",
     ["U03-fifth-operator:0118", "docs-root-01:0061"], WMAIN, "Holds: 103842/103842 refused, 34614/34614 admitted. Next: N4b.4 (O8 is the only guard of provenance).")
crit("N4.3c", "Sensitivity: with O8 off (T03f and T05 on) the splice is still refused; with O8 and T03f off it passes except what a T05 gate sees (37 through the pairwise lock with 1332); with O8, T03f and T05 off it passes",
     ["U03-fifth-operator:0096", "U03-fifth-operator:0118"], "21 base splices; WA (3000 states x 6 trays x 3 tags = 54000 splices)",
     "Holds: 21/21 refused with O8 off alone; 15 admitted and 6 refused with O8 and T03f off; 21/21 admitted with all three off; WA 54000 / 45000 / 54000. "
     "So 'splice silently into a 0 event' (Drop Lane 1, :0096) needs more than the binding off: T03f must be off too (and the T05 lock for 37). Next: DAG N4.D4.")
crit("N4.4", "Coverage gate, single removals: drop 242 names missing [11]; drop 819 names [3, 7] in the five-sister schedule and only [7] when 1332 is present; drop 260, 365, 584 (or 1332) stays covered; Config equals the independent oracle on all 13 rows",
     ["U03-fifth-operator:0119", "U03-fifth-operator:0115", "U03-fifth-operator:0026", "docs-root-01:0031", "docs-root-01:0032"], "STD (260, 365, 584, 819, 242) and SIX (+1332), each with no removal and every single removal",
     "Holds: 13/13 rows. FRICTION: the brief and the source say drop 819 names 3 and 7; true for STD only (1332 guards lane 3, so SIX names [7]). Coverage-critical: STD 819 (lanes 3, 7) and 242 (lane 11); SIX 819 (lane 7) and 242 (lane 11). Next: none.")
crit("N4.4a", "All 2^5 + 2^6 = 96 sub-schedules: Config refuses iff the union of guarded primes differs from S6, with the oracle's message; covering sub-schedules and minimal covers listed",
     ["U03-fifth-operator:0026", "U03-fifth-operator:0111", "U03-fifth-operator:0025"], "every sub-schedule of STD (32) and SIX (64), empty included",
     "Holds: 96/96; 6 of 32 (STD) and 12 of 64 (SIX) cover; minimal covers {260 or 365, 819, 242}. Next: none.")
crit("N4.4b", "Lane hooks: of the 64 guard sets of S6 exactly the 63 incomplete ones are refused, naming exactly the missing primes (a schedule without lane 2 or lane 11 is refused naming it); the text 'not hooked' never appears (the branch is unreachable); extension lanes do not count as guards",
     ["docs-root-01:0031", "docs-root-01:0032"], "64 synthetic guard sets (sister 23 times the product of the guarded primes) + the 96 sub-schedules + 13 single removals + the extension-lane variant",
     "Holds: 64/64, 63 refused, 0 'not hooked' in 174 Config messages. FRICTION: the 'lane 2 / lane 11 not hooked' branch in Config.__init__ is dead code (guarded == S6 already contains 2 and 11), so the brief's '(if such a schedule exists)' case does not exist. Next: DAG N4.D2.")
crit("N4.4c", "Lane -> guarding sisters (six-sister schedule) equals the source's lists {260, 584, 242, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819}, six distinct signatures; without 1332 lanes 3 and 7 both map to {819} (localization control)",
     ["U03-fifth-operator:0093", "U03-fifth-operator:0097", "U03-fifth-operator:0098", "U03-fifth-operator:0099", "U03-fifth-operator:0100", "U03-fifth-operator:0101", "U03-fifth-operator:0102", "U03-fifth-operator:0103"],
     "SIX and STD schedules", "Holds, exact lists as printed. Next: none.")
crit("N4.4d", "Power: a deliberately wrong coverage rule (primes of a / gcd(M, a) instead of gcd(M, a)) disagrees with Config, so the oracle comparison can fail",
     ["U03-fifth-operator:0026"], "the 96 sub-schedules", "Holds: 86 of 96 rows disagree. Next: none.")
crit("N4.5", "The contract's own run_controls pass on five configurations (STD, STD + extension 17, 19, STD + sisters 23, 37, STD + 11960, MAIN) and the T03f total equals 2062 c + 34 (c + 3)",
     ["docs-root-01:0042", "on-05:0015"], "five configurations, controls printed before any data",
     "Holds: 4294, 8486, 8486, 4294, 12678 as the formula predicts, c = 2, 4, 4, 2, 6. Next: none.")

conn = []


def cn(rid, lanes, basis, test, result, window, family=None):
    e = {"lanes": lanes}
    if family:
        e["family"] = family
    conn.append({"tid": "N4", "rid": rid, "edge": e, "basis": basis, "test": test, "result": result, "window": window})


SIS = {260: ["2", "5", "13"], 365: ["5"], 584: ["2"], 819: ["3", "7", "13"], 242: ["2", "11"], 1332: ["2", "3"]}
for a, lanes in SIS.items():
    cn("U03-fifth-operator:0116", lanes, "COMPUTED", "N4.1a",
       "holds: advancing sister %d alone by +-1 is refused by T05 'sister %d out of lock mod %d' on 11304/11304 mutants (the lanes are the primes of d = gcd(M, %d))" % (a, a, {260: 130, 365: 5, 584: 2, 819: 273, 242: 22, 1332: 6}[a], a),
       "main windows, 5652 states, both signs")
cn("U03-fifth-operator:0116", ["2"], "COMPUTED", "N4.1f", "holds with a qualifier: shifts of 292 on sister 584 pass every T05 gate (5652/5652) and are refused only by T03f", "main windows, 5652 states")
cn("U03-fifth-operator:0116", ["2", "11"], "COMPUTED", "N4.1f", "holds with a qualifier: shifts of 22k (k = 1..10) on sister 242 pass every T05 gate (56520/56520) and are refused only by T03f", "main windows, 5652 states")
cn("U03-fifth-operator:0116", ["M"], "COMPUTED", "N4.1b",
   "holds: coprime sisters guard no lane; 23, 17, 19, 30029 are refused by T03f; 37 by the T05 pairwise lock with 1332 (gcd 37), 65484/65484 at the predicted gate", "main windows, 5652 states")
cn("U03-fifth-operator:0083", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.1d",
   "holds in window: all-trays Update-Law step equals a fresh ingest of x + v on 28260/28260; a tray left behind is refused 137040/137040; left behind after a step by its own modulus admitted 68508/68508", "main windows, 5652 states, v in (1, -1, M, -M, 12345)")
cn("docs-root-01:0082", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.1", "holds: the contract's T08b control form, run on every sister and every coprime reading: 137052/137052 rejected", "main windows, 5652 states")
cn("U03-fifth-operator:0117", ["M"], "COMPUTED", "N4.2", "holds in window: +-1 on 30031, 30029, 23, 37, 17, 19 and the star readings caught 429606/429606 over 35682 states", "main windows + WE (kappa-exhaustive, one state per winding)")
cn("docs-root-01:0084", ["M"], "COMPUTED", "N4.2b", "holds: the contract's count 4294 reproduces as 2*2062 + 5*34 (+1 only, STD); +-1 gives 8588; MAIN list 25356", "range(-100000, 100000, 97) and +-10^n n = 9..57 step 3")
cn("on-05:0015", ["M"], "COMPUTED", "N4.5", "holds: 8486/8486 on STD + extension (17, 19) and on STD + sisters 23, 37; 4294 and 12678 on the other two configurations, equal to 2062 c + 34 (c + 3)", "five configurations")
cn("U03-fifth-operator:0087", ["2", "3", "5"], "COMPUTED", "N4.2d", "holds on the toy tray M = 30 (primes 2, 3, 5), A = 31: 26040/26040 wrong readings refused, authentic D_a = 0; the source's 26,040 is this toy count, not a count on the S6 tray", "X in [0, 930), a in (4, 6, 10, 12)")
cn("U05-fifth2-offbyone:0064", ["2", "3", "5"], "COMPUTED", "N4.2d", "holds on the toy tray: 26040/26040 refused; defective formulas fail the authentic check (2542 and 930 flagged)", "X in [0, 930), a in (4, 6, 10, 12)")
cn("U03-fifth-operator:0118", ["M"], "STATED", "N4.3", "holds: a reading of 30,030 injected into the 0 event on every coprime tray is refused by the binding gate, 21/21; provenance-only mutants 103842/103842", "X = 0 against X' = 30030, three tags; main windows")
cn("docs-root-01:0061", ["1"], "MENTIONED", "N4.1e", "holds for the module's tag gate: one tray alone on event 1 refused 137052/137052 with exactly the O8 text. The identification of Lane 1 with this tag is the module's reading, untested here", "main windows, 5652 states")
cn("U03-fifth-operator:0096", ["1"], "STATED", "N4.3c", "holds in part: with O8 off alone the foreign 30,030 reading is still refused 21/21 (T03f or T05); it splices through only with O8 and T03f off (15 of 21) or O8, T03f and T05 off (21/21)", "21 base splices; WA 54000 splices")
cn("U03-fifth-operator:0090", ["1"], "STATED", "N4.0b", "holds: the configuration S6 + A_ADJ 30031 (+ 30029 witness) with the event tag as Lane 1 admitted 35682/35682 authentic states, 0 refused", "main windows + WE")
cn("U03-fifth-operator:0119", ["11"], "COMPUTED", "N4.4", "holds: dropping sister 242 gives 'sisters guard [2, 3, 5, 7, 13], missing [11]' in both schedules (the source states: missing prime 11)", "STD and SIX single removals")
cn("U03-fifth-operator:0119", ["3", "7"], "COMPUTED", "N4.4", "holds for the five-sister schedule: dropping 819 gives 'sisters guard [2, 5, 11, 13], missing [3, 7]'", "STD single removals")
cn("U03-fifth-operator:0119", ["7"], "COMPUTED", "N4.4", "holds with a correction: with 1332 present dropping 819 names only [7] (1332 guards lane 3)", "SIX single removals")
cn("U03-fifth-operator:0026", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.4a", "holds: Config refuses exactly when the union of guarded primes differs from S6, 96/96 sub-schedules equal the oracle; 6 of 32 STD sub-schedules cover", "2^5 + 2^6 sub-schedules")
cn("U03-fifth-operator:0111", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.4a", "holds: STD covers; minimal covers {260 or 365, 819, 242}", "STD sub-schedules")
cn("U03-fifth-operator:0025", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.4", "holds for the overlapping schedule (260, 365, 584, 819, 242): the union of guarded primes is S6", "STD")
cn("docs-root-01:0031", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.4b", "holds: 63 of the 64 guard sets refused with the oracle's missing primes; extension lanes do not count as guards", "64 guard sets")
cn("docs-root-01:0032", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.4b", "holds: the 'lane not hooked' branch is unreachable (0 occurrences in 174 Config messages)", "64 guard sets + 96 sub-schedules")
SIGN = {"0097": ("2", [242, 260, 584, 1332]), "0098": ("3", [819, 1332]), "0099": ("5", [260, 365]), "0100": ("7", [819]), "0101": ("11", [242]), "0102": ("13", [260, 819])}
for k, (lane, sis) in SIGN.items():
    cn("U03-fifth-operator:" + k, [lane], "COMPUTED", "N4.4c", "holds: lane %s is guarded by sisters %s (six-sister schedule), equal to the source's list" % (lane, sis), "SIX schedule")
cn("U03-fifth-operator:0093", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4.4c", "holds: the six lane signatures {242, 260, 584, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819} are pairwise distinct", "SIX schedule")
cn("U03-fifth-operator:0103", ["3", "7"], "COMPUTED", "N4.4c", "holds: without 1332 lanes 3 and 7 both map to {819} (detectable, not separable)", "STD schedule")

DAG = [
    {"id": "N4.D1a", "claim": "With the T05 sister-lock gates off every single-tray +-1 mutant is still refused, all by T03f (registered V1)", "test": "N4.1g",
     "inputs": "tests/N4/out.txt lines 170 and 186-191", "gate": "pass: V1 admitted 0 of 137052 and every refusal labelled T03f; fail: any admitted mutant", "status": "FAIL",
     "next": "N4b (registered separately, passed 9/9): corrected V1 and the per-gate map"},
    {"id": "N4.D1b", "claim": "Corrected: with gates A, B, C off, T03f refuses everything except 30031 at lifted states, which only the T05 lifted-shell lock guards", "test": "N4b.1, N4b.2",
     "inputs": "tests/N4b/out.txt: fresh windows XA, XB (rungs 1-8), XC", "gate": "pass: admitted = 2 n_lifted exactly and the admitted set = adj:30031 at lifted states; fail: any other admitted class or count",
     "status": "PASS", "next": "none; the single-point-of-failure list (T03f for 23, 17, 19, 30029, 30031 unlifted, star1, star2; lifted-shell lock for 30031 lifted) goes to the owner"},
    {"id": "N4.D2", "claim": "Config's 'lane 2 / lane 11 not hooked' branch is unreachable, so the contract has no separate hook check for extension lanes", "test": "N4.4b",
     "inputs": "64 guard sets, 96 sub-schedules, 13 single removals, extension-lane variant", "gate": "pass: 'not hooked' never appears and 63 of 64 guard sets are refused with exact missing primes; fail: any 'not hooked' text",
     "status": "PASS", "next": "ask the owner whether the contract should hook extension lanes (they do not count toward coverage: Config((260,365,584,819), ext (242,)) is refused, missing [11])"},
    {"id": "N4.D3", "claim": "The 100% off-by-one catch holds on every state of every rung, not only on the window", "test": "N4.2, N4.2e",
     "inputs": "35682 distinct states (39 per million of the first rung's 901830930), one state per winding in WE, deep states to 10^102 (N4b: rungs 1-8, |x| to 10^2280)",
     "gate": "pass: no admitted mutant in an exhaustive first-rung run (901830930 states x 15 trays, sharded) or an algebraic proof (for 30031: D_30029 = delta - 2w is never 0); fail: any admitted mutant",
     "status": "PENDING", "next": "algebraic argument for the anchor shifts, then a sharded exhaustive run under a new test id"},
    {"id": "N4.D4", "claim": "'A foreign 30,030 reading splices silently into a 0 event' when Lane 1 (the SameSource binding) is dropped", "test": "N4.3c",
     "inputs": "21 base splices; WA 54000 splices with gates switched off in the replica", "gate": "pass: O8 off alone still refused (T03f or T05); fail: admitted with O8 off alone",
     "status": "PASS", "next": "the silent splice needs O8 and T03f off (15 of 21 pass; 37 and anything sharing a factor with 1332 stay refused by T05); report as 'holds in part' for :0096"},
    {"id": "N4.D5", "claim": "The module's Lane 1 (the (source, event) tag) is the owner's Lane 1 (time, modulus 1)", "test": "N4.1e, N4.3",
     "inputs": "module header ('Claude's reading of hook Lane 1'), owner's later wording (modulus-1 time lane)", "gate": "pass: a Drop-Lane-1 test with the owner's definition refuses a foreign reading by the same gate; fail: it does not",
     "status": "BLOCKED", "next": "owner's definition of Lane 1, then N1-style Drop-Lane-1 with that definition"},
    {"id": "N4.D6", "claim": "The source's 'T03f 26,040 mutants' is a count on the toy tray M = 30, A = 31 with a in (4, 6, 10, 12), not on the S6 tray", "test": "N4.2d, N4.2b",
     "inputs": "repo evidence claims.json A23 (read only), tests/N4/out.txt", "gate": "pass: 930 x 28 = 26040 refused on the toy tray and 4294 / 8486 / 12678 on S6 trays; fail: neither reproduces",
     "status": "PASS", "next": "ask the owner which tray the ledger count is meant for; if the production tray, quote 4294 (STD, +1) or 12678 (MAIN)"},
    {"id": "N4.D7", "claim": "Dropping 819 names primes 3 and 7", "test": "N4.4", "inputs": "STD and SIX single removals", "gate": "pass: STD names [3, 7]; fail: it does not",
     "status": "PASS", "next": "state the schedule in the agenda: with 1332 present only [7] is named"},
    {"id": "N4.D8", "claim": "ext:19 and star[2] mutants at 42 lifted states are refused by the T05 pairwise lock because 19 divides P_4 - 1", "test": "N4.1b (recorded), N4b.3 (predicted)",
     "inputs": "post-hoc arithmetic tests/N4/_explore/post_hoc_rungs.txt (P_t mod 19 = 10, 15, 12, 4, 1, 2; 42 states at rung 4); N4b XB rungs 1-8", "gate": "pass: T05 labels exactly at rungs 4 and 8 and T03f elsewhere; fail: any other label",
     "status": "PASS", "next": "none"},
]
FR = [
    "The ledger T01..T49 (CRAM_Developer_Architect_Guide_v9_1) is not in the repository; the only traceable number, 'T03f 26,040', equals 930 x 28 on a toy tray (repo evidence claims.json A23), not the module's count for the S6 tray (4294 / 8486 / 12678).",
    "The brief and the source say dropping 819 names primes 3 and 7: true for the five-sister schedule only; with 1332 present only 7 is named (1332 guards lane 3).",
    "Config's 'lane 2 / lane 11 not hooked' check is unreachable dead code, so the brief's '(if such a schedule exists)' case does not exist; extension lanes do not count toward coverage.",
    "The brief says the lock check must reject the coprime readings: for d = 1 the lock is vacuous (mod 1); T03f rejects them. Sister 37 is the exception, caught by the T05 pairwise lock because gcd(1332, 37) = 37; 19 is T05-refused at rung 4 and 8 states (19 divides P_t - 1).",
    "The source baseline names four gates 'O8, T05, T03f, T08'; the module has no gate labelled T08 or T08b: T08b fires through T05 (d > 1) or T03f (d = 1). The source's Phase 4 controls (T08b, T03f, O8, incomplete coverage) differ from the contract's mandatory four (T05, T08b, O8, T03f); coverage is Config gate 3 and is run as N4.4.",
    "The module's Lane 1 is the (source, event) tag (its header says 'Claude's reading of hook Lane 1'); the owner's later wording makes Lane 1 a modulus-1 time lane. N4 tests the tag gate only.",
    "At lifted states the 30031 reading is outside the defect check's views and is guarded only by the T05 lifted-shell lock. My registered V1 prediction (N4.1g) missed this; corrected and tested in N4b.",
    "The prereg said the contract is read from /home/user/Theory-of-the-One; the preflight loads S/replay/repo/AGENTS.md. Both files have sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea (checked).",
    "WE is one written state per winding of the first rung (30030 states), not every residue of every winding; the window is 39 per million of the 901830930 first-rung states.",
]
R = {"tid": "N4", "title": "Phase 4 mandatory fail-closed negative controls (T08b, T03f, O8, coverage) on the corrected CRAM contract",
     "run_kind": "CRAM run", "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(),
     "criteria": L, "connections": conn, "dag": DAG, "frictions": FR}
json.dump(R, open(D + "/result.json", "w"), indent=1)
with open(S + "/connections/N4.jsonl", "w") as f:
    for c in conn:
        f.write(json.dumps(c) + "\n")
print("criteria", len(L), "pass", sum(1 for c in L if c["status"] == "PASS"), "fail", sum(1 for c in L if c["status"] == "FAIL"), "connections", len(conn), "dag", len(DAG))
