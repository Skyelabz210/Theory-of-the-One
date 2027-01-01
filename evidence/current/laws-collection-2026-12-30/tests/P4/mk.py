import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P4.1a", "P4.1b", "P4.1c", "P4.1d", "P4.1e", "P4.2a", "P4.2b", "P4.3a", "P4.3b", "P4.3c", "P4.3d", "P4.4a", "P4.4b", "P4.4c", "P4.5a", "P4.5b", "P4.5c", "P4.6a"]
G1 = ["U06-briefing-cascade:0037", "tools-01:0049"]
FAM = ["U04-prime-family:0014", "U04-prime-family:0054", "U04-prime-family:0057", "U04-prime-family:0146", "U06-briefing-cascade:0019"]
rid = {"P4.1": G1, "P4.2": ["U06-briefing-cascade:0037"], "P4.3": FAM, "P4.4": ["U06-briefing-cascade:0038", "U06-briefing-cascade:0039", "tools-01:0053", "tools-01:0098"],
       "P4.5": ["U04-prime-family:0031", "U04-prime-family:0146"], "P4.6": G1 + ["U06-briefing-cascade:0038", "U06-briefing-cascade:0039"]}
win = {"P4.1": "primes up to next_prime(10^6)", "P4.2": "primes <= 101; recorded to 10^6", "P4.3": "p <= 10^6", "P4.4": "pairs with larger member <= 10^6",
       "P4.5": "residues mod 3003 and 30030; prime pairs with p + g <= 10^6", "P4.6": "upload texts"}
lanes = {"P4.1": ["11", "13"], "P4.2": ["5", "7", "11", "13"], "P4.3": ["2", "3", "5", "7", "11", "13"], "P4.4": ["3", "5", "7", "11", "13"], "P4.5": ["3", "7", "11", "13", "2", "5"], "P4.6": ["11", "13"]}
note = {"P4.1b": "The ratio is exactly 2 for the window (11, 100] named by the repository (tools-01:0049) and grows with x: 2.777467 at 10^3, 5.790846 at 10^6. The statement holds with its window.",
        "P4.1c": "Among all upper windows (11, x] with x <= 10^6, x in [97, 100] is the only interval that gives exactly 2.",
        "P4.4a": "With the scope of tools-01:0098 (both members >= 5), (11, 13) is the only twin pair with exactly one member in {5, 7, 11}; without it, (3, 5) is a second one (F3).",
        "P4.5b": "On the transport core alone, gaps tie in classes (6, 12, 18, 24, 30 tie). On S6 the parking lane 5 lifts 10, 20 and 30, making 30 the unique strongest and 2, 4, 8, 16 the weakest: the skill's ordering is the S6 ordering.",
        "P4.5c": "The shares printed are counts over pi(10^6); the skill's 33.2% and 24.9% use a denominator not available here (P4.6).",
        "P4.6a": "Waiting on the skill text and Prime_family_forced."}
sp = {n: dict(claim=claim(n), rids=rid[n[:4]], window=win[n[:4]], edge={"lanes": lanes[n[:4]]}, note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P4-D1", "claim": "Mean gap <= 11 is 11/5 and mean gap over (11, 100] is 22/5: ratio exactly 2.", "test": "P4.1a-c", "inputs": "primes to 10^6", "gate": "exact Fractions", "status": "PASS",
  "next": "the window (11, 100] is the only one up to 10^6 giving exactly 2; if the doubling is meant to carry a structural reading, name what fixes 100 as the upper edge (one decade above the lane primes?) and test that reading"},
 {"id": "P4-D2", "claim": "Uniqueness of (11, 13) and (7, 11) among twin and cousin pairs.", "test": "P4.4a-b", "inputs": "pairs to 10^6", "gate": "exact lists", "status": "PASS",
  "next": "the lists can only change below 13 (S_R is {5, 7, 11}), so the window is complete; keep the scope 'both members >= 5' with the twin statement"},
 {"id": "P4-D3", "claim": "Gap 30 is the strongest corridor and 2, 4, 8, 16 the weakest.", "test": "P4.5b-c", "inputs": "residues mod 3003, 30030; primes to 10^6", "gate": "ordering", "status": "PASS",
  "next": "the transport core alone ties 6..30; the separation comes from parking lane 5. Re-read the skill's 33.2% / 24.9% with its denominator (P4.6) and preregister the comparison"},
 {"id": "P4-D4", "claim": "'7 bridge: verified 74% of gap-6 information' (U04-prime-family:0031, U06-briefing-cascade:0017).", "test": "none defined", "inputs": "-", "gate": "-", "status": "PENDING",
  "next": "needs the definition of 'gap-6 information' from the skill text or Acid; then preregister"},
 {"id": "P4-D5", "claim": "Anchor re-read of the skill's family tables and percentages.", "test": "P4.6a", "inputs": "uploads", "gate": "anchor found", "status": "BLOCKED", "next": "attach the skill text"},
]
fr = ["F1. The brief's own 'known correction' (mine) says 4.40 is only the mean over 19..37 and that broader windows give 1.5 to 1.7. The repository's window (11, 100] gives 22/5 exactly; broader windows give ratios that grow (2.78 at 10^3, 5.79 at 10^6). The brief's numbers are corrected here; the owner's statement holds with its window.",
      "F2. U06-briefing-cascade:0037 prints 25.33 on the {13, 23, 73} line; the following gaps give 16/3 = 5.333333, which the record's own 2.00x needs. Read as a stray digit.",
      "F3. U06-briefing-cascade:0038: (3, 5) also has exactly one member in {5, 7, 11}; the scope 'both members >= 5' of tools-01:0098 makes the statement exact.",
      "F4. P4.1d: the n = 5 value 18/11 was computed by hand in the prereg and observed.",
      "F5. SG r = 3 is the one SG prime with r = 0 mod 3; the mod-3 statement was gated for r > 3."]
build("P4", "Prime gaps, family pairs inside S6, uniqueness statements and gap corridors", "offline exact-integer batch", sp, dag, fr)
