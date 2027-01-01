"""Builds tests/N5/result.json from the recorded out.txt of the registered N5 run (19:24:28Z, rc 0). No rerun: the run finished before the
session stopped; only result.json was missing. Exact text is quoted from the SUMMARY lines of out.txt."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read()
pre = D + "/prereg.md"
summ = dict(re.findall(r"^NODE (N5\.\S+) (.+)$", out, re.M))
R1 = ["U03-fifth-operator:0082", "U05-fifth2-offbyone:0053", "docs-root-01:0035", "docs-root-01:0342", "docs-root-01:0344"]
R2 = ["U05-fifth2-offbyone:0057", "U03-fifth-operator:0097"]
R3 = ["U03-fifth-operator:0021", "U05-fifth2-offbyone:0058", "U05-fifth2-offbyone:0185", "U05-fifth2-offbyone:0027", "U04-prime-family:0036",
      "U04-prime-family:0035", "U06-briefing-cascade:0061", "docs-root-01:0076"]
R4 = ["U05-fifth2-offbyone:0059"]
R5 = ["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"]
R6 = ["U03-fifth-operator:0087", "U05-fifth2-offbyone:0062", "U05-fifth2-offbyone:0063", "U05-fifth2-offbyone:0064", "docs-root-01:0066",
      "docs-root-01:0067", "docs-root-01:0084"]
W = "W0 = [0, 30,030); W1 = 30,030 points -450,870,420 + 30,029 i; W2 = 30,030 points -2,000,000,000 + 133,333 i; W3 = 0 and +-10^n, n = 9..57 step 3"
C = [
 ("N5.1a", "Every written state is admitted and every lock (primary-vs-sister, pairwise, lane-vs-shell, lifted shell) holds in configs A and B; +1 on any A sister is flagged.", R1, W + " (90,125 states per config)"),
 ("N5.1b", "Broken locks fail closed: every wrong sister reading is refused, and the first failing gate per fault follows the closed form (A per address 1,889 / 363 / 13; B 2,999 / 550 / 47).", R1, "W0 u W1 u W2 (90,090 addresses), every delta for the numpy oracle; contract +-1 on all, every delta on 596 addresses"),
 ("N5.1c", "Stated T32 / T05 counts 549,120 / 952,380 / 67,995 / 26,461,631 reproduce from a located experiment.", R1, "tracked files of the repo at 4f1ea61 and the ten upload texts"),
 ("N5.1d", "A lock sees a lane-p fault of the primary iff p | gcd(M, a); configs A and B miss none; lone-modulus negative controls miss exactly the predicted counts (T30 750,750).", R1, "all 30,030 addresses x 35 single-lane faults = 1,051,050 faults; stride-7 sample (4,290 addresses) for B and the controls"),
 ("N5.1e", "Inauthentic pairs (r != s mod gcd) are exactly the pairs no integer realises; 77 x 143 = 11,011 pairs, 1,001 compatible, 10,010 inauthentic.", R1, "exhaustive over each pair's lcm; ten A sister pairs, (M, a) for five sisters, four brute-force families"),
 ("N5.2", "Every even sister keeps the parity of x (lane 2) over its whole joint period; the parity flip is refused at T05 when a sister guards lane 2.", R2, "joint periods: A total 9,159,150 states; State objects on 90,125 points"),
 ("N5.3", "Lane-11 sheet index k = 6(s - r0) mod 11 equals x // 2730 on every address (T04).", R3, "all 30,030 addresses; W1, W2 for State.sheet11"),
 ("N5.4", "The 22-state 2/11 hook tray S = b + 2j (j = 6(s - b) mod 11) is a bijection equal to x mod 22, and sister 242 carries it (T08c).", R4, "W0 u W1 u W2 (90,125 points); joint period 330,330 for sister 242"),
 ("N5.5a", "SD-11 arithmetic: 11^6 * 13 * 17 * 19 = 7,438,784,639, pairwise coprime, gcd with M 143, lcm 1,562,144,774,190; sector = squares mod 11.", R5, "arithmetic identities"),
 ("N5.5b", "The E-X4 wrap-around replay machinery (nnp_arrow_scale.py) is present to run.", R5, "tracked repo files and upload texts"),
 ("N5.5c", "What the SD-11 readings can reject: separation for 0 < |delta| < Sigma, none at multiples of Sigma; the readings alone cannot see an exact-period replay.", R5, "12,000 seeded pairs (LCG seed 20261230), 100,000 seeded pairs below Sigma, exhaustive scaled analogue period 508,079"),
 ("N5.6a", "Defect equation D_a = (r_a - s - A*kappa) mod a = 0 inside [0, M*A_ADJ) with kappa = (g - s) mod M = floor(x/A) (T03d).", R6, "exhaustive over all 901,830,930 x of [0, M*A_ADJ); 90,125 contract states"),
 ("N5.6b", "+-1 on every coprime view (23, 37, 17, 19, 30,031, 30,029) is refused (T03f), foreign splices at O8.", R6, "config C on W0 u W1 u W2 u W3 (90,125 x), 1,081,500 mutants"),
 ("N5.6c", "The star lift happens strictly inside (-M*A_ADJ, M*A_ADJ), at +15,015*M and -15,014*M - 1, and boundary reads and steps agree across it.", R6, "bisection; 12 boundary points x 6 steps; W2 for MUTANT_NoLift"),
 ("N5.6d", "Stated T03f toy count 26,040 of 26,040 on (30, 31) with views 4, 6, 10, 12, and the T03d analogue inside and outside the window.", R6, "930 toy states; 2,000 + 6,000 seeded states x 12 moduli"),
]
crit = []
for cid, claim, rids, win in C:
    line = summ[cid]
    st, obs = line.split(" | ", 1)
    crit.append({"id": cid, "claim": claim, "rids": rids, "status": st.strip(), "window": win, "observed": obs.strip(), "note": None})
lanes = {"N5.1d": ["2", "3", "5", "7", "11", "13"], "N5.2": ["2"], "N5.3": ["11"], "N5.4": ["2", "11"], "N5.5a": ["11", "13"], "N5.5c": ["11", "13"],
         "N5.6a": ["1"], "N5.1a": ["2", "3", "5", "7", "11", "13"], "N5.1e": ["2", "3", "5", "7", "11", "13"]}
conn = []
for c in crit:
    if c["id"] in lanes and c["status"] == "PASS":
        for r in c["rids"]:
            conn.append({"rid": r, "edge": {"lanes": lanes[c["id"]]}, "basis": "COMPUTED", "test": c["id"], "result": "holds", "window": c["window"]})
dag = [
 {"id": "N5-D1", "claim": "The T32 / T05 experiment (549,120 caught, 952,380 missed, 67,995 rejected, 26,461,631 checks) reproduces.", "test": "N5.1c",
  "inputs": "the owner's T32 / T05 script or ledger (universe, fault model, schedule)", "gate": "pass: every count reproduces exactly; fail: a count differs (print both)",
  "status": "BLOCKED", "next": "obtain the script; 549,120 + 952,380 = 1,501,500 matches the stated 1.50M and 26,461,631 the stated 26.46M"},
 {"id": "N5-D2", "claim": "E-X4: the SD-11 signature rejects wrap-around replays in nnp_arrow_scale.py.", "test": "N5.5b",
  "inputs": "nnp_arrow_scale.py (named only in the uploads 5th_operator_dec_30 and 5th_2)", "gate": "pass: the script's replay check refuses every replayed state it is given; fail: a replay admitted",
  "status": "BLOCKED", "next": "obtain the file; N5.5c already shows the readings separate all |delta| < Sigma and none at multiples of Sigma, so the check must bind the event"},
 {"id": "N5-D3", "claim": "Non-masking fault collection: every failing gate of a state is reported, not only the first.", "test": "N5.1b",
  "inputs": "contract admit with collect-all mode", "gate": "pass: a state with two breaks reports both; fail: only one",
  "status": "PENDING", "next": "a collect-all variant of admit in a scratch copy, rerun N5.1b category counts"},
 {"id": "N5-D4", "claim": "T03d stated 3,576 of 6,000 outside-window states have a nonzero D without E.", "test": "N5.6d",
  "inputs": "the source's 12 moduli and its 6,000-state sample", "gate": "pass: 3,576 of 6,000 on that sample; fail: another count",
  "status": "BLOCKED", "next": "on the run's own 12 moduli every one of 6,000 states has nonzero D without E; the stated fraction depends on which moduli divide M*A*E"},
 {"id": "N5-D5", "claim": "compare_bit, the residue-native half-period compare attributed to lane 2, behaves as stated.", "test": "N5.2",
  "inputs": "compare_bit source (only NINE65 CODE_TRACE names it)", "gate": "pass: compare_bit(x) = [x mod M >= M/2] on all 30,030 addresses; fail: any disagreement",
  "status": "BLOCKED", "next": "locate the source"},
]
fr = [
 "Prime_family_forced Prop 3.2 prints k = (r - s) mod 11 'since 2730 = -1 mod 11'; 2730 = 2 (mod 11). Corrected form k = 6(s - r0) mod 11, which N5.3 verifies on all 30,030 addresses; the printed form is right only on the 2,730 addresses with k = 0.",
 "The T32 / T05 counts (549,120 / 952,380 / 67,995 / 26,461,631) are stated in the uploads without the experiment that produced them; tested as BLOCKED, with 549,120 + 952,380 = 1,501,500 = the stated 1.50M.",
 "T03d's 3,576 of 6,000 is stated without its moduli or sample; on this run's own 12 moduli all 6,000 states give a nonzero D without E, and 0 with E.",
 "T08c defines S = b_2 + 2 j_11 without defining b_2 and j_11; N5.4 tests the reading j = 6(s - b) mod 11 and records the two other readings H1 and H2.",
 "result.json written by a later session from the recorded out.txt (no rerun); run_meta.json records the run of 2026-12-30T19:24:28Z, 202,321 ms, rc 0.",
]
r = {"tid": "N5", "title": "Phase 5: sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f)", "run_kind": "CRAM run",
     "prereg_sha256": hashlib.sha256(open(pre, "rb").read()).hexdigest(), "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1)
print("criteria", len(crit), {s: sum(1 for c in crit if c["status"].split("(")[0] == s) for s in ("PASS", "FAIL", "BLOCKED")}, "connections", len(conn))
