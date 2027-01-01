import json, re, hashlib, sys
S = "/tmp/claude-0/s/331309591101/scratchpad"
D = S + "/tests/N5"
out = open(D + "/out.txt", encoding="utf-8", errors="replace").read()
meta = json.load(open(D + "/run_meta.json"))
sha = hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest()

summ = {}
for line in out.splitlines():
    m = re.match(r"^NODE (\S+) (PASS|FAIL|BLOCKED\(.*?\)) \| (.*)$", line)
    if m:
        summ[m.group(1)] = (m.group(2), m.group(3))
assert len(summ) == 15, len(summ)

LANES6 = ["2", "3", "5", "7", "11", "13"]
W_STD = "W0 = [0, 30,030); W1 = -450,870,420 + 30,029 i; W2 = -2,000,000,000 + 133,333 i (30,030 points each); W3 = 0 and +-10^n, n = 9..57 step 3 (35 points): 90,125 states per configuration"

crit_defs = [
 ("N5.1a", "Every authentic written state is admitted by the phase locks of the contract (primary lanes against the shell, sister s = r mod d, pairwise s_i = s_j mod gcd, lifted-pair lock) in configuration A (sisters 260, 365, 584, 819, 242) and B (A + 1332); a +1 mutant of any A sister reading is flagged by an independent re-check of the locks.",
  ["U05-fifth2-offbyone:0053", "U03-fifth-operator:0082", "docs-root-01:0035", "U05-fifth2-offbyone:0056"],
  "configs A and B; " + W_STD + " (66,824 unlifted with 14 / 15 readings, 23,301 lifted with 17 / 18); mutant +1 on the five A sisters at all 30,030 addresses (150,150)",
  "Recorded: the source's R = 9,636 and L = 289,369,080 for schedule A equal lcm(a/d) and lcm(a) computed here; the contract's cfg.R printed at setup (8,689,753,462,764) equals 9,636 x 30,031 x 30,029, because the contract also folds the two star readings into R."),
 ("N5.1b", "Fail closed: every wrong sister reading is refused by the contract, and the gate that refuses it first (primary lock s = r mod d, pairwise lock, defect check T03f) follows the closed form a - a/d, a/d - a/L, a/L - 1 per address and sister (L = lcm of d and the pairwise gcds); a lock-only admission (T03f removed) admits exactly the defect-only faults.",
  ["U03-fifth-operator:0082", "docs-root-01:0035", "docs-root-01:0344", "U05-fifth2-offbyone:0053"],
  "configs A and B; +-1 on every sister reading of 90,090 addresses (W0, W1, W2) through the contract: 900,900 (A) / 1,081,080 (B) mutants; every delta in [1, a-1] on 596 addresses through the contract: 1,349,940 (A) / 2,143,216 (B) faults; independent numpy oracle with every delta on 90,090 addresses: 204,053,850 (A) / 323,963,640 (B) faults; MUTANT_LockOnly on the 596 addresses",
  "Per address (A / B): 1,889 / 2,999 faults refused at the primary lock, 363 / 550 at the pairwise lock, 13 / 47 at the defect check, of 2,265 / 3,596. admit() exits at its first failing gate, so masking between gates is not measured (DAG N5-D7)."),
 ("N5.1c", "The source's T32 / T05 counts (549,120 locked faults caught and 952,380 unlocked faults missed, 1.50M checks; 67,995 of 67,995 inauthentic pairs rejected across 26,461,631 checks) can be reproduced from a stated experiment.",
  ["U03-fifth-operator:0082"],
  "one git grep (fixed strings, whole words) at HEAD of the scratch clone over the tracked files and a scan of the 10 uploaded texts, 19 tokens; no experiment was run",
  "What holds: 549,120 + 952,380 = 1,501,500 = 30,030 x 50, consistent with '1.50M'; 26,461,631 is consistent with '26.46M'. Not observed: any definition of the universe, fault model or schedule behind the counts; the only repo hits for the bare number 67995 are file-size columns of scanned-page CSVs. Next: the owner supplies the T32 / T05 script or its fault model (DAG N5-D1, N5-D2); N5.1d is the tester's own lock-detection experiment and is not fitted to these numbers."),
 ("N5.1d", "A sister's lock detects a lane-p fault iff p divides gcd(M, a) (the T32 reading), tested on the tester's own fault model: every single-lane fault of the primary reading (35 per address, 1,051,050 over [0, 30,030)); removing or isolating a guard lane shows the miss counts; the full contract still refuses every fault; the six lanes have distinct failing-sister signatures.",
  ["U03-fifth-operator:0082", "U03-fifth-operator:0108", "U03-fifth-operator:0113", "U03-fifth-operator:0093"],
  "faults r' = (x + t*M/p) mod M, t in [1, p-1]: predicate over all 30,030 addresses (1,051,050 faults) for every configuration; contract exhaustive on A (30,030 addresses), stride-7 sample of 4,290 addresses (150,150 faults) on B and on the negative-control configurations A-242, A-819, lone 242, lone 11, lone 121 (built by bypassing gate 3, measurement only; the real gate 3 refuses each)",
  "The defect-only variant (T03f with the P-1 witness, locks removed) admitted 0 faults in every configuration, so the locks are not the only guard of lane faults; MUTANT_NoWitness (no P-1 reading) admitted 107,250 of 150,150 faults on lone 11 and 0 elsewhere. T30 calibration: a lone lane-11 check misses 750,750 of 1,051,050 (source: 750,750). The source's own T32 counts are N5.1c (BLOCKED)."),
 ("N5.1e", "Inauthentic pairs (r, s) in Z/u x Z/v (s not congruent to r mod gcd(u, v)) are exactly the pairs realised by no integer; the pairwise-gcd criterion is exact for families of readings (generalized CRT).",
  ["U05-fifth2-offbyone:0053", "docs-root-01:0342", "docs-root-01:0344", "U03-fifth-operator:0082"],
  "exhaustive: 77 x 143; the ten pairs of the sisters of A; (M, a) for a in 242, 260, 365, 584, 819; the families (4, 6, 10, 12), (6, 10, 15), (12, 18, 20), (30, 31, 4, 6, 10, 12)",
  "Inauthentic pairs per sister pair of A: (260, 365) 75,920; (260, 584) 113,880; (260, 819) 196,560; (260, 242) 31,460; (365, 584) 210,240; (584, 242) 70,664; 698,724 over the ten pairs. The source's 67,995 inauthentic pairs over 26,461,631 checks is not reproduced (N5.1c)."),
 ("N5.2", "Lane 2 parity: every even sister reading keeps the parity of the primary reading (g = r_sis mod 2) over its whole joint period; odd sisters do not; with no lane-2 guard a parity flip passes the locks and is refused only by the defect check.",
  ["U05-fifth2-offbyone:0057", "U03-fifth-operator:0097"],
  "joint periods lcm(M, a) = 60,060 (260), 8,768,760 (584), 330,330 (242), 6,666,660 (1332), exhaustive; State objects on 90,125 points x configs A and B; parity flip x + 15,015 at 30,030 addresses in three guarded configurations and one unguarded one (365, 819)",
  "Not tested here: the half-period compare_bit attributed to lane 2 (its source is not in the repo, only a NINE65 CODE_TRACE.md citation: DAG N5-D5) and the 'even root orders {6, 10, 14, 22, 26}' of rid U03-fifth-operator:0097. Mutants shown failing: the parity predicate on the odd sisters 365 (1,096,095 of 2,192,190) and 819 (45,045 of 90,090)."),
 ("N5.3", "Lane 11 sheet index k = 6(s - r0) mod 11 (s = x mod 11, r0 = x mod 2730) equals x // 2730 on all 30,030 states, and the contract's sheet11() agrees (T04).",
  ["U03-fifth-operator:0021", "U05-fifth2-offbyone:0058", "U05-fifth2-offbyone:0185", "U05-fifth2-offbyone:0027", "U04-prime-family:0036", "U04-prime-family:0035", "U06-briefing-cascade:0061", "docs-root-01:0076"],
  "all 30,030 addresses of [0, 30,030) exhaustive; State.sheet11() also on W1, W2, W3 (30,030 + 30,030 + 35 points)",
  "U04-prime-family:0035 (Prop. 3.2) prints k = (r - s) mod 11 'since 2730 = -1 mod 11'; 2730 = 2 (mod 11), and that form equals k only on the 2,730 addresses with k = 0. The corrected form is the one tested (friction)."),
 ("N5.4", "The 22-state 2/11 hook tray S = b_2 + 2 j_11 (mod 22) is x mod 22 under the reading b = x mod 2, j = 6(s - b) mod 11 (s = x mod 11), and sister 242 (d = 22) carries it.",
  ["U05-fifth2-offbyone:0059"],
  "[0, 22) for the bijections; W0, W1, W2, W3 (90,125 points) for S = x mod 22; the joint period [0, 330,330) of M and 242 for the sister; 241 deltas on sister 242 (all addresses for the lock predicate, 298 addresses through the contract)",
  "The source does not define b_2 and j_11 and the id T08c is not in the repo (DAG N5-D3); the tested reading is the formula in the repo's cram_skill_v2/prerun_checks.py (A7, 22/22). Mutants shown failing: S_bad = (b + j) mod 22 has 12 values; H1 (j = x mod 11) equals x mod 22 on 2 of 22 residues; H2 (j = the 2730 x 11 sheet index) gives 11 distinct S values in each class."),
 ("N5.5a", "The SD-11 anchor tuple {11^6, 13, 17, 19} has product 7,438,784,639, its moduli are pairwise coprime, gcd(M, product) = 143, and the SD-11 Sector {0, 1, 3, 4, 5, 9} is the set of squares mod 11.",
  ["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"],
  "exact integer arithmetic; trial-division factorisation; squares of 0..10 mod 11",
  "Prior art in the repo: D9_factor_table.csv (open-nodes-2026-12-26/d9-codex-numbers) lists 11^6 = 1,771,561 and the product 7,438,784,639 = 11^6*13*17*19 by trial division; cram_skill_v2/prerun_checks.py prints the squares mod 11."),
 ("N5.5b", "The phase-lock / SD-11 check E-X4 (nnp_arrow_scale.py, NNP-Markov 1.3) rejects wrap-around replays.",
  ["U03-fifth-operator:0051", "U03-fifth-operator:0055", "U05-fifth2-offbyone:0080", "U05-fifth2-offbyone:0085"],
  "git grep at HEAD and the uploaded texts for 'E-X4' and 'nnp_arrow'",
  "What holds: nothing is observed, the implementation is not in the repo. Next: the owner supplies nnp_arrow_scale.py (DAG N5-D4); N5.5c tests what the four readings can and cannot separate without it."),
 ("N5.5c", "The SD-11 tuple separates integers closer than Sigma = 7,438,784,639 and cannot separate integers that differ by a multiple of Sigma; the contract separates replays by (source, event) binding, not by this signature.",
  ["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"],
  "2,000 seeded points in [-10^12, 10^12] (LCG seed 20261230) x j in {1, 2, 3, 210, 10^6, -1} = 12,000 pairs; 100,000 seeded pairs with 0 < delta < Sigma (seed 77); exhaustive scaled analogue {121, 13, 17, 19} on [0, 508,079) and the non-coprime mutant {121, 143, 17, 19} on [0, 5,588,869); contract config D with x0 = 12,345 and x0 + 210*Sigma",
  "What holds: x and x + j*Sigma agree on all four moduli (indistinguishable replays) and the control +1 never agrees; the readings mod 30,031 and 30,029 separate every pair. Not observed: any rejection of a replay at a multiple of Sigma by the signature alone (the forged-tag splice is admitted). The separation for deltas below Sigma is sampled (100,000 pairs), not exhaustive; the source's E-X4 is BLOCKED (N5.5b)."),
 ("N5.6a", "Defect equation: inside [0, M*A_ADJ), with A = 30,031 and kappa = (g - s) mod M, kappa = floor(x/A) and D_a = (r_a - s - A*kappa) mod a = 0 for every modulus a; outside, D without the winding E = floor(x/(M*A)) equals M*A*E mod a, and with E it is 0.",
  ["U05-fifth2-offbyone:0062", "U05-fifth2-offbyone:0063", "U03-fifth-operator:0087", "docs-root-01:0067"],
  "exhaustive over all 901,830,930 x of [0, M*A_ADJ) (two processes, 902 chunks of 1,000,000) for the views 30,029, 23, 37, 584; contract config C on W0, W1, W2, W3 (90,125 states); outside-window sample of 33,065 states x 12 moduli = 396,780 checks",
  "Mutants shown failing: sign-flipped kappa (D != 0 for 901,770,868 / 862,610,444 / 877,445,758 / 898,707,706 of the x on the four views, equal to the closed form), adjacent reading +-1 (100%), D without E (302,527 of 396,780 checks nonzero), wrong sign of E (285,981). Inside W0 every kappa is 0, so the contract-level sign-flip mutant is vacuous there and is exercised on W1, W2, W3."),
 ("N5.6b", "Off-by-one mutants are flagged: for config C, +-1 on each of 23, 37 (sisters), 17, 19 (extension lanes), 30,031 (adjacent) and 30,029 (low) is refused in 100% of 1,081,500 mutants; the locks cannot see a d = 1 reading, so T03f is the first failing gate (the adjacent reading of a lifted state is refused earlier by the lifted-pair lock); foreign-source splices are refused at O8.",
  ["docs-root-01:0084", "docs-root-01:0083", "docs-root-01:0066", "docs-root-01:0067", "U05-fifth2-offbyone:0064", "docs-root-01:0344"],
  "config C on W0, W1, W2, W3 (90,125 states x 6 readings x 2 signs = 1,081,500 mutants); O8 splices on W0 (30,030 x 6 = 180,180)",
  "The preflight's own T03f control on config C caught 12,678/12,678. MUTANT_LockOnly (T03f removed) admits 1,034,898 of the 1,081,500 mutants: T03f is the only guard of the d = 1 readings and of the unlifted adjacent reading."),
 ("N5.6c", "The star lifts before X reaches M*A_ADJ: the first lifted x is +450,900,450 = 15,015*M and -450,870,421 = -15,014*M - 1, both inside (-M*A_ADJ, M*A_ADJ); boundary points are admitted and read back exactly; step_add agrees with ingest; a copy without the lift (MUTANT_NoLift) fails beyond the first window.",
  ["docs-root-01:0066", "docs-root-01:0067", "U05-fifth2-offbyone:0062"],
  "bisection on [-M*A_ADJ, M*A_ADJ] through State.ingest (30 and 29 calls); 12 boundary points x 6 step sizes (72 steps); W2 (30,030 points) and W3 (35 points) for MUTANT_NoLift",
  "The first rung's signed window is [-450,870,420, 450,900,449], 901,770,870 integers, 60,060 = 2M fewer than M*A_ADJ = 901,830,930, and asymmetric; 'the window [0, M*A_ADJ)' is the range of the unsigned defect identity, not where the contract stops lifting. MUTANT_NoLift first failures: +450,915,465 (the defect check aliases: refused) and -450,900,451 (the boundary read aliases: admitted but misread)."),
 ("N5.6d", "Counts near the source's T03f '26,040 of 26,040' and T03d '24,000 checks / 3,576 of 6,000 samples': in a toy (M, A) = (30, 31) with views 4, 6, 10, 12 the defect check flags every wrong value of every view and no authentic check; on the tester's own 12 moduli D = 0 inside [0, M*A_ADJ) and, outside, D without E is M*A*E mod a and D with E is 0.",
  ["U05-fifth2-offbyone:0063", "U05-fifth2-offbyone:0064", "U03-fifth-operator:0087"],
  "toy: 930 states x 4 views (3,720 authentic checks, 26,040 wrong values); analogue: 2,000 seeded states (seed 5601) x 12 moduli inside, 6,000 states with E = +-1..+-6 (seed 5602) x 12 moduli outside",
  "The toy parameters and the 12 moduli are the tester's own, because the sources give none: 26,040 = 930 x 28 and 3,720 = 930 x 4 hold by construction and are not evidence about the source's own T03f / T03d experiments. The source's 3,576 of 6,000 samples is not reproduced (its sample is not given, DAG N5-D6): our 6,000 outside states give a nonzero D without E in 6,000 of 6,000 states (67,000 of 72,000 checks), so the fraction depends on the sample."),
]
criteria = []
for cid, claim, rids, window, note in crit_defs:
    st, obs = summ[cid]
    criteria.append({"id": cid, "claim": claim, "rids": rids, "status": st, "window": window, "observed": obs, "note": note})

