"""Writes tests/N1/result.json and connections/N1.jsonl from the numbers printed in tests/N1/out.txt (exact integers, text only)."""
import json, hashlib

D = "/tmp/claude-0/s/331309591101/scratchpad/tests/N1"
CONN = "/tmp/claude-0/s/331309591101/scratchpad/connections/N1.jsonl"
sha = hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest()

W0 = "W0 = every address in [0, 30030)"
crit = []


def C(id_, claim, rids, status, window, observed, note):
    crit.append(dict(id=id_, claim=claim, rids=rids, status=status, window=window, observed=observed, note=note))


C("N1.0",
  "Harness faithfulness: my admit_variant with every switch at its default returns the contract State.admit outcome (admitted, or the same refusal string) on every compared state, and the CRT idempotents E_p are exact.",
  ["docs-root-01:0034", "docs-root-01:0036", "docs-root-01:0061", "docs-root-01:0062", "docs-root-01:0064", "docs-root-01:0065", "docs-root-01:0066"],
  "PASS",
  "configs A, A5, B: W0 genuine states at all 30030 addresses plus F1 faults at every x = 0 mod 11 (A and A5); W1 genuine states, 35 F1 and 35 F2 faults and a +1 mutant on each of 15 readings per value; all 35100 N1.5 splice instances",
  "389460 of 389460 compared states equal, 0 mismatches; E_p = {2: 15015, 3: 20020, 5: 6006, 7: 25740, 11: 16380, 13: 6930}, each 1 mod p and 0 mod the other five lanes",
  "Holds: the mutant harness is a faithful copy of the module's admit (so the mutant counts below are about the lane, not about my copy). Not observed: variants with non-default switches have no oracle by design (they are the mutants). Next: none.")

C("N1.1",
  "T21 universal address collision: on S6 minus {p} the 30030 addresses give exactly 30030/p distinct tuples, every fibre has size p, and X = 0 collides with X = 30030/p (least positive collision).",
  ["U03-fifth-operator:0011", "U03-fifth-operator:0091", "U03-fifth-operator:0094", "U03-fifth-operator:0095"],
  "PASS",
  W0 + ", exhaustive per dropped lane p in S6 (offline exact-integer section)",
  "distinct tuples 15015 (p=2), 10010 (p=3), 6006 (p=5), 4290 (p=7), 2730 (p=11), 2310 (p=13) = 30030/p, fibre sizes [p], tuple(0) = tuple(30030/p), least positive collision x = 30030/p, independent count of x mod (30030/p) equal; unbroken six-lane map 30030 distinct of 30030; checks 6 x 30030 = 180180 plus the Lane-1 row 30030 (30030 tuples, fibre size 1) = 210210 against the source's 210,210; mutants: the claim '30030 distinct tuples after dropping p' false for 6 of 6, two-lane drops give 30030/(pq) with fibre pq (single-drop gate fails 15 of 15 pairs)",
  "Holds for all six p on the whole window. The source's 210,210 is reproduced as a count of checks (7 x 30030, the Lane-1 row being degenerate), not as a measurement of the source's own run. Not observed: nothing outside the window (the window is the whole address space). Next: none.")

C("N1.2a",
  "Sister-lock collapse matrix by gcd: the sisters of {260,365,584,819,242,1332} whose lock mod gcd(M,a) loses lane p are exactly the source's sets.",
  ["U03-fifth-operator:0097", "U03-fifth-operator:0098", "U03-fifth-operator:0099", "U03-fifth-operator:0100", "U03-fifth-operator:0101", "U03-fifth-operator:0102", "U03-fifth-operator:0093"],
  "PASS",
  "schedule A, gcd arithmetic, all six lanes",
  "d = gcd(M,a): 260:130, 365:5, 584:2, 819:273, 242:22, 1332:6; sets by gcd: lane 2 [242, 260, 584, 1332], lane 3 [819, 1332], lane 5 [260, 365], lane 7 [819], lane 11 [242], lane 13 [260, 819], all equal to the source; three wrong tables unequal 3 of 3; locks that become vacuous (d = p): 584 for lane 2 (2 -> 1), 365 for lane 5 (5 -> 1); pairwise sister gcd table printed, gcd(819,1332) = 9 is the only 9",
  "Holds. FRICTION recorded: the source's 'mod 3/9 locks' and 'mod 11/121 lock' are not primary lock moduli (primary locks are mod 273, 6, 22; 9 is the pairwise lock 819-1332; 121 is not a lock modulus anywhere in the schedule); see D6 and D11. Next: D11 (what 121 refers to).")

