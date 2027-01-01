import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P6.1a", "P6.1b", "P6.1c", "P6.1d", "P6.2a", "P6.3a", "P6.4a", "P6.5a", "P6.6a"]
rid = {"P6.1a": ["U04-prime-family:0003", "U04-prime-family:0037"], "P6.1b": ["U03-fifth-operator:0016"], "P6.1c": ["U03-fifth-operator:0016", "U04-prime-family:0037"], "P6.1d": ["U03-fifth-operator:0016"],
       "P6.2a": ["U04-prime-family:0056", "U04-prime-family:0057"], "P6.3a": ["U04-prime-family:0056", "U04-prime-family:0146"], "P6.4a": ["U04-prime-family:0037", "U04-prime-family:0038"],
       "P6.5a": ["U04-prime-family:0014", "U04-prime-family:0056", "U04-prime-family:0057"], "P6.6a": ["U03-fifth-operator:0016", "U04-prime-family:0037"]}
win = {"P6.1": "primes <= 10^6", "P6.2": "residues of the three power bases (counting only)", "P6.3": "residues mod 30030, 3003, 210", "P6.4": "S6 and 10000", "P6.5": "residues mod 210", "P6.6": "upload texts"}
lanes = {"P6.1": ["2", "3", "5", "7", "11", "13"], "P6.2": ["3", "5", "7", "11", "13"], "P6.3": ["3", "7", "11", "13", "2", "5"], "P6.4": ["2", "5", "3", "7", "11", "13"], "P6.5": ["2", "3", "5", "7"], "P6.6": ["13"]}
note = {"P6.1b": "N*(30030) = 464,561 exactly as U03-fifth-operator:0016 states; N* of 3003 is 89,519, inside the skill's 150,000.",
        "P6.1d": "Under my reading (largest exact dispersion over the four transport lanes), the missing classes spread most unevenly mod 3 (81 vs 96), with 13 second (1.0123 against 1.2711). The mod-13 histogram leans to the upper residues (classes 1..4 hold 40 of 177, classes 9..12 hold 70). 'Clustering in the 13-lane' may name that lean or another measure; the statement stays open for Acid's definition.",
        "P6.5a": "Without the definition no candidate gives all four numbers. K3 and K6 give twin 75.0% exactly, K1 and K5 give SG 68.75% exactly; none separates twin from cousin, which the skill's table does (75.0 vs 87.5).",
        "P6.6a": "Waiting on the skill text."}
sp = {n: dict(claim=claim(n), rids=rid[n], window=win[n[:4]], edge={"lanes": lanes[n[:4]]}, note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P6-D1", "claim": "M = 30030 is fully occupied by primes first at 464,561.", "test": "P6.1b", "inputs": "primes to 10^6", "gate": "N* exact", "status": "PASS", "next": "none needed in this window"},
 {"id": "P6-D2", "claim": "The 177 missing classes at 150,000 cluster in the 13-lane.", "test": "P6.1d", "inputs": "the 177 classes", "gate": "my dispersion reading", "status": "FAIL",
  "next": "the dispersion is largest mod 3; mod 13 shows an upward lean (40 vs 70 in the outer four classes). Ask Acid what 'clustering' measures (lean, a gap, a run), then preregister that statistic with a shuffle control over unit classes"},
 {"id": "P6-D3", "claim": "Unit survival does not depend on the exponents of the base.", "test": "P6.2a", "inputs": "three bases", "gate": "equal Fractions", "status": "PASS", "next": "none; the CRT product shows why (only the prime support enters)"},
 {"id": "P6-D4", "claim": "Forbidden carry ratios twin 75.0, SG 68.75, cousin 87.5, sexy 93.75, Goldbach 43.75 on [2,3,5,7].", "test": "P6.5a", "inputs": "residues mod 210", "gate": "a candidate matching all four", "status": "BLOCKED",
  "next": "the definition is the missing input: read it in the skill text when attached, or ask Acid; the six candidates printed here are the starting table"},
 {"id": "P6-D5", "claim": "Anchor re-read of the skill's numbers.", "test": "P6.6a", "inputs": "skill text", "gate": "anchor found", "status": "BLOCKED", "next": "attach the skill text"},
]
fr = ["F1. 'Clustering in the 13-lane' has no stated measure; P6.1d used an exact dispersion statistic as my reading. Under it 3, not 13, is the most uneven lane; this is a statement about my reading, not about the skill's.",
      "F2. No definition of 'forbidden carry ratio' exists in the sources available here; the six candidates are mine, and two numbers of the table (twin 75.0, SG 68.75) are each matched by some candidate.",
      "F3. K1 gives 68.75% for twin, cousin and SG alike on 210, as computed by hand in the prereg."]
build("P6", "Saturation of the tiers and of M by primes, unit survival on power bases, the decimal scale, the forbidden-carry table", "offline exact-integer batch", sp, dag, fr)