conns = []
def conn(rid, edge, basis, test, result, window, note=None):
    d = {"tid": "N5", "rid": rid, "edge": edge, "basis": basis, "test": test, "result": result, "window": window}
    if note:
        d["note"] = note
    conns.append(d)

W_JP = "joint periods lcm(M, a) exhaustive; State objects on W0..W3 (90,125 points) for configs A and B"
conn("U05-fifth2-offbyone:0057", {"lanes": ["2"]}, "COMPUTED", "N5.2",
     "holds for the parity alignment g = r_sis (mod 2): every even sister (260, 584, 242, 1332) keeps the parity of x over its whole joint period (60,060 / 8,768,760 / 330,330 / 6,666,660 states, 0 disagreements) and through State objects", W_JP,
     "odd sisters 365 and 819 do not carry the parity (the parity predicate fails on 1,096,095 of 2,192,190 and 45,045 of 90,090 states)")
conn("U05-fifth2-offbyone:0057", {"lanes": ["2"]}, "STATED", "N5.2",
     "untested: the residue-native half-period compare_bit hosted by lane 2", "git grep at HEAD: compare_bit appears only as a NINE65 CODE_TRACE.md citation", "BLOCKED(source not in repo), DAG N5-D5")
conn("U03-fifth-operator:0097", {"lanes": ["2"]}, "COMPUTED", "N5.2",
     "holds for the parity-lock part of 'Drop Lane 2': with no lane-2 guard (sisters 365, 819) a parity flip x + 15,015 is admitted by the locks at 30,030 of 30,030 addresses and refused only by the defect check; each of 260, 584, 242 alone refuses it at T05; the real gate 3 refuses the unguarded configuration",
     "30,030 addresses, four configurations", "the 'even root orders {6, 10, 14, 22, 26}' part is not tested here")