C("N1.2b",
  "Full-period exhaustive lock arithmetic: the lock (s - r_f) mod gcd(M,a) detects a lane-p-only fault at ALL X iff p divides gcd(M,a) and at NO X otherwise; a lock that ignores lane p detects none.",
  ["U03-fifth-operator:0082", "docs-root-01:0064"],
  "PASS",
  "every X in [0, lcm(M,a)) for each of the six sisters (periods 60060, 2192190, 8768760, 90090, 330330, 6666660), 35 faults per X, numpy int64 checked against pure Python for sisters 260 and 819",
  "18108090 X swept, 633783150 lock evaluations per lock variant; 0 partial cells; detected at all X: sister 260 lanes [2, 5, 13], 365 [5], 584 [2], 819 [3, 7, 13], 242 [2, 11], 1332 [2, 3]; lane-ignored lock detections 0 in every cell; pure-Python recomputation for 260 (60060 X x 35) and 819 (90090 X x 35) equals the numpy counts",
  "Holds in the whole period of every sister (the sweep is complete for these six sisters, not sampled). The fault universe 35 x 30030 = 1,051,050 equals the source's T30 count; T30's own blindness numbers belong to a different mechanism and are not computed here. Not observed: faults in two lanes at once (D10); faults on the sister side (D6). Next: D10, D6.")

C("N1.2c",
  "Contract level, lane present: every lane-p-only shell fault (F1) is refused by State.admit at the sister-lock gate, naming the first failing sister; the failing-sister set equals the source's set; genuine states are admitted.",
  ["U03-fifth-operator:0082", "U03-fifth-operator:0097", "U03-fifth-operator:0098", "U03-fifth-operator:0099", "U03-fifth-operator:0100", "U03-fifth-operator:0101", "U03-fifth-operator:0102", "docs-root-01:0064"],
  "PASS",
  W0 + " x 35 F1 faults (configuration A), and W1 = 1200 signed values (28 fixed + 1172 LCG seed 20261230, |x| < 4.5e8) x 35 F1 faults",
  "W0: 1051050 of 1051050 refused at 'gate 4 (T05): sister', named sister equal to the first failing sister and to the preregistered one (260 for p = 2, 5, 13; 819 for p = 3, 7; 242 for p = 11) in 1051050, failing set equal to the doc set in 1051050; per lane N = 30030, 60060, 120120, 180180, 300300, 360360 for p = 2, 3, 5, 7, 11, 13; W1: 42000 of 42000; genuine states admitted 30030 of 30030 and 1200 of 1200; first failing instance: None",
  "Holds in W0 (every address) and W1. Not observed: two-lane faults; lifted states beyond the 6-value record in N1.2d. The contract's refusal text names only the first failing sister, so a lane is not identified by the message (see N1.6). Next: D10, D7.")

C("N1.2d",
  "Mutant admissions with lane p removed from the admission: V1 (sister lock ignores lane p, defect gate off) admits every F1 fault; V3 (primary lane gate ignores lane p) admits every F2 fault; the module refuses the same faults.",
  ["U03-fifth-operator:0082", "U03-fifth-operator:0097", "U03-fifth-operator:0098", "U03-fifth-operator:0099", "U03-fifth-operator:0100", "U03-fifth-operator:0101", "U03-fifth-operator:0102", "docs-root-01:0062", "docs-root-01:0064"],
  "PASS",
  "V1 on " + W0 + " x 35 F1 faults and on W1 x 35 F1; V3 on W1 x 35 F2 faults; V2 and the lifted window recorded (W1; WL = {10^9, -10^9, 10^12, -10^12, 10^30, -10^30} x 35)",
  "V1 admits 1051050 of 1051050 (W0) and 42000 of 42000 (W1) F1 faults for every p while the module refuses the same; V3 admits 42000 of 42000 F2 faults (module refuses 42000 of 42000 at 'gate 4 (T05): lane'); wrong-table mutants unequal 3 of 3; recorded: V2 (lock ignores lane p, defect gate kept) admits 0 of 42000, all 42000 refused at gate 4 (T03f); WL (6 lifted values, 210 faults): module refuses 210 at the sister lock, V1 and V2 refuse 210 at the lifted-shell lock (T05-lifted)",
  "Holds: the lane-ignoring mutants admit what the module refuses, so each lane guards its faults through its own gate. Not part of the gate, recorded: 'ADMITTED with the lane removed' is true of the lock gate alone and of the register gate alone; the defect check is lane-agnostic and still refuses (V2), and in lifted states the lifted-shell lock refuses as well. Not observed: V2 over all of W0 (D9); lifted windows beyond 6 values (D7). Next: D9, D7.")

C("N1.3",
  "Root orders dropped: x mod n for n in {6,10,14,22,26} is readable from the remaining lanes iff the dropped lane q does not divide n (drop 2 loses all five; 3 loses {6}; 5 {10}; 7 {14}; 11 {22}; 13 {26}; Lane 1 loses none).",
  ["U03-fifth-operator:0097", "U03-fifth-operator:0098", "U03-fifth-operator:0099", "U03-fifth-operator:0100", "U03-fifth-operator:0101", "U03-fifth-operator:0102", "U03-fifth-operator:0003"],
  "PASS",
  W0 + ", fibres of the remaining-lane tuple, per dropped lane q in {1} + S6 (offline exact-integer section); 64 divisors of 30030 x 6 lanes",
  "lost root orders computed: drop 2 [6, 10, 14, 22, 26], drop 3 [6], drop 5 [10], drop 7 [14], drop 11 [22], drop 13 [26], Lane 1 none, equal to the source; decoder a_p + p((a_2 - a_p) mod 2) errors 0 on every readable cell over all 30030 x; collision witnesses x = 0 and x = 30030/q differ in x mod n on every lost cell; decoder with the missing lane stuck at 0 wrong at 15015 (q=2, five n), 20020 (q=3), 24024 (q=5), 25740 (q=7), 27300 (q=11), 27720 (q=13) = 30030(q-1)/q; 64-divisor rule 'readable iff q does not divide n': 0 mismatches of 384 cells, Lane-1 row readable for 64 of 64; three wrong loss tables unequal 3 of 3",
  "Holds. Scope: readability is from the remaining five lanes alone, as the source states it; the sisters carry lane-p residues (x mod 819 contains x mod 3), so with sisters in the read the lost cells are restored exactly where a sister guards the lane (D5, not computed here). Next: D5.")

