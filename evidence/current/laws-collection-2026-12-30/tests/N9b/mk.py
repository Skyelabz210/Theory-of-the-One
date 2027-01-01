import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(D))
from mkresult import build
pre = open(os.path.join(D, "prereg.md")).read()
out = open(os.path.join(D, "out.txt")).read()
ORDER = ["N9b.1a", "N9b.1b", "N9b.1c", "N9b.1d", "N9b.1e", "N9b.1f", "N9b.2a", "N9b.2b", "N9b.2c", "N9b.2d", "N9b.2e",
         "N9b.3a", "N9b.3b", "N9b.3c", "N9b.3d", "N9b.3e", "N9b.3f", "N9b.4a", "N9b.4b", "N9b.4c", "N9b.4d", "N9b.4e", "N9b.4f", "N9b.4g", "N9b.4h", "N9b.4i"]
def claim(nid):
    m = re.search(r"^### %s (.+)$" % re.escape(nid), pre, re.M)
    sec = pre.split("### %s " % nid, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    c = re.search(r"Claims?[^:]*: (.+?)(?:\n|$)", sec)
    return (m.group(1).strip() + (". " + c.group(1) if c else ""))[:500]
SRC = {"1": "U03-fifth-operator:L449-466 (Phase 9 item 1)", "2": "U03-fifth-operator:L449-466 (Phase 9 item 2); 8471fae9-Off_by_one.txt:L371-381",
       "3": "U03-fifth-operator:L192-262 (cascade); universal-cascade-2026-12-27 paper", "4": "U03-fifth-operator:L449-466 (Phase 9 item 3); tools/check_compendium_claims.py A16"}
EDGE = {"1": {"family": "12-operator atlas and the subcriticality floor rho(B5) = 3", "lanes": ["3", "5", "7", "11", "13"]},
        "2": {"family": "check-lane blindness (shared factor with M)", "lanes": ["11", "17", "19", "23"]},
        "3": {"family": "Ramanujan cascade defect recovery and lane blindness", "lanes": ["2", "3", "5", "7", "11", "13"]},
        "4": {"family": "Holte carry-chain observer"}}
WIN = {n: "as registered for %s (exhaustive within its stated window)" % n for n in ORDER}
NOTE = {
 "N9b.1f": "Computed facts printed in out.txt (RECORD lines); the word non-mutuality is not defined in any source I can read, so no reading is chosen (DAG N9b.D1).",
 "N9b.2e": "Arithmetic recorded only (factorizations); nothing fitted (DAG N9b.D3, N9b.D4).",
 "N9b.3e": "3e.1 and 3e.2 pass: within n in [2,34] the odd steps are exactly {9,17,33} at every s of the window, and u_n(s) = u_n(0) mod 4. The mutant gate fails, and the reason is a fact about the series, not the scanner: u_49(s) is odd for 65 of 65 values of s, so the set {9,17,33,49} is not wrong at 49. I had expected 49 to be even (my assumption in the prereg that the exceptions are 2^k + 1). Next: DAG N9b.D8 extends the window (the odd steps beyond 34 begin 49 at s = 0).",
 "N9b.3f": "Predicted FAIL in the prereg: the sentence says u_n(11) = 0 mod 4 for n = 2..8; observed u_5(11) = -315770 = 2 mod 4. What holds: u_n(11) is even for every n in [2,8] (lane 2 is blind mod 2), with the 2-adic valuations recorded.",
 "N9b.4d": "4d.1 to 4d.5 pass on all 282 pairs. The mutant gate fails because the polynomials have lower degree than my bound D9 allowed: the maximum degree of N_ij is n - 1 for every n in [4,12], so n nodes already determine it and a fit with one node fewer is still exact. Recorded; this tightens D9 (deg N_ij <= n - 1, so deg p_ij <= n - 2) in the window.",
 "N9b.4f": "Both wrong loci are refused. The prereg's parenthetical for {2..floor(n/2)} lists n = 6, 8, 10, 12; the run shows n = 4 as well (floor(4/2) = 2 while the n = 4 root set is empty), a slip in my prereg, noted and corrected here.",
 "N9b.4g": "Predicted FAIL in the prereg: the literal same-M reading holds on 5 of 35 equations; the -M reading (N9b.4e) holds on 35 of 35.",
 "N9b.4i": "Not computed; the source itself lists the all-n proof as Open Obligation O10.",
}
sp = {n: dict(claim=claim(n), rids=[SRC[n[4]]], window=WIN[n], edge=EDGE[n[4]], note=NOTE.get(n, "")) for n in ORDER}
dag = [
 {"id": "N9b.D1", "claim": "T13 and the non-mutuality of (X,Y).", "test": "reproduce a stated property under its stated definition", "inputs": "the notebook ledger T12-T13 or Acid's sentence", "gate": "exhaustive agreement", "status": "BLOCKED", "next": "Acid supplies the definition"},
 {"id": "N9b.D2", "claim": "The DKAM subcritical degree bound beyond the arithmetic 2 < 3.", "test": "read the Lean statement", "inputs": "QmnfNS_Extended.lean (t_infinite_dkam_ns)", "gate": "statement matches deg <= 2 < rho", "status": "BLOCKED", "next": "attach the notebook repository"},
 {"id": "N9b.D3", "claim": "T30 '10,510,500 checks'.", "test": "N9b.2 with the ten check moduli", "inputs": "the list of ten moduli", "gate": "count reproduced", "status": "BLOCKED", "next": "Acid supplies the list (10,510,500 = 10 x 1,051,050 is recorded)"},
 {"id": "N9b.D4", "claim": "'0/6,144 caught on bell x2' and T46 (6,144; 5,835; 5,712).", "test": "rerun the detectors on the dataset", "inputs": "the bell x2 dataset and the T46 fault set", "gate": "counts reproduced", "status": "BLOCKED", "next": "Acid supplies the dataset"},
 {"id": "N9b.D5", "claim": "T15e '156 checks' and the T16 to T20r tallies.", "test": "count under the ledger's definition", "inputs": "the ledger", "gate": "tallies reproduced", "status": "BLOCKED", "next": "Acid exports the ledger"},
 {"id": "N9b.D6", "claim": "All-n proof of the flux laws (O10).", "test": "Faulhaber-sum derivation of N_ij(x) for general n", "inputs": "the chain definition", "gate": "symbolic identity", "status": "PENDING", "next": "derive; the run adds that deg N_ij = n - 1 for n in [4,12], a bound the derivation can target"},
 {"id": "N9b.D7", "claim": "The resonance locus beyond n = 12.", "test": "rational-root search for n = 13 to 16", "inputs": "interpolated p_(0,n-2)", "gate": "roots = {2..floor((n-1)/2)}", "status": "PENDING", "next": "extend the exact window"},
 {"id": "N9b.D8", "claim": "The lane-2 odd-step set beyond n = 34.", "test": "series to order 201, compare with the paper's functional equation", "inputs": "the cascade series", "gate": "the odd set matches the paper's description", "status": "PENDING", "next": "observed so far: u_49(s) odd for every s of the window (out.txt); extend and state the rule the set follows"},
 {"id": "N9b.D9", "claim": "CRAM-run restatement of T30 and T30b through the contract.", "test": "declare 17, 19 as extension lanes or sisters and read by transduce", "inputs": "the corrected contract", "gate": "the contract refuses all 1,051,050 single-lane faults that A = 11 misses", "status": "PENDING", "next": "write the prereg as N9c"},
]
fr = ["The ledger ids T11 to T49 belong to a notebook ledger that is not in this repository; the statements are tested (stated once).",
      "The upload texts quoted in the prereg are not in this environment; their statements are tested as the prereg quotes them.",
      "D3 (D_poly = a*b^(p-2), I_poly = x^(p-2)) is my reading of the named polynomials. The kernel D with its passthrough value a at b = 0 has degree p, not p-1 (recorded in N9b.1b).",
      "N9b.3d.5 wording: 'reading R_1 directly restores full visibility' holds for a slip coprime to every lane; for the stated e_1 = 6,144 = 2^11 x 3, lanes 2 and 3 do not see R_1.",
      "N9b.4f: the prereg's list of n where the locus {2..floor(n/2)} fails omitted n = 4. The first run.py compared the failing set with that list and showed the mutant as not refused; I changed the gate to 'refused when it fails at some n' (the prereg asks only that the wrong locus is not accepted) and print the observed set beside the listed one. The same change was made for the second wrong locus, whose observed set equals the listed one. Two RECORD lines were added (odd steps to 49, maximum degree of N_ij). The registered run (out.txt) is the run after these changes; the prereg is unchanged."]
build("N9b", "Phase 9 items 1 to 3: operator atlas and subcriticality, check-lane blindness (T30, T30b), Ramanujan cascade defect recovery, Holte carry-chain observer", "offline exact-integer batch", sp, dag, fr)
r = json.load(open(os.path.join(D, "result.json")))
for c in r["criteria"]:
    sec = out.split("\n%s  " % c["id"], 1)[1].split("\nSTATUS ", 1)[0]
    gl = [l[5:] for l in sec.splitlines() if l.startswith("GATE ")]
    rl = [l[7:] for l in sec.splitlines() if l.startswith("RECORD ")]
    c["observed"] = " || ".join((gl + rl)[:4])[:900]
for k in r["connections"]:
    c = next(x for x in r["criteria"] if x["id"] == k["test"])
    k["result"] = ("holds in the window: " if c["status"] == "PASS" else "status %s: " % c["status"]) + c["observed"][:300]
json.dump(r, open(os.path.join(D, "result.json"), "w"), indent=1, ensure_ascii=False)