for rid in ("U03-fifth-operator:0021", "U05-fifth2-offbyone:0058", "U05-fifth2-offbyone:0185", "U04-prime-family:0036", "U06-briefing-cascade:0061", "docs-root-01:0076"):
    conn(rid, {"lanes": ["11"]}, "COMPUTED", "N5.3",
         "holds: k = 6(s - r0) mod 11 = x // 2730 on all 30,030 addresses; State.sheet11() agrees; the inverse s = (2k + r0) mod 11 holds; the wrong forms (r0 - s), (s - r0), 6(r0 - s) are wrong on 27,300 of 30,030",
         "all 30,030 addresses of [0, 30,030); State.sheet11() also on W1, W2, W3 (0 disagreements)")
conn("U05-fifth2-offbyone:0027", {"lanes": ["11"]}, "COMPUTED", "N5.3",
     "holds for 2,730 = 2 (mod 11), not divisible by 11, with inverse 6; dim S_10 = 0 is untested here", "arithmetic mod 11, own extended Euclid and pow(2730, -1, 11)")
conn("U04-prime-family:0035", {"lanes": ["11"]}, "COMPUTED", "N5.3",
     "the printed form k = (r - s) mod 11 does not hold: 2,730 = 2 (mod 11), not -1, and the form equals k only on the 2,730 of 30,030 addresses with k = 0; the corrected k = 6(s - r0) mod 11 holds on all 30,030", "all 30,030 addresses", "friction: Prop. 3.2 slip")