C("N1.4",
  "Lane 11 and the 2730 x 11 foliation: x -> (x mod 2730, x mod 11) is a bijection onto Z/2730 x Z/11; the sheet index k = 6((x mod 11) - (x mod 2730)) mod 11 equals the module's State.sheet11 and floor((x mod 30030)/2730); with lane 11 removed 2730 tuples remain, each fibre holding all 11 sheets; the coverage gate names 11 when sister 242 is absent.",
  ["U03-fifth-operator:0101", "U03-fifth-operator:0021", "docs-root-01:0076", "docs-root-01:0018", "docs-root-01:0317", "core-laws-01:0044"],
  "PASS",
  W0 + " for the bijection and the fibres; X4 = [-30030, 60060), 90090 signed values, for the sheet index (configuration A)",
  "30030 distinct pairs of 30030 cells (bijection); sheet index: module State.sheet11 vs 6*((x mod 11)-(x mod 2730)) mod 11: 0 mismatches on 90090 x; module vs (x mod 30030)//2730: 0; the two formulas: 0; 2730*6 mod 11 = 1; lane 11 removed: 2730 distinct tuples, fibre sizes [11], 2730 of 2730 fibres hold all eleven sheet indices 0..10; coverage gate on schedule A without 242: 'gate 3 coverage: sisters guard [2, 3, 5, 7, 13], missing [11]'; State.admit with a lane register absent raises KeyError for 6 of 6 lanes; mutant constants 2 and 5 disagree with the module at 27300 of 30030 addresses each",
  "Holds. The register's pair (X mod 2730, k) is not counted separately: it follows from k = floor(x/2730) verified at all 30030 addresses (x = (x mod 2730) + 2730 k). 'Only internal split' is a design rule and is not tested for uniqueness here. The von Staudt-Clausen statement U03:0020 is not computed here. Next: none for this item.")

C("N1.5a",
  "Lane 1 (event/epoch tag, gate O8): value-identical foreign or stale splices are refused by the contract and admitted when the source/event comparison is removed.",
  ["U03-fifth-operator:0096", "docs-root-01:0043", "docs-root-01:0061", "docs-root-01:0083", "core-laws-01:0046", "core-laws-01:0062"],
  "PASS",
  "configuration B (A + sisters 23, 37, 73 + extension lanes 17, 19), W5 = 300 values (20 fixed + 280 LCG seed 20261231, |x| <= 1e8); readings 30031, 30029, 23, 37, 73, 17, 19; S-A foreign source X' = X + c*k, S-C whole primary tray of X + 30030 t, S-D stale event-0 reading into the state stepped by c, S-E both",
  "S-A 10500, S-C 1500, S-D 2100, S-E 10500 (value-identical splices; their sum 24600 is added here from the printed counts; 35100 instances in all): module refuses 10500 of 10500, 1500 of 1500, 2100 of 2100, 10500 of 10500 at 'gate 4 (O8)'; with the binding comparison removed (B3) all of them are ADMITTED (10500, 1500, 2100, 10500, sum 24600); value checks: 0 violations",
  "Holds: a splice that carries the same value passes every value-based gate; only the binding sees it. Not observed: events beyond 0 and 1; more than one spliced reading at a time; extension lanes beyond 17 and 19. Next: D8 (owner confirms the Lane-1 reading).")

C("N1.5b",
  "Half bindings: comparing only the source admits stale readings of the same source; comparing only the event admits foreign-source readings of the same event.",
  ["U03-fifth-operator:0096", "docs-root-01:0061", "docs-root-01:0055"],
  "PASS",
  "configuration B, W5, the same 35100 instances",
  "source-only (B1) refuses S-A 10500, S-C 1500, S-E 10500 and admits S-D 2100 of 2100; event-only (B2) refuses S-D 2100 and S-E 10500 and admits S-A 10500 of 10500 and S-C 1500 of 1500",
  "Holds: each half closes one splice family and leaves the other open, which is why the contract compares the pair (source, event). Next: none.")

C("N1.5c",
  "A foreign value spliced into a 0 event ('30,030 into a 0 event' and kin): which gate catches it in the contract and without the binding.",
  ["U03-fifth-operator:0096", "docs-root-01:0036", "docs-root-01:0065"],
  "PASS",
  "configuration B, W5, S-B: coprime reading replaced by the foreign reading of X + 30030 t, t in {1, 2, 3, -1, -2}: 10500 instances (value different)",
  "contract refuses 10500 of 10500 at 'gate 4 (O8)'; with the binding removed (B3) 10500 of 10500 are still refused, 0 admitted: gate 4 (T03f) defect check 7500 (readings 30031, 30029, 23, 17, 19: 1500 each), gate 4 (T05) pairwise lock 3000 (sisters 37 and 73: 1500 each)",
  "The defect check together with the pairwise lock alone already catches the foreign-value splice at coprime sister readings, so the binding is needed exactly where the value is identical (N1.5a: S-C 1500 of 1500 admitted without it). FRICTION: 'silent' holds only for the primary tray. Next: none.")

