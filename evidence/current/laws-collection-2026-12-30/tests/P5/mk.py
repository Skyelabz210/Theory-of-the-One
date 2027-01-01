import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P5.1a", "P5.1b", "P5.1c", "P5.2a", "P5.2b", "P5.3a", "P5.3b", "P5.3c", "P5.3d", "P5.4a", "P5.4b", "P5.4c", "P5.5a", "P5.5b", "P5.6a"]
RU = ["U01-register-I-IV:0033", "U01-register-I-IV:0036", "U01-register-I-IV:0039", "U01-register-I-IV:0057"]
rid = {"P5.1a": RU + ["core-laws-01:0011"], "P5.1b": RU, "P5.1c": ["U01-register-I-IV:0057"], "P5.2a": ["U02-register-V-VII:0001", "U02-register-V-VII:0006"], "P5.2b": ["U02-register-V-VII:0007"],
       "P5.3a": RU, "P5.3b": RU, "P5.3c": RU, "P5.3d": ["U02-register-V-VII:0007"], "P5.4a": RU, "P5.4b": RU, "P5.4c": RU,
       "P5.5a": ["U03-fifth-operator:0066", "U03-fifth-operator:0088", "U01-register-I-IV:0024"],
       "P5.5b": ["U01-register-I-IV:0024", "U01-register-I-IV:0045", "U01-register-I-IV:0049", "U01-register-I-IV:0062", "U01-register-I-IV:0078", "U01-register-I-IV:0093"], "P5.6a": RU}
W = "primes 17 <= l <= 10^6 (78,492)"
win = {"P5.1a": "units mod 40, 5, 28, 120", "P5.1b": "primes l <= 10^6 and W", "P5.1c": "primes 7 <= l <= 10^6", "P5.2a": "primes 5 <= l <= 5000", "P5.5a": "l in S6 and 17, 19, 23", "P5.5b": "conductors; U01 and U02 records", "P5.6a": "upload"}
lanes = {"P5.1": ["2", "3", "5", "7"], "P5.2": ["2", "3", "11", "13"], "P5.3": ["2", "3", "5", "7"], "P5.4": ["2", "3", "5", "7", "11", "13"], "P5.5": ["2", "3", "5", "7", "11", "13"], "P5.6": ["5", "7"]}
note = {"P5.3c": "17 of the 36 rule x flag pairs show an association on 78,492 primes, every one at the rate the sieve predicts from residue classes alone (largest |observed - predicted| 0.0054, every binomial p above 0.30). None is left over: the presence rules carry no association with the prime families beyond the congruence conditions of the families.",
        "P5.3d": "The register's own result (brightness does not predict presence, over 66 primes) holds on 78,492 primes for A, B, G and C.",
        "P5.4c": "The pipeline has power: a planted rule that depends on the twin flag beyond residues is found and left over (p < 10^-818 against the sieve band).",
        "P5.5b": "Every symbol in a register presence or sign record has d in {-3, -2, 2, 5, 7, 10}, primes {2, 3, 5, 7}: the dark lanes. 13 enters as a conductor only in U01-register-I-IV:0093, the star-lattice reach law (13/l), not a presence or sign rule.",
        "P5.6a": "Waiting on the upload 76fe3f32."}
sp = {n: dict(claim=claim(n), rids=rid[n], window=win.get(n, W), edge={"lanes": lanes[n[:4]]}, note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P5-D1", "claim": "Associations between presence rules and prime families are forced by the families' congruence conditions.", "test": "P5.3c with P5.4 controls", "inputs": "78,492 primes", "gate": "0 left over", "status": "PASS",
  "next": "extend to 10^8 primes in a fresh run to tighten the band, and add the family B and C sign rules (L7, L8) as further rules"},
 {"id": "P5-D2", "claim": "The conductors of the presence and sign rules lie in the dark lanes {2, 3, 5, 7}.", "test": "P5.5b", "inputs": "U01, U02 records", "gate": "prime factors", "status": "PASS",
  "next": "re-run on the upload text itself (P5.6a) so that no rule outside the extracted records is missed"},
 {"id": "P5-D3", "claim": "13 as a conductor: the star-lattice reach law (13/l) of U01-register-I-IV:0093.", "test": "none yet", "inputs": "-", "gate": "-", "status": "PENDING",
  "next": "test the reach law 24 S_n - 1 = (12n - 6)^2 - 13 against the classes n = (6 +- sqrt 13) 12^-1 mod l for primes to 10^5, preregistered"},
 {"id": "P5-D4", "claim": "Anchor re-read of the rules in the upload.", "test": "P5.6a", "inputs": "upload 76fe3f32", "gate": "anchor found", "status": "BLOCKED", "next": "attach the upload"},
]
fr = ["F1. The association window starts at 17; the six lane primes are shown one by one in P5.5a.",
      "F2. The pair-flag predictions use the Hardy-Littlewood local model (a conjecture for twins); no pair came out left over, so no failure of that model is seen at 10^6.",
      "F3. U02-register-V-VII:0007's p-values are over 66 primes; P5.3d compares by label only.",
      "F4. Display only: the run prints p-values below 10^-6 as 'p < 10^-e' and others as 6-place decimals (the label rule uses the exact Fractions).",
      "F5. The P5.6a reason contains a parenthesis, so mk.py reads the RESULT lines with a pattern that admits one; the printed lines are unchanged."]
build("P5", "Presence rules of the register against the prime family flags: association, sieve coupling and conductors", "offline exact-integer batch", sp, dag, fr, pattern=r"^(?:NODE|RESULT) (\S+) (PASS|FAIL|BLOCKED\(.*?\)|NOT_RUN\([^)]*\)) \| (.*)$")