LANE_FAULTS = {"2": (30030, "{242, 260, 584, 1332}"), "3": (60060, "{819, 1332}"), "5": (120120, "{260, 365}"), "7": (180180, "{819}"), "11": (300300, "{242}"), "13": (360360, "{260, 819}")}
NC = {"2": "lone lane-11 check misses all 30,030", "3": "A without 819 misses all 60,060", "5": "lone 242 misses all 120,120", "7": "A without 819 misses all 180,180", "11": "A without 242 misses all 300,300", "13": "lone 242 misses all 360,360"}
for p in LANES6:
    nf, sig = LANE_FAULTS[p]
    conn("U03-fifth-operator:0082", {"lanes": [p]}, "COMPUTED", "N5.1d",
         "holds as 'detects lane-p faults iff p | d': the %s single-lane faults of lane %s are seen by the lock of exactly the sisters with %s | gcd(M, a), %s (config B; 1332 dropped in A); schedules A and B miss 0 of 1,051,050; negative control: %s" % (format(nf, ","), p, p, sig, NC[p]),
         "all 30,030 addresses x every fault value of lane %s (predicate); contract: A exhaustive, others stride 7 (4,290 addresses)" % p)
conn("U03-fifth-operator:0108", {"lanes": ["2", "11"]}, "COMPUTED", "N5.1d",
     "holds for sister 242 alone: its lock sees every fault of lanes 2 and 11 (30,030 and 300,300) and, in the lone-242 configuration, misses 60,060 / 120,120 / 180,180 / 360,360 of the faults of lanes 3 / 5 / 7 / 13 (all of them); sister 121 alone sees lane 11 only",
     "predicate over all 30,030 addresses x 35 faults (1,051,050)", "'100% on lanes 2 and 11 vs 0% on {3, 5, 7, 13}' of Test 2B corresponds to 242, not to 121")