C("N1.6",
  "Localization control: keeping S6 and omitting sister 1332, lanes 3 and 7 collapse onto the identical failing-sister signature {819} (detectable, not separable); all other lane pairs stay separable.",
  ["U03-fifth-operator:0103", "U03-fifth-operator:0093", "U03-fifth-operator:0090"],
  "PASS",
  "configurations A and A5 (schedule without 1332), " + W0 + " x 35 F1 faults each (1051050 per configuration)",
  "with 1332 (A): signatures lane 2 [242, 260, 584, 1332], 3 [819, 1332], 5 [260, 365], 7 [819], 11 [242], 13 [260, 819], equal to the source's, 0 coinciding pairs of 15; without 1332 (A5): lane 2 [242, 260, 584], 3 [819], 5 [260, 365], 7 [819], 11 [242], 13 [260, 819], only pair (3, 7) coincides (1 of 15); every lane detectable in both; A5: 1051050 of 1051050 refused at the sister-lock gate, genuine 30030 of 30030 admitted; lanes 3 and 7 on A5: 240240 instances all observe exactly {819}; mutant claims 'separable without 1332' and 'not separable with 1332' both false; omit-one table: omit 260 -> lanes (7, 13) coincide, omit 365 or 584 -> none, omit 819 or 242 -> coverage gate refuses (missing [7] / missing [11]), omit 1332 -> lanes (3, 7) coincide",
  "Holds. Recorded, not predicted: the contract's refusal text is the same with and without 1332 ('sister 819 out of lock mod 273' for lanes 3 and 7; 'sister 260 out of lock mod 130' for lanes 2, 5, 13) because State.admit stops at the first failing sister, so the separation lives in the full failing set, not in the message; and sister 260 is also a localization sister (omitting it merges lanes 7 and 13). Not observed: schedules with additional sisters; two-lane faults (D10). Next: D10.")

C("N1.7",
  "Claims not testable here: 'removes the rho(B_5) = 3 DKAM subcriticality floor' (lane 3), 'removes the first Ramanujan congruence lane' (lane 5), 'removes the central bridge lane' (lane 7), 'opens the weight-12 cusp seal dim S_12 = 1' (lane 13).",
  ["U03-fifth-operator:0098", "U03-fifth-operator:0099", "U03-fifth-operator:0100", "U03-fifth-operator:0102"],
  "BLOCKED(no definition of rho on the lane set {3,5,7,11,13} in the repository; the Ramanujan lane is test P2; the central bridge is a role label with no arithmetic form here; the cusp seal is test P3)",
  "repository search, read only",
  "git grep -il dkam: 1 tracked file (evidence/current/cram-research-cycle/cram-fluid-loop/session-bundle/CRAM-Fluid-Complete.zip); in-memory zipfile scan: 27 members mention DKAM (Navier-Stokes Lean material): NSTorus/DKAM.lean ('DKAM: Discrete Kinetic-Algebraic Machine', rhoBiotSavart := 3, theorem degS < rhoBiotSavart); NSRegularity/DKAM/Stretching.lean (discPrimes := [7, 11, 13], 'rho = min{7,11,13} = 7', theorem dkam_subcritical); hypothesis R1 (rho(S) = min S, arithmetic only) gives 3 on {3,5,7,11,13} and 5 after dropping lane 3",
  "Not dropped: each claim is a DAG node (D1 to D4). degS := 2 (line 29 of NSTorus/DKAM.lean) was read from a scratch extraction of the archive (tests/N1/work/zip_dkam_extract/CRAM-Fluid/prior/torus-lean/NSTorus/DKAM.lean), it is not printed in out.txt. The repository's DKAM is the Navier-Stokes subcriticality statement; neither development defines rho on a lane set, so no pass or fail is claimed. `grep -ril dkam` (the brief's exact command, run after the recorded run, outside run.py) lists the archive and the git pack file only. Next: D1 to D4.")

# ---------------------------------------------------------------- connections
conns = []


def K(rid, lanes=None, family=None, basis="COMPUTED", test="N1.1", result="holds", window=""):
    e = {}
    if lanes:
        e["lanes"] = [str(x) for x in lanes]
    if family:
        e["family"] = family
    conns.append(dict(rid=rid, edge=e, basis=basis, test=test, result=result, window=window))


T21 = {2: (15015, 2), 3: (10010, 3), 5: (6006, 5), 7: (4290, 7), 11: (2730, 11), 13: (2310, 13)}
for p, (n, fib) in T21.items():
    K("U03-fifth-operator:0011", [p], test="N1.1",
      result="holds: %d distinct tuples on S6 minus %d (= 30030/%d), every fibre of size %d, X = 0 meets X = %d" % (n, p, p, fib, n),
      window=W0 + ", exhaustive")
