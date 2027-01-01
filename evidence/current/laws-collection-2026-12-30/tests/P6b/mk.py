import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P6b.1a", "P6b.1b", "P6b.1c", "P6b.1d", "P6b.1e", "P6b.1f", "P6b.1g", "P6b.1h", "P6b.2a", "P6b.2b", "P6b.2c", "P6b.3a"]
SK = "skill:prime-family-spacetime"
rid = {n: [SK + ":carry-forbidden-ratios"] for n in ids[:8]}
rid.update({"P6b.2a": [SK + ":safe-shell", "U03-fifth-operator:0016"], "P6b.2b": [SK + ":safe-shell"], "P6b.2c": [SK + ":safe-shell"], "P6b.3a": [SK + ":carry-forbidden-ratios", SK + ":safe-shell"]})
win = {"P6b.1": "prime pairs p <= N, N from 10^3 to 10^6; six bases", "P6b.2": "primes <= 150,000 on 30,030 (control 10^6)", "P6b.3": "uploads"}
lanes = {"P6b.1": ["2", "3", "5", "7", "11", "13"], "P6b.2": ["3", "13"], "P6b.3": ["13"]}
note = {"P6b.1c": "Each of the 30 cells matches at some N of the grid, but not all at one N: at N = 5,000 to 100,000 all match except one cell of the 30,030 column (d = 210 at 10^4, d = 30 at 10^5). The skill's table reads as a carry-vector count over prime pairs in a window near 10^4 to 10^5.",
        "P6b.1e": "G-a gives 8 of 16 states (1/2) at all three N; the skill's 7/16 needs 9 states, so the skill's Goldbach construction differs from G-a.",
        "P6b.2a": "The projection mod 2,310 is full, and so are mod 2,730, 4,290 and 6,006; mod 10,010 (lane 3 dropped) has 1 missing class.",
        "P6b.2b": "The gate passes: whole missing fibres occur only along lane 3 (Z_3 = 2); Z_5 = Z_7 = Z_11 = Z_13 = 0.",
        "P6b.2c": "Under the per-lane distribution reading, lane 13 holds the largest share of missing classes at the upper residues (106/177 with c > 13/2); lane 11 has the largest single-class concentration (230/177), lane 13 second (76/59)."}
sp = {n: dict(claim=claim(n), rids=rid[n], window=win[n[:5]], edge={"lanes": lanes[n[:5]]}, note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P6b-D1", "claim": "The forbidden carry ratio is 1 - |V|/2^k, with V the mixed-radix carry vectors of p + d over prime pairs in a window.", "test": "P6b.1b-P6b.1d", "inputs": "prime pairs <= 10^6", "gate": "210 row exact; 29 of 30 table cells; SG 11/16", "status": "PASS",
  "next": "ask Acid to confirm the construction, and whether the window is p <= N or p + d <= N (the last cell of the 30,030 column depends on it)"},
 {"id": "P6b-D2", "claim": "Which window reproduces all 30 cells at once.", "test": "P6b.1c", "inputs": "a finer N grid between 5,000 and 100,000, and the p + d <= N window", "gate": "30 of 30", "status": "PENDING", "next": "finer grid and the second window form"},
 {"id": "P6b-D3", "claim": "The Goldbach construction behind 7/16.", "test": "P6b.1e", "inputs": "Acid's construction (which pairs, which n)", "gate": "7/16 on 210", "status": "PENDING", "next": "try p + q = n for a single n against all n, and q + p against p + q"},
 {"id": "P6b-D4", "claim": "Where the 177 missing signatures cluster.", "test": "P6b.2a-P6b.2c", "inputs": "Acid's choice of measure", "gate": "the measure Acid names singles out 13", "status": "PENDING",
  "next": "two readings give different lanes: the fibre reading points at 3, the upper-residue share points at 13; ask Acid which one the skill means"},
 {"id": "P6b-D5", "claim": "C(d, B) = F_actual / F_product, observed range 0.49 to 1.71.", "test": "none yet", "inputs": "the Hardy-Littlewood product form used", "gate": "range reproduced", "status": "PENDING", "next": "fix F_product with Acid, then preregister"},
]
fr = ["F1. The carry vector uses mixed-radix digits; A2 keeps mixed radix out of CRAM paths. Used here only to reproduce a recorded measurement offline; no CRAM result rests on it.",
      "F2. The construction was reconstructed by fitting the skill's table before the prereg (disclosed in it); the blind parts of this run are SG, Goldbach, the window scan, the three properties and the 13-lane nodes.",
      "F3. The table depends on the window of primes: 29 of 30 cells at N = 5,000 to 100,000, 27 at 10^6, 21 in the limit form over one period."]
build("P6b", "Forbidden carry ratio and the 13-lane clustering under the skill's definitions", "offline exact-integer batch", sp, dag, fr)