conn("U03-fifth-operator:0113", {"family": "pairwise sister locks of the six-sister schedule (agenda Test 3B)"}, "COMPUTED", "N5.1d",
     "holds: the distinct non-trivial pairwise gcds of {260, 365, 584, 819, 242, 1332} are 2, 4, 5, 9, 13, 73, the list the source gives (mod 4, 9, 13, 5, 2, 73)", "six sisters, all 15 pairs",
     "the mod 9 lock exists only with 1332 (gcd(819, 1332) = 9); the five sisters alone give 2, 4, 5, 13, 73")
conn("U03-fifth-operator:0093", {"lanes": LANES6}, "COMPUTED", "N5.1d",
     "holds (config B): the failing-sister signatures of lanes 2, 3, 5, 7, 11, 13 are {242, 260, 584, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819}, pairwise distinct and the same for every fault value tested; in config A (1332 dropped) lanes 3 and 7 both give {819}",
     "contract readings at 4 addresses (0, 1, 12,345, 30,029) x every fault value, configs A and B")
conn("U05-fifth2-offbyone:0056", {"lanes": LANES6}, "COMPUTED", "N5.1d",
     "holds for 'locks all six primary lanes': schedule A misses 0 of 1,051,050 single-lane faults at the locks; R = lcm(a/d) = 9,636 and L = lcm of the five sisters = 289,369,080 as printed", "all 30,030 addresses; arithmetic printed in N5.1a")
SIS_LANES = {"260": ["2", "5", "13"], "365": ["5"], "584": ["2"], "819": ["3", "7", "13"], "242": ["2", "11"], "1332": ["2", "3"]}
SIS_RES = {
    "260": "d = 130: of the 259 wrong values per address 258 are refused at the primary lock, 1 at the pairwise lock, 0 at the defect check",
    "365": "d = 5: of 364 wrong values per address 292 / 72 / 0 are refused at the primary lock / pairwise lock / defect check",
    "584": "d = 2: of 583 wrong values per address 292 / 290 / 1",
    "819": "d = 273: of 818 wrong values per address 816 / 0 / 2 (config A) and 816 / 2 / 0 (config B)",
    "242": "d = 22: of 241 wrong values per address 231 / 0 / 10",
    "1332": "d = 6 (config B): of 1,331 wrong values per address 1,110 / 185 / 36",
}
for a in ("260", "365", "584", "819", "242", "1332"):
    conn("docs-root-01:0035", {"lanes": SIS_LANES[a]}, "COMPUTED", "N5.1b",
         "holds: every wrong reading of sister %s is refused (0 admitted); lock modulus %s" % (a, SIS_RES[a]),
         "contract: every delta on 596 addresses and +-1 on 90,090 addresses; numpy oracle: every delta on 90,090 addresses")
conn("U03-fifth-operator:0082", {"family": "T05 / T32 counts: 549,120 caught, 952,380 missed (1.50M checks); 67,995 of 26,461,631 pairs"}, "STATED", "N5.1c",
     "untested", "no experiment definition found at HEAD of the repo or in the uploads", "BLOCKED(experiment not located), DAG N5-D1, N5-D2")
conn("U05-fifth2-offbyone:0053", {"lanes": LANES6}, "COMPUTED", "N5.1e",
     "holds: a pair is realised by one integer iff s = r (mod d), exhaustively for (M, a) with a in 242, 260, 365, 584, 819 (0 admitted-inauthentic, 0 rejected-authentic) and for the ten sister pairs of A; the mutants d/q and d*q fail",
     "exhaustive over every pair of residues")
conn("docs-root-01:0342", {"lanes": LANES6}, "COMPUTED", "N5.1e",
     "holds by brute force on four families: (4, 6, 10, 12) 60 of 60, (6, 10, 15) 30 of 30, (12, 18, 20) 180 of 180, (30, 31, 4, 6, 10, 12) 1,860 of 1,860 realised tuples are exactly the pairwise-gcd-consistent ones; the class is unique mod the lcm", "exhaustive over every tuple of residues of each family")
conn("docs-root-01:0344", {"lanes": ["M"], "family": "d = 1 readings (coprime sisters 23, 37; extension lanes 17, 19; 30,031; 30,029)"}, "COMPUTED", "N5.6b",
     "holds: a coprime reading has no lock; its off-by-one is caught by T03f only (MUTANT_LockOnly admits all 180,250 mutants of each of 23, 37, 17, 19 and 30,029) and a foreign source by the O8 binding (180,180 splices refused)", "config C on W0..W3 (90,125 states)")
conn("U05-fifth2-offbyone:0059", {"lanes": ["2", "11"]}, "COMPUTED", "N5.4",
     "holds under the reading j = 6(s - b) mod 11: S = x mod 22 on 90,125 points, 22 distinct (x mod 2, x mod 11) pairs on [0, 22), sister 242 mod 22 equals S on all 330,330 x of the joint period, 231 of the 241 sister-242 deltas are refused at the mod-22 lock and the 10 multiples of 22 pass it and are refused at T03f",
     "[0, 22); W0..W3; [0, 330,330); 241 deltas", "b_2 and j_11 are not defined in the source and T08c is not located (DAG N5-D3)")