K("U03-fifth-operator:0002", [1], test="N1.1",
  result="holds: dropping the modulus-1 lane leaves 30030 distinct tuples, fibre size 1 (x mod 1 = 0 carries no phase, M unchanged)", window=W0 + ", exhaustive")

LOCK = {
    2: ("U03-fifth-operator:0097", "[242, 260, 584, 1332]", 30030, 260, "sister 584 (d = 2) lock becomes vacuous"),
    3: ("U03-fifth-operator:0098", "[819, 1332]", 60060, 819, "locks mod 273 and mod 6 lose lane 3"),
    5: ("U03-fifth-operator:0099", "[260, 365]", 120120, 260, "sister 365 (d = 5) lock becomes vacuous"),
    7: ("U03-fifth-operator:0100", "[819]", 180180, 819, "lock mod 273 loses lane 7"),
    11: ("U03-fifth-operator:0101", "[242]", 300300, 242, "lock mod 22 loses lane 11"),
    13: ("U03-fifth-operator:0102", "[260, 819]", 360360, 260, "locks mod 130 and mod 273 lose lane 13"),
}
for p, (rid, sset, n, first, why) in LOCK.items():
    K(rid, [p], test="N1.2b",
      result="holds: sisters whose lock loses lane %d = %s (gcd); detected at all X by exactly these in the full-period sweep, 0 by the others and 0 by the lane-ignored lock; %s; contract: %d of %d lane-%d faults refused at 'sister %d out of lock' (W0)" % (p, sset, why, n, n, p, first),
      window="full periods of the six sisters (18108090 X, 633783150 lock evaluations) and " + W0 + " x %d faults" % (p - 1))

ROOT = {2: "[6, 10, 14, 22, 26]", 3: "[6]", 5: "[10]", 7: "[14]", 11: "[22]", 13: "[26]"}
STUCK = {2: 15015, 3: 20020, 5: 24024, 7: 25740, 11: 27300, 13: 27720}
RID = {p: v[0] for p, v in LOCK.items()}
for p in (2, 3, 5, 7, 11, 13):
    K(RID[p], [p], test="N1.3",
      result="holds: dropping lane %d loses x mod n for n in %s and no other of {6,10,14,22,26}; decoder with the lane stuck at 0 wrong at %d of 30030 addresses on each lost cell" % (p, ROOT[p], STUCK[p]),
      window=W0 + ", fibres of the remaining-lane tuple")
K("U03-fifth-operator:0003", [2, 3, 5, 7, 11, 13], test="N1.3",
  result="holds: fibre-constancy of x mod n on the remaining-lane tuple and an independent two-lane decoder agree on all 7 x 5 root-order cells and on 6 x 64 divisor cells (384 cells, 0 mismatches)",
  window=W0 + ", exhaustive")

K("U03-fifth-operator:0101", [11], test="N1.4",
  result="holds for the foliation: lane 11 removed leaves 2730 tuples, each fibre has 11 members covering all 11 sheets (2730 of 2730); the lock on 242 is mod 22 (computed), 121 is not a lock modulus (FRICTION, D11)",
  window=W0 + ", exhaustive")
K("U03-fifth-operator:0021", [11], test="N1.4",
  result="holds: k = 6((x mod 11)-(x mod 2730)) mod 11 equals State.sheet11 and floor((x mod 30030)/2730) on 90090 signed x; 6 = 2730^-1 mod 11; (x mod 2730, x mod 11) is a bijection (30030 pairs)",
  window="X4 = [-30030, 60060) (90090 values), exhaustive")
K("docs-root-01:0076", [11], test="N1.4",
  result="holds: module sheet11 equals the independent formula on 90090 signed x, 0 mismatches; constants 2 and 5 disagree at 27300 of 30030 addresses each",
  window="X4 = [-30030, 60060)")
K("docs-root-01:0018", [11], test="N1.4",
  result="holds as a bijection onto Z/2730 x Z/11; that it is the ONLY internal split is a design rule, not tested here",
  window=W0)
K("core-laws-01:0044", [11], test="N1.4",
  result="holds: ONLY_SPLIT = (2730, 11) is a bijective split of 30030; uniqueness not tested", window=W0)
K("docs-root-01:0317", [11], test="N1.4",
  result="holds: eleven sheets over each base address modulo 2730 (every fibre of the lane-11-removed map holds all 11 sheet indices, 2730 of 2730)", window=W0)
K("U03-fifth-operator:0020", [11], basis="MENTIONED", test="N1.4",
  result="untested here: only 30030/11 = 2730 (the foliation base) is computed; the Bernoulli denominator D_12 and the von Staudt-Clausen exclusion are not computed in N1",
  window="arithmetic identity 30030/11 = 2730")

K("U03-fifth-operator:0096", [1], test="N1.5a",
  result="holds: the value-identical splices S-A 10500, S-C 1500, S-D 2100, S-E 10500 (sum 24600) are refused by O8 in every instance and ADMITTED in every instance when the source/event comparison is removed",
  window="configuration B, W5 = 300 values, S-A 10500, S-C 1500, S-D 2100, S-E 10500")
