"""Builds tests/N8/result.json from out.txt of the registered N8 run (observed text quoted from the SUMMARY lines)."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read()
summ = dict(re.findall(r"^NODE (N8\.\S+) (.+)$", out, re.M))
U05, U06, U04, DR = "U05-fifth2-offbyone:", "U06-briefing-cascade:", "U04-prime-family:", "docs-root-01:"
S6L = ["2", "3", "5", "7", "11", "13"]
C = [
 ("N8.1a", "For M in {6, 36, 210} and A = M +- 1, K_read = e(g - s) mod A = floor(X/M) mod A on every X of [-2MA, 2MA) (T01x, 363,456 checks), and pow(M, -1, A) = -e by inspection.", [U05 + "0179", U05 + "0103", "U03-fifth-operator:0030"], "six windows [-2MA, 2MA), 363,456 integers, exhaustive"),
 ("N8.1b", "Corrected scope (F3): the signed boundary read X_hat = g + M*K_s recovers X exactly on the central M*A integers of each window and aliases by -j*M*A elsewhere; unsigned mutant recovers [0, MA).", [U05 + "0179"], "the same six windows"),
 ("N8.1c", "The wrong orientation K' = (-e)(g - s) mod A agrees with floor(X/M) mod A only where K = 0 mod A (4M per window).", [U05 + "0179"], "the same six windows"),
 ("N8.1d", "Through the contract on the S6 star pair (A = 30,031 and 30,029): K_star = floor(X/M) mod A in both orientations, boundary_X = X through the lift, the wrong orientation refused (T01).", [U05 + "0178"], "200,000 LCG values of [-10^12, 10^12] (seed 20261230) + 51 boundary points, config C_B8"),
 ("N8.2a", "The order-34 boundary triple: X = -1, 0, 30,030 give (q17, phase34) = (16, 33), (0, 0), (1, 8) and phase10 9, 0, 0, by definition and through the contract (T37).", [U05 + "0183", U05 + "0037", DR + "0359", DR + "0358", DR + "0175"], "three points, configs C_60061, C_ext17, C_sis34"),
 ("N8.2b", "With target 34 readable (sister 60,061, extension lane 17, or sister 34), X mod 34 = (r + 8*q17) mod 34 with q17 = K mod 17 on every signed X; the repository reader k = 15(u - r) mod 17 is exact.", [DR + "0359", DR + "0175", U05 + "0183"], "X in [-255,255, 255,255) = 510,510 integers (one full period of (X mod M, K mod 17)) in each of three configurations"),
 ("N8.2c", "Without a guard target 34 is refused at gate 3 ('declare a sister at 17'); the unguarded read and two mutants are wrong on 480,480 of 510,510; collision witnesses and the O8 splice behave as the document states.", [DR + "0359", DR + "0358"], "C_none stride X = -255,255 + 509 i (1,003); oracle window 510,510; named witnesses"),
 ("N8.2d", "Far sources to 10^150 are read exactly (transduce(34), q17, boundary_X) and the repository script's ten sources give the ordered tray [X mod b] for b in 34, 7066, 4, 34, 10.", [U05 + "0183", U05 + "0037"], "20,001 signed sources +-i*10^146, i = 0..10,000, in C_60061 and C_ext17; ten named sources in C_60061"),
 ("N8.3a", "Document formulation (D): rung t read from (M, A_t) wraps to 0 at X = j*M*A_t and rung t+1 resolves K = j*A_t; signed mirror; three mutants fail (T03b).", [U05 + "0103", U05 + "0107", U05 + "0108"], "t = 0, 1, 2 gated, t = 3, 4 recorded; j = 1, 2, 3 and negatives; exact big integers"),
 ("N8.3b", "Contract formulation (C): ingest binds the smallest rung with |floor(X/P)| < P/2 and recovers X; the lifted-pair alias j*P_{t+1} is resolved by a higher rung; the rung-0 silent read is wrong without the lift.", [U05 + "0107", U05 + "0108"], "18 points j*M*A_t (+-), 9 alias points j*P_{t+1}, t = 0, 1, 2; capacity table t = 0..4"),
 ("N8.4a", "B8 = S6 u {17, 19}: C8 = 9,699,690, 69 single classes, ball 70, 2,072,070 single and 58,258,200 double fault words, d_min = 3.", [U05 + "0029", U04 + "0043", U06 + "0020", U06 + "0066"], "all 30,030 codewords, all 2,072,070 single-fault words, all D in [1, 30,029]"),
 ("N8.4b", "H1 (70 lanewise hypotheses) heals all 2,072,070 single-fault words, 0 wrong, 0 ambiguous.", [U06 + "0020", U04 + "0044"], "exhaustive, 69 classes x 30,030 words x 70 hypotheses"),
 ("N8.4c", "H2 (4-block leave-one-out, blocks 38, 51, 65, 77) heals all single-fault words, equals H1, localises the faulted lane; leave-one-out minimum 125,970 > 30,030.", [U06 + "0066"], "exhaustive, 2,072,070 single-fault + 30,030 clean words"),
 ("N8.4d", "T10u: no false corrections on uncorrupted words.", [U06 + "0020"], "all 30,030 clean words"),
 ("N8.4e", "T10m (negative control, lane 19 dropped): 1,513,050 words ambiguous or empty.", [U06 + "0020"], "P7: 51 classes x 30,030 = 1,531,530 words; P8: 69 classes x 30,030 = 2,072,070 words"),
 ("N8.4f", "T10d detect-only: 60,330,270 single- and double-fault words all fail the no-fault check, 0 misses; the contract refuses them.", [U06 + "0020", U04 + "0043"], "exhaustive 2,009 classes x 30,030; contract on all singles + clean + 601,400 stride doubles (X = 97 i)"),
 ("N8.4g", "Alias barrier C8/19 = 510,510: every Y in [30,030, 510,510) is rejected and 510,510 is the first alias; per-lane barriers C8/p.", [U06 + "0020"], "Y in [30,030, 510,510) and [510,510, 540,540); per lane Y in [30,030, C8/p]; recorded [30,030, 1,100,000)"),
 ("N8.4h", "H1 through the contract on a deterministic subset equals the list NF and heals every word.", [U06 + "0020"], "X = 211 i (143) x 69 classes = 9,867 words x 70 hypotheses = 690,690 admissions"),
 ("N8.4i", "Double-fault limits: words within distance 1 of another codeword = 6 x N3 (recorded; internal consistency gated).", [U06 + "0020"], "all 1,940 double classes x 30,030 = 58,258,200 words"),
 ("N8.5a", "9,970 and 40,000 are 16-bit values at Hamming distance 2 on B8 (lanes 17, 19 only) and distance 3 with lane 23.", [U05 + "0029"], "the named pair"),
 ("N8.5b", "On [0, 65,536) B8 has minimum distance 2 and B8 u {23} distance 3; the 'n-2 subset' reading holds; the literal 'raise' of the worst-case 7-lane product is not observed (equal 510,510).", [U05 + "0029"], "all D in [1, 65,535]; brute force X = 1009 i against all Y"),
 ("N8.5c", "Exact 16-bit undetected double faults: B8 = 2 x pairs at distance 2 (> 0), B8 u {23} = 0; ball keys of B8 u {23} all distinct.", [U05 + "0029"], "exhaustive 65,536 words x 1,940 (B8) and 3,458 (B8 u {23}) double classes, 69 and 91 single classes"),
]
crit = []
for cid, claim, rids, win in C:
    st, obs = summ[cid].split(" | ", 1)
    crit.append({"id": cid, "claim": claim, "rids": rids, "status": st.strip(), "window": win, "observed": obs.strip(), "note": None})
notes = {
 "N8.1b": "Scope corrected before the run (FRICTION F3): the literal whole-window reading is DAG node N8.D1 (FAIL by pigeonhole, 90,864 of 363,456).",
 "N8.1d": "The ledger's 400,052 checks (T01) are printed beside, not claimed (F1); 2 x (200,000 + 51) = 400,102 here.",
 "N8.4e": "The source's 1,513,050 is reproduced exactly under the reading 'single faults of the seven lanes {2,...,17}' and again over all 69 classes with lane-19 faults passing unseen.",
 "N8.4h": "The next-lane mutant still heals 7,293 words: for those a different hypothesis lands on the injected correction once shifted onto the next lane (recorded).",
 "N8.5b": "b5 passes as the gate states (the two worst-case 7-lane products are equal); the literal word 'raise' is therefore reported not observed in DAG node N8.D3.",
}
for c in crit:
    c["note"] = notes.get(c["id"])
conn = [
 {"rid": U05 + "0178", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.1d", "result": "holds", "window": "200,051 X of [-10^12, 10^12], both star orientations"},
 {"rid": DR + "0359", "edge": {"lanes": ["2"]}, "basis": "COMPUTED", "test": "N8.2b", "result": "holds", "window": "510,510 signed X x 3 configurations; target 34 = 2 x 17, lane 2 = d of sister 34, K mod 17 from the 17-reading"},
 {"rid": U05 + "0183", "edge": {"lanes": ["2"]}, "basis": "COMPUTED", "test": "N8.2d", "result": "holds", "window": "20,001 signed sources to 10^150"},
 {"rid": U06 + "0020", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.4a", "result": "holds", "window": "all codewords and single-fault words of B8 = S6 u {17, 19}"},
 {"rid": U06 + "0066", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.4c", "result": "holds", "window": "blocks (2,19), (3,17), (5,13), (7,11) over every single-fault word"},
 {"rid": U06 + "0020", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.4f", "result": "holds", "window": "60,330,270 fault words"},
 {"rid": U04 + "0043", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.4g", "result": "holds", "window": "Y in [30,030, C8/p] per lane"},
 {"rid": U05 + "0029", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.5c", "result": "holds", "window": "16-bit domain, exhaustive"},
 {"rid": U05 + "0107", "edge": {"lanes": S6L}, "basis": "COMPUTED", "test": "N8.3a", "result": "holds", "window": "t = 0, 1, 2, j = 1, 2, 3"},
]
dag = [
 {"id": "N8.D1", "claim": "The boundary read recovers X exactly on the whole window [-2MA, 2MA).", "test": "N8.1b", "inputs": "six generic star pairs", "gate": "pass: recovered = 4MA; fail: recovered < 4MA (count printed)", "status": "FAIL", "next": "observed 90,864 of 363,456 (= M*A per window, pigeonhole); exact recovery beyond the central period is the lift, shown in N8.1d and N8.3"},
 {"id": "N8.D2", "claim": "The ledger counts T01 400,052 and T03b 24,048 reproduce.", "test": "N8.1d", "inputs": "CRAM_Developer_Architect_Guide_v9_1.md (not in the repository)", "gate": "pass: the ledger's samples give the same counts; fail: other counts", "status": "BLOCKED", "next": "owner supplies the ledger or defines the samples"},
 {"id": "N8.D3", "claim": "Lane 23 raises the worst-case 7-lane product to 510,510.", "test": "N8.5b", "inputs": "lanes B8 and B8 u {23}", "gate": "pass: min 7-lane product before < 510,510 = after; fail: otherwise", "status": "FAIL", "next": "before = after = 510,510; the reading that holds is the n-2 subset reading (6-lane min 30,030 <= 65,535 for B8, 7-lane min 510,510 > 65,535 with lane 23), gated in N8.5b b4; ask the owner which reading was meant"},
 {"id": "N8.D4", "claim": "A contract-native 4-block healer (sisters 38, 51, 65, 77 with transduction, no leave-one-out tables) heals every single fault.", "test": "N8.4c", "inputs": "configuration C_blocks (preflight passes; d = 2, 3, 65, 77; reduced moduli 19, 17, 1, 1)", "gate": "pass: 2,072,070 of 2,072,070 healed through the contract; fail: any wrong or ambiguous", "status": "PENDING", "next": "design the block read through transduce on the two coprime-reduced blocks (19, 17) and the lane locks of 65 and 77"},
 {"id": "N8.D5", "claim": "tools/verify_order34_native.sh and check_order34_native.py replay.", "test": "N8.2a", "inputs": "Lean + Mathlib + Arb replay", "gate": "pass: the script's own checks pass; fail: any check fails", "status": "BLOCKED", "next": "Mathlib cache host unreachable here (see L2); the integer definitions it uses are tested in N8.2a-d"},
]
fr = [
 "F1 the ledger (T01, T01x, T03b, T09, T10, T10d, T10m, T10u, T37, ...) is not in the repository; its counts are printed beside the recomputed ones and not claimed (T01x 363,456 and T10m 1,513,050 coincide with the recomputed counts; T01 400,052 is printed beside 400,102 here).",
 "F2 heal_b8_stream_a2 and the 4-block healer are not in the repository; both are independent implementations from the statement; the 'at most one differing lane' filter of H2 is the engineer's reading, and the no-filter mutant leaves 592,930 words ambiguous, so the filter is needed.",
 "F3 the brief's 'recovers X exactly on the whole window' cannot hold for a two-reading star pair (4MA integers, MA readings); the central period is exact (90,864 of 363,456) and the lift recovers the rest (N8.1d, N8.3).",
 "F4 the order-34 phase uses K mod 17, not K mod 34: X = 0 and X = M*60,061 read alike on (30,030, 60,061) with K mod 34 = 0 versus 17 (N8.2c c4).",
 "F5 the contract's own readability message names the sister to declare: 'declare a sister at 17'.",
 "F6 the document's tower reads rung t from (M, A_t), capacity M*A_t; the contract lifts the shell to (P_t, P_t + 1), capacity P_t*A_t; for t >= 1 the contract's rung-t pair does not wrap at j*M*A_t (capacity table in out.txt).",
 "F7 the 4-block healer's leave-one-out step works on products of lanes, outside the single internal split 2730 x 11; it is an offline verification tool, not a CRAM path (DAG node N8.D4).",
 "F8 'Lane 23 raises the worst-case 7-lane product to 510,510': that product is 510,510 with or without lane 23; what lane 23 changes is that 7-lane subsets (min 510,510) instead of 6-lane subsets (min 30,030) must exceed 65,535 (N8.5b, DAG N8.D3).",
 "F9 Phase 8, T09-T10u and the alias barrier have no register record (the U03 shard ends at line 385); they are cited as U03-fifth-operator:L421-444 and 8471fae9-Off_by_one.txt:L368-386.",
 "F10 the prereg names numpy integer arrays as the vector tool; numpy is not installed in this container and installing it needs the owner's yes, so run.py uses exact Python integer lists, map / operator and the array module. Same windows and gates; no gate was changed.",
 "F11 run.py was written by a later session than the prereg (the first session stopped at its usage limit after registering N8). The four upload texts the prereg cites by line (2b252e83, 8471fae9, fcbbc6f5, d55a71ce) are not in this container; no gate reads them, and the quoted line numbers were not re-checked here.",
 "F12 recorded, not predicted: with one lane dropped the share of single-fault words of the remaining seven lanes that are not uniquely healable is 177,660 / 2,042,040 (lane 2 dropped) up to 1,658,250 / 1,711,710 (lane 13 dropped); lane 17 dropped 1,563,870 / 1,591,590, lane 19 dropped 1,513,050 / 1,531,530.",
]
r = {"tid": "N8", "title": "Phase 8: signed / boundary / wrap-around positions, the order-34 boundary triple, rung-wrap edges, and the B8 single- and double-fault counts",
     "run_kind": "CRAM run", "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(), "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1)
S = os.path.dirname(os.path.dirname(D))
with open(S + "/connections/N8.jsonl", "w") as f:
    for c in conn:
        f.write(json.dumps(c) + "\n")
from collections import Counter
print("criteria", len(crit), dict(Counter(c["status"].split("(")[0] for c in crit)), "connections", len(conn))