conn("U05-fifth2-offbyone:0060", {"lanes": ["11", "13"], "family": "SD-11 anchor tuple {11^6, 13, 17, 19} (17 and 19 are extension lanes)"}, "COMPUTED", "N5.5a",
     "holds for the arithmetic: product 7,438,784,639 = 11^6*13*17*19, pairwise coprime, gcd(M, product) = 143, lcm(M, product) = 210*product", "exact arithmetic")
conn("U05-fifth2-offbyone:0060", {"lanes": ["11", "13"], "family": "SD-11 anchor tuple {11^6, 13, 17, 19} (17 and 19 are extension lanes)"}, "COMPUTED", "N5.5c",
     "not observed for period-wrap replays: x and x + j*Sigma agree on all four moduli (12,000 of 12,000 seeded pairs), so the signature alone does not separate replays at multiples of Sigma = 7,438,784,639; pairs closer than Sigma differ (100,000 of 100,000 sampled; exhaustive on the scaled analogue); the contract separates replays through the (source, event) binding",
     "seeded samples and the exhaustive scaled analogue {121, 13, 17, 19}; config D contract", "next test: the owner's E-X4 (DAG N5-D4)")
conn("U05-fifth2-offbyone:0061", {"lanes": ["11"]}, "COMPUTED", "N5.5a",
     "holds: the squares mod 11 are {0, 1, 3, 4, 5, 9}", "x in 0..10")
conn("U03-fifth-operator:0051", {"lanes": ["11", "13"], "family": "E-X4 phase-lock / SD-11 check"}, "STATED", "N5.5b",
     "untested", "git grep at HEAD and the uploads", "BLOCKED(source not in repo: nnp_arrow_scale.py), DAG N5-D4")
DEF_EDGE = {"lanes": LANES6, "family": "defect equation on the star pair (M, M + 1): the lanes enter through the shell reading g = x mod M"}
conn("U05-fifth2-offbyone:0062", DEF_EDGE, "COMPUTED", "N5.6a",
     "holds: inside [0, M*A_ADJ) kappa = (g - s) mod M = floor(x/A) for all 901,830,930 x and D_a = 0 on the views 30,029, 23, 37, 584; the sign-flipped kappa and the adjacent reading +-1 give D != 0", "exhaustive over [0, 901,830,930); config C on 90,125 states")
conn("U03-fifth-operator:0087", DEF_EDGE, "COMPUTED", "N5.6a",
     "holds for the defect equation: D_a = 0 inside the window, D without the winding E equals M*A*E mod a outside (nonzero in 302,527 of 396,780 sampled checks), D with E = 0; the T03f '26,040 mutants' count is not reproduced (parameters not given)", "exhaustive window; 33,065-state outside sample")
conn("U05-fifth2-offbyone:0063", DEF_EDGE, "COMPUTED", "N5.6d",
     "holds for the tester's own 12 moduli: 2,000 states x 12 moduli = 24,000 checks inside [0, M*A_ADJ), 0 nonzero; the source's 12 moduli are not given", "2,000 seeded states (seed 5601)")
conn("U05-fifth2-offbyone:0064", DEF_EDGE, "COMPUTED", "N5.6d",
     "untested as the source's experiment (no parameters given); in the toy (30, 31) with views 4, 6, 10, 12 every wrong value of every view is flagged (26,040 of 26,040, by construction) and no authentic check is (0 of 3,720)", "toy, 930 states")
conn("docs-root-01:0067", DEF_EDGE, "COMPUTED", "N5.6c",
     "holds: the defect check on the active pair (P, P + 1) with signed kappa passes at 12 boundary points around the lift thresholds and +-M*A_ADJ, and on 90,125 window states; the pair lifts at +450,900,450 and -450,870,421", "bisection; 12 boundary points; W0..W3")
conn("docs-root-01:0066", DEF_EDGE, "COMPUTED", "N5.6b",
     "holds: the lifted-pair lock refuses the adjacent reading +-1 of all 23,301 lifted states (46,602 mutants) at T05, unlifted states are refused at T03f", "config C on W0..W3")
conn("docs-root-01:0084", DEF_EDGE, "COMPUTED", "N5.6b",
     "holds: 1,081,500 +-1 mutants on the d = 1 readings are refused, 0 admitted; the preflight's T03f control on config C caught 12,678/12,678; MUTANT_LockOnly admits 1,034,898 of them", "config C on W0..W3")
conn("docs-root-01:0083", {"family": "Lane 1 (time): SameSource / event binding (O8)"}, "COMPUTED", "N5.6b",
     "holds: 180,180 foreign-source splices of the six d = 1 readings (30,030 x 6) are refused at O8", "config C on W0")
conn("docs-root-01:0083", {"family": "Lane 1 (time): SameSource / event binding (O8)"}, "COMPUTED", "N5.5c",
     "holds: in config D a splice of the 11^6, 17, 19 readings of event 0 into the state of event 1 is refused at O8; with the event tag forged equal the splice is admitted, because the readings are identical (recorded, not a failure)", "config D, x0 = 12,345 and x0 + 210*Sigma")

