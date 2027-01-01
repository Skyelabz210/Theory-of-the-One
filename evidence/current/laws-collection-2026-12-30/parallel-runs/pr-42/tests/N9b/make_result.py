"""Builds tests/N9b/result.json from the registered run's out.txt (the gate lines are quoted as printed)."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read()
stat = dict(re.findall(r"^CRITERION (N9b\.\S+) (.+?) gates=", out, re.M))
blocks = {}
cur = None
for line in out.splitlines():
    m = re.match(r"^=+ (N9b\.\S+) ", line)
    if m:
        cur = m.group(1); blocks[cur] = []; continue
    if line.startswith("######## SUMMARY"):
        cur = None
    if cur and (line.startswith("GATE ") or "FINDING" in line or "FRICTION" in line or "STATUS BLOCKED" in line):
        blocks[cur].append(line.strip())
U3 = "U03-fifth-operator:"; U5 = "U05-fifth2-offbyone:"
C = [
 ("N9b.1a", "Schema counts 12^5 = 248,832 and 12^6 = 2,985,984 (T14) and the 12-letter kernel alphabet split 6 + 2 + 1 + 3.", [U3 + "0153", U3 + "0149"], "exact arithmetic; all 12^5 and 12^6 words streamed"),
 ("N9b.1b", "Reduced polynomial degrees over F_p: A, S, M, Q, N, _ <= 2 on B5; Q degree 1 on F_2; D_poly p-1; I_poly p-2; X, Y p+1; C p-1 (T11).", [U3 + "0150", U5 + "0212", U5 + "0024"], "12 operators x p in S6, every point of F_p and F_p^2; two independent routes"),
 ("N9b.1c", "D(a,0) and I(0) are recorded as Undefined(passthrough) in the kernel dispatcher and ledger.", [U3 + "0150"], "9,048 calls (12 operators x 377 pairs over S6 x 2 branch bits); distinct-input grid for the ledger"),
 ("N9b.1d", "Subcriticality floor arithmetic: deg <= 2 < rho(B5) = 3 (T33), with lane 3 carrying the floor.", [U5 + "0024", U3 + "0098", U3 + "0150"], "B5 and the six ring-core degrees"),
 ("N9b.1e", "Squaring is 2-to-1 on nonzero residues with (p+1)/2 values (7/13, 19/37) (T12).", [U5 + "0216", U5 + "0224", U5 + "0214"], "p in S6 and 37, every residue"),
 ("N9b.1f", "Bijectivity / injectivity / non-mutuality of (X, Y) (T12, T13).", [U3 + "0150"], "all p in S6, all pairs (facts computed)"),
 ("N9b.2a", "T30 single-lane model: 1,051,050 attempts; A = 11 misses 750,750.", [U3 + "0067", U3 + "0154", U5 + "0257"], "every x in [0,30030), every lane, every other value: 1,051,050 faults"),
 ("N9b.2b", "Check moduli A = 17, 19, 23 miss 0; every coprime A >= 13 misses 0; first clean detector 17.", [U3 + "0067", U3 + "0070", U5 + "0257"], "brute force A in {17,19,23} and 43 cross-check moduli; histogram A in [1,3000]"),
 ("N9b.2c", "T30b: A = 17 misses 15 8-bit deltas; 323 = 17 x 19 misses 0.", [U3 + "0068", U3 + "0155", U5 + "0258"], "deltas [1,255]; A in {11,17,19,23,323} and primes in (255,3000]"),
 ("N9b.2d", "Shared-factor blindness: a target b dividing M cannot see a corrupted winding; coprime targets can (blindness removal by sliding).", [U3 + "0069", U3 + "0070"], "b in [2,400], e in [1,b), nine fixed X"),
 ("N9b.2e", "Blindness dataset counts: 0/6,144 on bell x2; T46 6,144 / 5,835 / 5,712; T30 10,510,500 checks.", [U5 + "0257", U5 + "0259"], "arithmetic only"),
 ("N9b.3a", "Cascade objects A = theta^2, t, L_s, its inverse, u_j closed forms and Table 3 (42 entries, u(17)).", [U3 + "0056", U5 + "0087", U5 + "0088", U5 + "0089"], "series to q^91; s in [-20,60] closed forms; d = 12 inverse at eight s"),
 ("N9b.3b", "Table VI lines: k(7) = (728), k(9) = (24,416, -256), k(11) = (1,109,416, -944,768), k(15) = (5,980,796,664, -42,401,497,344, 1,224,439,808) and the cascade identity.", [U3 + "0056", U5 + "0087"], "s in {7,9,11,15}, n in [1,60]"),
 ("N9b.3c", "Theorem 9 defect series: R_1 = -e_1, R_2..R_d = 0, tail law; gcd(R_3..R_8) = 12,288 and Theorem 9a; e_1 recovered from R_1.", [U3 + "0057", U3 + "0058", U3 + "0156", U5 + "0092", U5 + "0093"], "six (s, e_1) pairs, n < 40, N in (d,30)"),
 ("N9b.3d", "Lane blindness: sees iff e not 0 mod b/gcd(.,b); step-2 law s = 6 mod p; step-3 law (505); unblinded-lane selection (lanes 11, 13 at step 3; lane 5 at s = 15 vs 11).", [U3 + "0060", U3 + "0061", U3 + "0062", U3 + "0063", U3 + "0072", U5 + "0090", U5 + "0091"], "s in [-40,60], n in [2,9], 12 lanes; odd primes < 200; residues mod p"),
 ("N9b.3e", "Lane 2 parity: u_n(s) odd exactly at n in {9, 17, 33} for n <= 34, and u_n(s) = u_n(0) mod 4 (Theorems 14, 17).", [U3 + "0064", U3 + "0065"], "s in [-16,48], n in [2,34], series order 40; control at n = 49, s = 0"),
 ("N9b.3f", "Wording of 5th_2 section 4.1: at s = 11 lane 2 is blind across steps 2..8 because u_n(s) = 0 mod 4.", [U5 + "0091"], "s = 11, n in [2,8]"),
 ("N9b.4a", "Holte chain definition, Eulerian numbers, the (36, 2) worked chain and the T_d posterior.", [U5 + "0126", U5 + "0128", U5 + "0223", U5 + "0227"], "Eulerian n <= 12; 59 (n, M) pairs with M^n <= 20,000 by direct enumeration"),
 ("N9b.4b", "Eulerian stationary law pi_j = A(n,j)/n! and eigenvalues M^-r (T15).", [U3 + "0157", U5 + "0129", U5 + "0226"], "n in [2,9], M in [2,10] (72 pairs) and M = 30,030 for n in [2,9]"),
 ("N9b.4c", "Detailed balance for n <= 3, directed 4-cycle at n = 4 with J_01 = -(M^2-1)/(144M^3), circulation (T16, T17c).", [U3 + "0158", U3 + "0159", U5 + "0130", U5 + "0131", U5 + "0228"], "M in [2,40] and 30,030; n in [2,9]"),
 ("N9b.4d", "Flux polynomial laws n = 4..12: (M^2 - 1) divisibility, centrosymmetry, anti-diagonal zeros (T16-T20).", [U3 + "0160", U5 + "0132", U5 + "0133", U5 + "0233", U5 + "0234"], "282 unordered pairs, n in [4,12], exact interpolation with held-out checks, M = 1 and 30,030"),
 ("N9b.4e", "Reflection law T20r, 35/35 for n = 4..10, read with -M on the right side.", [U3 + "0160", U5 + "0134", U5 + "0237"], "n in [4,10], j in [1,n-2] (35 equations); n = 11, 12 recorded"),
 ("N9b.4f", "Resonance locus: integer zeros M >= 2 of J_0,n-2 are {2..floor((n-1)/2)} through n = 12 (T20).", [U3 + "0161", U5 + "0136", U5 + "0235", U5 + "0236"], "every integer M in [2, Cauchy bound], n in [4,12]"),
 ("N9b.4g", "Reflection law read literally with the same M on both sides.", [U5 + "0134", U5 + "0237"], "n in [4,10], 35 equations"),
 ("N9b.4h", "Dobrushin contraction closed forms and lim M delta = A(n-1, floor((n-2)/2))/(n-2)!.", [U5 + "0135", U5 + "0229", U5 + "0230", U5 + "0231", U5 + "0232"], "n in [2,6], M in [2,9]; M = 30,030 recorded"),
 ("N9b.4i", "Ledger tallies (T15e 156 checks, T16-T20r) and the all-n symbolic proof.", [U5 + "0155", U5 + "0156"], "none"),
]
NOTES = {
 "N9b.1b": "The kernel's D (passthrough value a at b = 0) has reduced degree p on F_p, not p-1; the stated p-1 is the degree of D_poly = a*b^(p-2), which takes 0 at b = 0. FRICTION, recorded.",
 "N9b.1f": "Computed facts hold (|image| = p(p+1)/2, injective on unordered pairs, X+Y = a+b, XY = ab, reflection identity); the word 'non-mutuality' and the T13 claim are not defined in any readable source, so no reading was chosen.",
 "N9b.3e": "The claim holds: odd steps exactly {9, 17, 33} for n in [2,34] at every s of the window, and the mod-4 invariance holds. The registered mutant {9, 17, 33, 49} was expected to be refuted at n = 49, but u_49(0) is odd: 49 is a true odd step (the repository's universal-cascade outputs/check_arith.json lists the odd steps <= 200 as 1, 9, 17, 33, 49, 57, 89, ...). The FAIL is the prereg's mis-specified mutant, not the law.",
 "N9b.3f": "Expected FAIL, registered so: u_5(11) = -315,770 = 2 mod 4. What holds is the mod-2 statement: every u_n(11) for n in [2,8] is even, so lane 2 is blind there; the printed 'mod 4' is off by one power of 2 at n = 5.",
 "N9b.4d": "All five laws hold on all 282 pairs. The FAIL is the registered mutant 'a fit with n nodes (one too few) must fail a held-out check at every n': deg N_ij = n-1 at every n in [4,12], so n nodes determine N_ij exactly and the mutant passes everywhere. Finding: deg p_ij <= n-2, one less than the prereg's bound n.",
 "N9b.4f": "Root sets as stated at every n in [4,12]. The prereg's parenthetical predicted the mutant {2..floor(n/2)} to fail at n = 6, 8, 10, 12; it also fails at n = 4 (floor(4/2) = 2 gives {2}, the locus is empty). The gate is the registered refutation, which holds.",
 "N9b.4g": "Expected FAIL, registered so: the literal same-M reading holds for 5 of 35 equations; the -M reading of N9b.4e holds for 35 of 35.",
}
pre = D + "/prereg.md"
crit = []
for cid, claim, rids, win in C:
    obs = " ; ".join(re.sub(r"^GATE ", "", l) for l in blocks.get(cid, []))
    crit.append({"id": cid, "claim": claim, "rids": rids, "status": stat[cid], "window": win, "observed": obs, "note": NOTES.get(cid)})
LN = {"N9b.1d": ["3"], "N9b.2a": ["2", "3", "5", "7", "11", "13"], "N9b.2b": ["2", "3", "5", "7", "11", "13"], "N9b.2d": ["3", "5", "11"],
      "N9b.3d": ["5", "11", "13"], "N9b.3e": ["2"], "N9b.1e": ["3", "5", "7", "11", "13"], "N9b.1b": ["3", "5", "7", "11", "13"]}
FAM = {"N9b.4c": "residue:M^2-1 = 30,029 x 30,031 (star anchors)", "N9b.3d": "residue:505 square mod p"}
conn = []
for c in crit:
    res = "holds" if c["status"] == "PASS" else ("untested" if c["status"].startswith("BLOCKED") else "fails at %s" % c["id"])
    if c["id"] == "N9b.3e": res = "holds (claim); registered mutant not refuted at n = 49"
    if c["id"] == "N9b.4d": res = "holds (all five laws); registered mutant not able to fail"
    if c["id"] in LN:
        for r in c["rids"]:
            conn.append({"rid": r, "edge": {"lanes": LN[c["id"]]}, "basis": "COMPUTED", "test": c["id"], "result": res, "window": c["window"]})
    if c["id"] in FAM:
        conn.append({"rid": c["rids"][0], "edge": {"family": FAM[c["id"]]}, "basis": "COMPUTED", "test": c["id"], "result": res, "window": c["window"]})
conn.append({"rid": U5 + "0259", "edge": {"lanes": ["2", "3"]}, "basis": "MENTIONED", "test": "N9b.2e", "result": "untested", "window": "arithmetic only (6,144 = 2^11 x 3)"})
dag = [
 {"id": "N9b.D1", "claim": "T13 and 'non-mutuality of (X, Y)' as stated", "test": "N9b.1f", "inputs": "the notebook ledger entries T12-T13 (NINE65_v7) or the owner's sentence", "gate": "pass: the stated property of (X, Y) reproduced exactly under the stated definition; fail: any exhaustive disagreement", "status": "BLOCKED", "next": "obtain the definition"},
 {"id": "N9b.D2", "claim": "DKAM subcritical degree bound beyond the arithmetic 2 < 3", "test": "N9b.1d", "inputs": "QmnfNS_Extended.lean (t_infinite_dkam_ns) and the notebook's statement of the bound", "gate": "pass: the Lean statement builds and its hypotheses match deg <= 2 < rho(B5); fail: otherwise", "status": "BLOCKED", "next": "obtain the Lean file"},
 {"id": "N9b.D3", "claim": "T30 '10,510,500 checks' = 10 x 1,051,050", "test": "N9b.2e", "inputs": "the list of the ten check moduli", "gate": "pass: the ten moduli give 10,510,500 attempts with the stated misses; fail: otherwise", "status": "BLOCKED", "next": "obtain the list"},
 {"id": "N9b.D4", "claim": "'0/6,144 caught on bell x2' and T46 (6,144; 5,835; 5,712)", "test": "N9b.2e", "inputs": "the bell x2 dataset and the T46 fault set", "gate": "pass: the four counts reproduce exactly; fail: any differs", "status": "BLOCKED", "next": "obtain the dataset (the uploads that name it are also not restored in this container)"},
 {"id": "N9b.D5", "claim": "T15e '156 checks' and the T16-T20r tallies", "test": "N9b.4i", "inputs": "ledger definitions", "gate": "pass: the tallies reproduce; fail: otherwise", "status": "BLOCKED", "next": "obtain the ledger"},
 {"id": "N9b.D6", "claim": "all-n proof of the flux laws (O10)", "test": "N9b.4d", "inputs": "Faulhaber-sum derivation of N_ij(x) for general n", "gate": "pass: symbolic identities for every n; fail: a counterexample n", "status": "PENDING", "next": "derive N_ij in closed form; note deg N_ij = n-1 observed for n = 4..12"},
 {"id": "N9b.D7", "claim": "resonance locus {2..floor((n-1)/2)} beyond n = 12", "test": "N9b.4f", "inputs": "flux polynomials for n = 13..16", "gate": "pass: integer roots equal the locus; fail: otherwise", "status": "PENDING", "next": "rational-root search through divisors of the constant term"},
 {"id": "N9b.D8", "claim": "lane-2 odd-step set beyond n = 34", "test": "N9b.3e", "inputs": "series to order 201", "gate": "pass: odd steps equal the repository's list 1, 9, 17, 33, 49, 57, 89, 105, ...; fail: otherwise", "status": "PENDING", "next": "extend the series; this run already confirms n = 49 odd at s = 0"},
 {"id": "N9b.D9", "claim": "CRAM-run restatement of T30 and T30b with the corrected contract (17, 19 as extension lanes or sisters, read by transduce)", "test": "N9b.2a", "inputs": "the contract module through cram_preflight", "gate": "pass: the contract refuses all 1,051,050 single-lane faults that A = 11 misses; fail: any admitted", "status": "PENDING", "next": "write the CRAM run (N5.1d already shows the lock catches lane faults iff p | gcd(M, a))"},
 {"id": "N9b.D10", "claim": "the prereg's degree bound deg p_ij <= n is sharp", "test": "N9b.4d", "inputs": "the interpolated polynomials", "gate": "pass: some p_ij has degree n; fail: every p_ij has degree <= n-2", "status": "FAIL", "next": "observed deg N_ij = n-1, so deg p_ij <= n-2 at every n in [4,12]; carry the sharper bound into D6"},
]
fr = [
 "Ledger ids T11-T49 belong to a notebook ledger not in this repository; the statements were tested.",
 "Prereg edit before registration (resumed session, 2026-12-30): one paragraph added to section 1 saying that six upload texts (2b252e83, 8471fae9, d55a71ce, a058e47c, 4c4150a3, b8bfee48) are not in this container and are printed as BLOCKED(input missing) in the search record, that no gate reads an upload, and that no numpy / mpmath / flint is used. Nothing else in the prereg changed; the copy before the edit is _explore/prereg_before_resume_edit.md.",
 "Two development runs of run.py were made before the registered run (same container). After the first, three diagnostics were added (per-n degree table for N9b.4d, the odd-step list to n = 49 for N9b.3e) and the N9b.4f mutant gate was set to the registered wording (the mutant must be refuted); the first draft had also gated the parenthetical list of failing n, which misses n = 4. All FAILs below are reported as observed.",
 "Kernel D with passthrough value a at b = 0 has reduced degree p, not the stated p-1 (which is D_poly's degree).",
 "5th_2 section 4.1 says u_n(11) = 0 mod 4 for n = 2..8; u_5(11) = -315,770 = 2 mod 4. The statement holds mod 2.",
 "The printed reflection law needs -M on the right side: literal same-M form holds 5 of 35, the -M form 35 of 35.",
 "'Reading R_1 directly restores full visibility' holds per lane only for slips coprime to the lane: R_1 = -6,144 is invisible to lanes 2 and 3.",
 "Prereg mutant errors found by the run: (a) u_49(0) is odd, so {9, 17, 33, 49} is not a false set at 49 (the repository lists 49 as an odd step); (b) deg N_ij = n-1, so an n-node fit is not one node too few; (c) the {2..floor(n/2)} locus mutant also fails at n = 4.",
 "The step-3 criterion 'iff 505 is a square mod p' also holds at p = 5 (505 = 0 mod 5, blind class {3}).",
]
r = {"tid": "N9b", "title": "Phase 9.1-9.3: operator atlas and subcriticality, blindness removal (T30, T30b), Ramanujan cascade defect recovery, Holte carry-chain observer",
     "run_kind": "offline exact-integer batch", "prereg_sha256": hashlib.sha256(open(pre, "rb").read()).hexdigest(),
     "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1)
with open(os.path.dirname(os.path.dirname(D)) + "/connections/N9b.jsonl", "w") as f:
    for c in conn:
        f.write(json.dumps(c) + "\n")
from collections import Counter
print(Counter(c["status"].split("(")[0] for c in crit), "connections", len(conn))
