import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()
_m = re.search(r"table built: N_eff = (\d+) of (\d+)", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out.txt")).read())
NE, NN = int(_m.group(1)), int(_m.group(2))
W = "m <= N_eff = %s (%s)" % (format(NE, ","), "full table" if NE == NN else "partial table: the time guard fired before %s" % format(NN, ","))
R = ["U04-prime-family:0015", "U04-prime-family:0016", "U05-fifth2-offbyone:0017"]
def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid
ids = ["P2.1a", "P2.1b", "P2.1c", "P2.1d", "P2.1e", "P2.2a", "P2.2b", "P2.2c", "P2.2d", "P2.2e", "P2.2f", "P2.2g", "P2.2h", "P2.2i", "P2.2j", "P2.2k",
       "P2.3a", "P2.3b", "P2.4a", "P2.4b", "P2.4c", "P2.4d", "P2.4e", "P2.5a", "P2.5b", "P2.5c", "P2.5d", "P2.6a", "P2.6b", "P2.6c", "P2.6d", "P2.6e", "P2.6f", "P2.7a", "P2.7b", "P2.7c", "P2.8a", "P2.8b", "P2.8c"]
rid = {"P2.2e": ["U04-prime-family:0027", "U04-prime-family:0026"], "P2.2f": ["U04-prime-family:0026", "U05-fifth2-offbyone:0019"], "P2.2g": ["U04-prime-family:0026"], "P2.2h": ["U04-prime-family:0026"],
       "P2.4a": ["U04-prime-family:0021"], "P2.4b": ["U04-prime-family:0021"], "P2.4c": ["U04-prime-family:0021"], "P2.5c": ["U05-fifth2-offbyone:0025", "U05-fifth2-offbyone:0026"],
       "P2.7a": ["U04-prime-family:0033", "U05-fifth2-offbyone:0031"], "P2.7b": ["U04-prime-family:0033"], "P2.7c": ["U04-prime-family:0033"], "P2.8a": ["U04-prime-family:0020", "U04-prime-family:0118", "U03-fifth-operator:0017"]}
edge = lambda n: {"lanes": ["5", "7", "11"]} if n[:4] in ("P2.2", "P2.3", "P2.6", "P2.7") else {"family": "partition congruences"}
note = {"P2.2f": "Predicted FAIL in the prereg: the 10.5% is a small-window figure (21 of the first 200 values); in the full window the best delta at l = 13 is still delta 6, at 9.66%.",
        "P2.2h": "Predicted FAIL in the prereg: the 0% is the value over the first 20 values; over the full window the classes have 2,364 and 205 hits.",
        "P2.5c": "Predicted FAIL in the prereg at (7,3) and (7,4): the 7-power congruence holds with exponent floor(a/2)+1 (P2.5b passes), not a."}
sp = {n: dict(claim=claim(n), rids=rid.get(n, R), window=W, edge=edge(n), note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P2-D1", "claim": "{5,7,11} are the only primes with a first-order rate-1 class, for every l and every n. Observed so far: true for l <= 10,000 and m <= 1,100,006 (P2.2b and P2.2k pass in that window).", "test": "P2.2b, P2.2k", "inputs": "longer table; l > 10,000", "gate": "pass: 0 survivors in each extended window", "status": "PENDING", "next": "extend l beyond 10,000 and the table beyond 1,100,006; the all-l, all-n statement is the theory side (P3; literature pointers Kiming-Olsson 1992, Ahlgren-Boylan 2003, not read here)"},
 {"id": "P2-D2", "claim": "The skill's 'proved computationally'.", "test": "P2.2", "inputs": "this window", "gate": "a finite window is a witness, not a proof", "status": "PASS", "next": "state the window with the claim (m <= 1,100,006 here)"},
 {"id": "P2-D3", "claim": "Rate-1 status is associated with l mod 4.", "test": "P2.4b", "inputs": "primes 5 to 101", "gate": "exact Fisher test", "status": "PASS", "next": "three positives give almost no power (p = 1); no further test defined"},
 {"id": "P2-D4", "claim": "The rule class delta = 24^-1 mod l sits above chance for l >= 13.", "test": "P2.2f, P2.2i, P2.6d", "inputs": "full table", "gate": "z^2 of the class against chance", "status": "PENDING", "next": "observed: (13,6) rho 1.2561 with z^2 462.55 and (23,1) rho 1.1368 with z^2 40.71 are the two largest z^2 of 1,133 classes; a longer table and a preregistered test of the rule class for l = 13..101 is next"},
 {"id": "P2-D5", "claim": "Lanes 2 and 3 in the l >= 5 theory.", "test": "none defined", "inputs": "-", "gate": "-", "status": "PENDING", "next": "define a test with Acid's reading of lanes 2 and 3"},
 {"id": "P2-D6", "claim": "5 is an exception because it ramifies in Q(sqrt 5).", "test": "none defined (MENTIONED)", "inputs": "-", "gate": "-", "status": "PENDING", "next": "state the mechanism, then preregister"},
]
fr = ["The skill's 'best delta gives 10.5%' is the rate of delta 6 over its first 200 values and 'best shift' is 13 of 100; the skill gives no window (P2.2e reproduces both; P2.2f records the window dependence).",
      "P2.2g reproduces the repository's '23 and 73 give 0%' over n = 0..19; P2.2h records the full-window hits.",
      "P2.5c replicates the register's note that p(243) has 7-adic valuation 2.",
      "Run deviations, stated here and not affecting any gate: the P2.1a fingerprint hashes p(n) in hexadecimal (not decimal), and the printed numbers carry no thousands separators."]
build("P2", "Ramanujan congruences p(5n+4), p(7n+5), p(11n+6) and the completeness of {5,7,11} in the tested window", "offline exact-integer batch", sp, dag, fr)