K("U03-fifth-operator:0096", [1], test="N1.5c",
  result="holds for the primary tray only: a foreign 30030 into a 0 event is silent at the primary tray (S-C 1500 of 1500 admitted without binding); at coprime sister readings T03f (7500) or the pairwise lock (3000) refuses all 10500 without it",
  window="configuration B, W5, S-B 10500 and S-C 1500")
K("docs-root-01:0061", [1], test="N1.5b",
  result="holds: source-only comparison admits stale-event readings (S-D 2100 of 2100); event-only comparison admits foreign-source readings (S-A 10500, S-C 1500)",
  window="configuration B, W5, 35100 instances")
K("docs-root-01:0083", [1], test="N1.5a",
  result="holds: foreign-source splices are refused at O8 (the control's shape) and so are the value-identical splices (S-A 10500, S-C 1500, S-D 2100, S-E 10500)",
  window="configuration B, W5")
K("docs-root-01:0043", [1], basis="STATED", test="N1.5b",
  result="holds as implemented in the module (event tag compared with the source: S-D 2100 of 2100 refused by the event comparison); the module's header marks this Lane-1 reading as Claude's reading of 'hook Lane 1': owner confirmation open (D8)",
  window="configuration B, W5")

K("U03-fifth-operator:0103", [3, 7], test="N1.6",
  result="holds: without 1332 lanes 3 and 7 both give failing set {819} on 240240 instances; with 1332 they give {819, 1332} and {819}; the only coinciding pair without 1332 is (3, 7) (1 of 15)",
  window=W0 + " x 35 F1 faults, configurations A and A5")
K("U03-fifth-operator:0103", [2, 3], test="N1.6",
  result="holds: sister 1332 (d = 6) guards lanes 2 and 3; its omission leaves lane 2 at [242, 260, 584] and lane 3 at [819]", window=W0 + ", configuration A5")
K("U03-fifth-operator:0093", [2, 3, 5, 7, 11, 13], test="N1.6",
  result="holds: the six single-lane signatures {260,584,242,1332}, {819,1332}, {260,365}, {819}, {242}, {260,819} are observed and pairwise distinct (15 of 15 pairs) on 1051050 F1 faults",
  window=W0 + " x 35 F1 faults, configuration A")

K("U03-fifth-operator:0082", [2, 3, 5, 7, 11, 13], test="N1.2b",
  result="holds: lane-p faults detected at all X iff p divides d = gcd(M,A), in 6 sisters x 35 faults, 0 partial cells, over 18108090 X (633783150 evaluations)",
  window="full periods lcm(M,a) of 260, 365, 584, 819, 242, 1332")
K("docs-root-01:0064", [2, 3, 5, 7, 11, 13], test="N1.2c",
  result="holds: 1051050 of 1051050 F1 faults refused at the sister-lock gate with all lanes present; admitted 1051050 of 1051050 when the lock ignores the lane and the defect gate is off",
  window=W0 + " x 35 F1 faults")
K("docs-root-01:0062", [2, 3, 5, 7, 11, 13], test="N1.2d",
  result="holds: F2 (register-only) faults refused 42000 of 42000 at the lane gate; admitted 42000 of 42000 when the lane gate ignores the lane",
  window="W1 = 1200 signed values x 35 F2 faults")
K("docs-root-01:0036", [2, 3, 5, 7, 11, 13], test="N1.2d",
  result="holds in W1: with the sister lock ignoring lane p the defect check T03f still refuses 42000 of 42000 F1 faults (V2 admits 0); not observed on all of W0 (D9)",
  window="W1 = 1200 signed values x 35 F1 faults")
K("docs-root-01:0066", [2, 3, 5, 7, 11, 13], test="N1.2d",
  result="recorded: in 6 lifted states (|x| >= 10^9) 210 of 210 lane-p shell faults are refused at the lifted-shell lock even when the sister lock ignores the lane (D7)",
  window="WL = {10^9, -10^9, 10^12, -10^12, 10^30, -10^30} x 35 faults")
K("docs-root-01:0065", [3], test="N1.2a",
  result="holds as arithmetic: the pairwise sister lock 819-1332 is mod gcd(819,1332) = 9 and does not involve the primary tray; a sister-side fault test is not run (D6)",
  window="gcd table of the six sisters")

K("U03-fifth-operator:0098", [3], basis="STATED", test="N1.7",
  result="untested: removes the rho(B_5) = 3 DKAM subcriticality floor; no definition of rho on a lane set in the repository (hypothesis R1 rho = min S gives 3 on {3,5,7,11,13} and 5 after dropping lane 3, arithmetic only)",
  window="read-only repository search")
K("U03-fifth-operator:0099", [5], basis="STATED", test="N1.7",
  result="untested: removes the first Ramanujan congruence lane (test P2)", window="not run in N1")
K("U03-fifth-operator:0099", family="Ramanujan", basis="STATED", test="N1.7",
  result="untested: lane 5 as the first Ramanujan congruence lane (test P2)", window="not run in N1")
K("U03-fifth-operator:0100", [7], basis="STATED", test="N1.7",
  result="untested: removes the central bridge lane (role label; no arithmetic form given)", window="not run in N1")