dag = [
 {"id": "N5-D1", "claim": "T32: 549,120 locked faults caught and 952,380 unlocked faults missed over 1.50M checks (1,501,500 = 30,030 x 50)",
  "test": "re-run the owner's T32 script, or define the fault model (universe, schedule, locked / unlocked split) and reproduce both counts",
  "inputs": "the T32 script or its fault-model definition (not in the repo or the uploads)",
  "gate": "pass: both counts reproduced exactly from the stated model; fail: the first count that differs", "status": "BLOCKED",
  "next": "ask the owner for the script; N5.1d is the tester's own analogue and is not fitted to these numbers"},
 {"id": "N5-D2", "claim": "T05: 67,995 of 67,995 inauthentic pairs rejected across 26,461,631 checks",
  "test": "define the pair universe and the check set that yield 26,461,631 checks and 67,995 inauthentic pairs, then reproduce both",
  "inputs": "the T05 script or its definition (not in the repo or the uploads); N5.1e supplies the exhaustive pair counts for the sister pairs of A and (M, a)",
  "gate": "pass: both counts reproduced; fail: the first count that differs", "status": "BLOCKED",
  "next": "ask the owner; the factorisations 67,995 = 3^2*5*1511 and 26,461,631 = 7*31*197*619 are printed in N5.1c (arithmetic facts only)"},
 {"id": "N5-D3", "claim": "T08c: b_2 and j_11 in S = b_2 + 2 j_11 (mod 22) are the quantities tested in N5.4",
  "test": "locate T08c, or have the owner define b_2 and j_11, and compare with the reading j = 6((S mod 11) - b_2) mod 11 (found in cram_skill_v2/prerun_checks.py, A7)",
  "inputs": "the owner's definition", "gate": "pass: the definition equals the tested reading; fail: it differs, then rerun N5.4 with it as N5.4b", "status": "PENDING",
  "next": "ask the owner for the T08c definition"},
 {"id": "N5-D4", "claim": "E-X4 (nnp_arrow_scale.py, NNP-Markov 1.3) rejects wrap-around replays by the phase-lock / SD-11 check",
  "test": "run the owner's nnp_arrow_scale.py check on multiples of Sigma = 7,438,784,639 and on closer deltas, with and without the event binding",
  "inputs": "nnp_arrow_scale.py (not tracked in the repo)", "gate": "pass: replays at multiples of Sigma are rejected by E-X4 while N5.5c shows the four readings alone cannot; fail: any accepted replay", "status": "BLOCKED",
  "next": "the owner supplies the script"},
 {"id": "N5-D5", "claim": "compare_bit: the residue-native half-period compare attributed to lane 2 works without full period multiplication",
  "test": "run the NINE65 compare_bit implementation on every x of the joint periods of the even sisters and compare with the half-period parity of x",
  "inputs": "compare_bit.rs (only cited in 01_prime_powers/CODE_TRACE.md of the repo)", "gate": "pass: agreement on every x of the joint periods; fail: the first disagreement", "status": "BLOCKED",
  "next": "the owner supplies the source (NINE65_v7 is outside this session's scope)"},
 {"id": "N5-D6", "claim": "T03d: D_a = 0 across 24,000 checks over 12 sister moduli inside the window, and a nonzero D in 3,576 of 6,000 samples outside it without E",
  "test": "obtain the 12 moduli and the 6,000-sample definition and reproduce 24,000 / 0 and 3,576 / 6,000",
  "inputs": "the T03d script or its parameters (not in the repo or the uploads)", "gate": "pass: both counts reproduced; fail: the first count that differs", "status": "PENDING",
  "next": "ask the owner; N5.6d already shows the structure (D = M*A*E mod a without E, 0 with E) on the tester's own sample"},
 {"id": "N5-D7", "claim": "Non-masking admission: admission collects all gate violations without early exit, so extension-lane faults (T09) never mask a T03f defect (Off_by_one.txt, T03f section)",
  "test": "a patched copy of admit() that collects every failing gate, run over the N5.1b fault sets, counting states where two gates fail and which one the contract's first-failure rule names",
  "inputs": "the contract module and the N5.1b fault sets", "gate": "pass: the set of refused states is identical and the multi-gate states are counted; fail: a state refused by the patched copy but admitted by the contract", "status": "PENDING",
  "next": "register as test N5c if the owner wants masking measured"},
]