K("U03-fifth-operator:0102", [13], basis="STATED", test="N1.7",
  result="untested: opens the weight-12 cusp seal dim S_12 = 1 (test P3); the lock part of this node (mod 13 locks on {260, 819}, root order 26) is computed in N1.2b and N1.3",
  window="not run in N1")

# ---------------------------------------------------------------- DAG
dag = []


def N(id_, claim, test, inputs, gate, status, nxt):
    dag.append(dict(id=id_, claim=claim, test=test, inputs=inputs, gate=gate, status=status, next=nxt))


N("D1", "Dropping lane 3 removes the rho(B_5) = 3 DKAM subcriticality floor.", "N1.7",
  "U03-fifth-operator:0098; CRAM-Fluid-Complete.zip (NSTorus/DKAM.lean: degS := 2 < rhoBiotSavart := 3; NSRegularity/DKAM/Stretching.lean: discPrimes [7, 11, 13], resonanceOrder = 7)",
  "pass: a stated definition of rho on a lane set gives 3 on {3,5,7,11,13} and a different value (hypothesis R1: 5) once lane 3 is dropped; fail: the definition gives 3 without lane 3, or not 3 on {3,5,7,11,13}",
  "BLOCKED", "owner states rho on lane sets (which operator, which spectrum); until then R1 stays arithmetic only")
N("D2", "Lane 5 is the first Ramanujan congruence lane.", "P2 (Ramanujan test)",
  "U03-fifth-operator:0099; prime-family attribute: Ramanujan set {5, 7, 11}",
  "pass: test P2 finds the first partition congruence at modulus 5 on the lane list; fail: another lane comes first, or 'first' has no order",
  "PENDING", "read P2's result.json when it exists; add the edge lane 5 - Ramanujan with its basis")
N("D3", "Lane 7 is the central bridge lane.", "P7 (lane roles)",
  "U03-fifth-operator:0100; arithmetic candidate (hypothesis, not in the source): the middle element of {3,5,7,11,13} is 7",
  "pass: a stated definition of 'central bridge' evaluates to lane 7 on S6 and to another lane or none when lane 7 is dropped; fail: it evaluates elsewhere",
  "PENDING", "owner defines the role; the median candidate stays a hypothesis")
N("D4", "Dropping lane 13 opens the weight-12 cusp seal dim S_12 = 1.", "P3",
  "U03-fifth-operator:0102; U03-fifth-operator:0020 (B_12 = -691/2730)",
  "pass: test P3 ties prime 13 = 12 + 1 to dim S_12 = 1 by a stated computation; fail: no such tie in the window",
  "PENDING", "read P3's result.json when it exists")
N("D5", "The root orders lost with a dropped lane are restored when a sister that guards that lane is part of the read.", "future test (transduction with a covering sister)",
  "N1.3 lost cells; guard sets {2: 260,584,242,1332; 3: 819,1332; 5: 260,365; 7: 819; 11: 242; 13: 260,819}",
  "pass: for each lost cell (q, n) the fibres of (remaining lanes + one sister reading that guards q) are constant in x mod n; fail: some cell stays lost although a guarding sister is present, or a cell is restored by a sister that does not guard q",
  "PENDING", "build the exhaustive fibre test over x in [0, lcm(M, sister)) with a mutant sister that does not guard q")
N("D6", "Pairwise sister locks outlive a dropped primary lane (for example the 819-1332 lock mod 9 detects a lane-3 fault on the sister side).", "future test (sister-side faults)",
  "N1.2a pairwise gcd table (819-1332: 9; 260-819: 13; 365-584: 73)",
  "pass: a fault placed on one sister reading is refused by the pairwise lock exactly when the fault is not divisible by the pairwise gcd; fail: any miss",
  "PENDING", "run the sister-side fault sweep (6 sisters x faults) with the pairwise gate on and off")
N("D7", "The lane-ignored sister lock is still refused in lifted states (lifted-shell lock).", "N1.2d (recorded window WL)",
  "N1.2d WL record: 210 of 210 refused at T05-lifted for V1 and V2",
  "pass: in every lifted rung tested, every lane-p shell fault is refused by some gate when the sister lock ignores lane p; fail: any admitted",
  "PENDING", "no gate was preregistered for WL (recorded, not predicted); widen to rungs P_1, P_2 with a registered gate")
N("D8", "Lane 1 is the event/epoch tag (SameSource/event binding).", "N1.5a, N1.5b",
  "docs-root-01:0043 (the module header calls it Claude's reading of 'hook Lane 1'); U03-fifth-operator:0096",
  "pass: the owner confirms that Lane 1 = event/epoch tag, or states another role the O8 tests then run against; fail: the owner states a different role",
  "PENDING", "owner confirmation; the binding tests N1.5 stay valid as tests of the module as implemented")
N("D9", "With the sister lock ignoring lane p and the defect gate kept (V2), no lane-p shell fault is admitted anywhere in W0.", "future test (V2 over W0)",
  "N1.2d: V2 admitted 0 of 42000 in W1",
  "pass: V2 admits 0 of 1051050 over W0, every refusal at gate 4 (T03f); fail: any admitted (then report the first)",
  "PENDING", "run V2 over all of W0 (about one minute) as test N1b or inside a later phase")
N("D10", "Faults in two lanes at once: the failing-sister set is the union of the single-lane sets, so two-lane faults can alias a single lane (for example lanes 3 and 7 on A look like lane 3).", "future test (two-lane faults)",
  "N1.2b: detection iff p divides d; union argument by CRT",
  "pass: for all 15 lane pairs and all fault pairs on a window, the observed failing set equals the union of the two single-lane sets; fail: any difference",
  "PENDING", "run the pair sweep (35 x 30030 x pairs) with a mutant that drops one lane from the union")
N("D11", "What the source's 'mod 11/121 lock on {242}' refers to.", "none runnable (owner clarification)",
  "N1.2a: primary lock of 242 is mod gcd(M,242) = 22; reduced modulus 242/22 = 11; 121 divides 242 but no lock modulus in the schedule is 121 (M is squarefree)",
  "pass: the owner names a quantity of the schedule that is 121 and a test can compute it; fail: no such quantity exists",
  "PENDING", "ask the owner; until then the lock is reported as mod 22 (mod 11 after dropping lane 2)")

# ---------------------------------------------------------------- frictions
fr = [
    "FRICTION: the test ids T01..T49 (T21, T05, T04, T32, T30) belong to a ledger that is not in this repository (git grep 'T21' finds only a timestamp inside a URL); the statements themselves were tested, not the ledger's runs.",
    "FRICTION: the brief says p in S6 for N1.1; the source's Phase 1 lists lanes {1, 2, 3, 5, 7, 11, 13}. The source's '210,210 checks in T21' equals 7 x 30,030: six lane rows plus the Lane-1 row, which is degenerate (dropping the modulus-1 lane leaves 30,030 distinct tuples, fibre size 1). Reproduced as 6 x 30,030 + 30,030 = 210,210, a count of checks and not a measurement of the source's own run.",
    "FRICTION: 'mod 3/9 locks on {819, 1332}': the primary locks are mod gcd(M,819) = 273 and mod gcd(M,1332) = 6 (M is squarefree, so lane 3 enters as mod 3); 9 occurs only as the pairwise sister lock gcd(819,1332) = 9. 'mod 11/121 lock on {242}': the primary lock is mod gcd(M,242) = 22; 121 divides the sister's own modulus 242 = 2 x 11^2 but is not a lock modulus anywhere in the schedule. Stated as mod 3 and mod 11 (primary) with 9 as the pairwise lock; D11 asks the owner what 121 refers to.",
    "FRICTION: 'ADMITTED with the lane removed' holds for the sister-lock gate taken alone (V1: 1051050 of 1051050) and for the primary-lane register gate taken alone (V3: 42000 of 42000), not for the whole admission: the defect check T03f is lane-agnostic and still refuses all 42000 W1 faults when only the lock ignores lane p (V2). All counts are reported; none was changed.",
    "FRICTION: 'a foreign 30,030 spliced silently into a 0 event' is silent only at the primary tray (X + 30030 has the same residues: S-C, 1500 of 1500 admitted without the binding). At coprime sister readings the foreign value differs and T03f (7500) or the pairwise lock (3000) refuses all 10500 without the binding.",
    "FRICTION: the contract header calls Lane 1 = event/epoch tag 'Claude's reading of hook Lane 1'; the Lane-1 to O8 edge is therefore the module's reading, tested here as implemented (N1.5); owner confirmation is D8.",
    "FRICTION: the contract has no S6-minus-p mode: State.admit with a primary lane register absent raises KeyError (6 of 6 lanes), and Config refuses a schedule that leaves a lane unguarded (missing [7] without sister 819, missing [11] without sister 242). Lane-removed states were built as copies of the admission (mutants) in the test directory, never as a configuration; the module and the basis are unchanged.",
    "FRICTION: the contract's refusal text names only the first failing sister, so it cannot separate lanes (lanes 2, 5, 13 print 'sister 260 out of lock mod 130'; lanes 3, 7 print 'sister 819 out of lock mod 273', with and without 1332); lane separation uses the full failing set (the module's own lock expression evaluated for every sister), not the message.",
    "FRICTION: the repository's DKAM material is the Navier-Stokes DKAM subcriticality (CRAM-Fluid-Complete.zip: deg S = 2 < rho, with rho a Biot-Savart exponent 3 in one development and min{7,11,13} = 7 in another); neither defines rho on the lane set {3,5,7,11,13}, so the 'rho(B_5) = 3 floor' is BLOCKED and not tested.",
    "FRICTION: the brief's `grep -ril dkam /home/user/Theory-of-the-One` (run after the recorded run, outside run.py) lists the archive and a git pack file; run.py used `git grep -il dkam` plus an in-memory zipfile scan, whose output is in out.txt.",
]

res = dict(tid="N1", title="Phase 1: sequential atom removal (drop one lane at a time) as negative controls, with the 1332 localization control",
           run_kind="CRAM run", prereg_sha256=sha, criteria=crit, connections=conns, dag=dag, frictions=fr)
json.dump(res, open(D + "/result.json", "w"), indent=1)
with open(CONN, "w") as f:
    for c in conns:
        f.write(json.dumps(dict(tid="N1", **c)) + "\n")
print("criteria", len(crit), "connections", len(conns), "dag", len(dag), "frictions", len(fr), "sha", sha)