frictions = [
 "The T32 / T05 counts (549,120 / 952,380 / 67,995 / 26,461,631) occur only in the uploaded 5th_operator_dec_30.txt (lines 295-297, 390-391) and Off_by_one.txt (line 339); the repo and the uploads contain no definition of the experiment, and the only repo hits for the bare 67995 are file-size columns of scanned-page CSVs (N5.1c BLOCKED).",
 "U04-prime-family:0035 (Prop. 3.2) prints k = (r - s) mod 11 'since 2730 = -1 mod 11'. 2730 = 2 (mod 11) with inverse 6, so the printed form equals k only on the 2,730 of 30,030 addresses with k = 0; the register's other records (U03-fifth-operator:0021, U05-fifth2-offbyone:0058, U06-briefing-cascade:0061, docs-root-01:0076) carry the correct 6(s - r0).",
 "T25 names two different things: the SD-11 anchor tuple in 5th_2 and a carapace-bound audit in Off_by_one.txt (line 163).",
 "T08c's b_2 and j_11 are not defined in 5th_2; the formula j = 6((S mod 11) - b_2) mod 11 occurs only in the repo's cram_skill_v2/prerun_checks.py (A7, 22/22), which also says there is no PhaseLock22 in the v3.2 kernel; the test id T08c itself is not in the repo.",
 "The source's R = 9,636 and L = 289,369,080 for schedule A equal lcm(a/d) and lcm(a), but the contract's cfg.R printed at setup is 8,689,753,462,764 = 9,636 x 30,031 x 30,029: the contract folds the two star readings into R.",
 "admit() exits at its first failing gate. Off_by_one.txt asks for non-masking collection of all gate violations, so the gate attributions in N5.1b, N5.4 and N5.6b are first-failure only (DAG N5-D7).",
 "The register and the brief call the T03f 26,040 'off-by-one triples'. A count of 930 x 28 = 26,040 arises only when every wrong value of every view is counted, not only +-1; the sources give no parameters, so the toy (30, 31; views 4, 6, 10, 12) is the tester's own and matches by construction.",
 "T03d's '24,000 checks over 12 sister moduli' and '3,576 of 6,000' name neither the moduli nor the sample. With the tester's own sample all 6,000 outside states have a nonzero D without E (67,000 of 72,000 checks), so the stated 59.6% depends on its sample.",
 "The contract's first rung is the signed window [-450,870,420, 450,900,449] (901,770,870 integers), 2M = 60,060 smaller than M*A_ADJ = 901,830,930 and asymmetric; the star lifts at +450,900,450 and -450,870,421. Text that speaks of the window [0, M*A_ADJ) describes the unsigned defect identity, not the lift point.",
 "Test 3B in the agenda lists five sisters but its pairwise list (mod 4, 9, 13, 5, 2, 73) needs 1332 for the mod 9 (gcd(819, 1332) = 9); the five sisters alone give 2, 4, 5, 13, 73.",
 "compare_bit exists in the repo only as a citation in 01_prime_powers/CODE_TRACE.md of the NINE65 walkthrough; its source file is not tracked (N5-D5).",
 "The negative-control configurations (A-242, A-819, lone 242, lone 11, lone 121, (365, 819) and the parity-flip configurations) were built by bypassing the gate-3 constructor for measurement only; the real Config refuses each of them (messages printed in out.txt). None is a candidate basis.",
 "Process note: a first run of run.py labelled two computed numbers 'stated' (9,159,150 in N5.2 and 3,720 in N5.6d) and omitted the printed R / L record. run.py was corrected (labels and one recorded print, no gate changed) and the registered test was rerun; prereg.md is unchanged (sha256 %s)." % sha,
]

recorded = {
 "grep hits": "549,120, 952,380, 67,995 and 26,461,631: 0 tracked repo lines define them (2 unrelated hits for the bare 67995); in the uploads: 5th_operator_dec_30.txt lines 295-297 and 390-391, Off_by_one.txt line 339",
 "first-hit attribution": "T03f for the d = 1 readings 23, 37, 17, 19 and 30,029 in every window; for the adjacent reading T03f in 66,824 unlifted states and the lifted-pair lock (T05) in 23,301 lifted states",
 "masking observation": "admit() reports the first failing gate only; no state was examined for two simultaneous breaks",
 "MUTANT_DefectOnly / MUTANT_NoWitness": "DefectOnly (T03f with the P-1 witness, no locks) admitted 0 faults in every configuration; NoWitness admitted 107,250 of 150,150 faults on lone 11 and 0 elsewhere",
 "H1 / H2 of N5.4": "H1: 22 distinct values on [0, 22), equal to x mod 22 on 2 of 22 residues; H2: 11 distinct S values in each of the 22 classes",
 "odd-sister parity failures": "365: 1,096,095 of 2,192,190; 819: 45,045 of 90,090",
 "no-E nonzero count of N5.6d": "6,000 of 6,000 outside states and 67,000 of 72,000 checks have D != 0 without E; 0 with E",
 "first misread x of MUTANT_NoLift": "+450,915,465 (refused) and -450,900,451 (admitted, misread); 23,267 of 30,030 W2 points fail",
 "run time ms": meta["ms"],
}

res = {"tid": "N5", "title": "N5 Phase 5: sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f)", "run_kind": "CRAM run",
       "prereg_sha256": sha, "criteria": criteria, "recorded": recorded, "connections": conns, "dag": dag, "frictions": frictions}
json.dump(res, open(D + "/result.json", "w"), indent=1, ensure_ascii=False)
with open(S + "/connections/N5.jsonl", "w") as fh:
    for c in conns:
        fh.write(json.dumps(c, ensure_ascii=False) + "\n")
print("criteria", len(criteria), "connections", len(conns), "dag", len(dag), "frictions", len(frictions))
print({c["id"]: c["status"][:30] for c in criteria})

# lint: comma-grouped numbers in notes / results that do not occur in out.txt
numre = re.compile(r"\d{1,3}(?:,\d{3})+")
txts = []
for c in criteria:
    txts += [("crit " + c["id"] + " note", c["note"]), ("crit " + c["id"] + " window", c["window"]), ("crit " + c["id"] + " claim", c["claim"])]
for c in conns:
    txts += [("conn " + c["rid"] + " " + c["test"], c["result"] + " " + c["window"] + " " + c.get("note", ""))]
for d_ in dag:
    txts += [("dag " + d_["id"], d_["claim"] + " " + d_["next"] + " " + d_["inputs"])]
for f in frictions:
    txts += [("friction", f)]
missing = []
for where, t in txts:
    for m in numre.findall(t):
        if m not in out:
            missing.append((where[:60], m))
print("numbers not found verbatim in out.txt:", len(missing))
for w, m in sorted(set(missing)):
    print("   ", m, "<-", w)
