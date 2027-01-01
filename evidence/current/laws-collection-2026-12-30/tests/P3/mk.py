import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P3.1a", "P3.1b", "P3.1c", "P3.1d", "P3.2a", "P3.2b", "P3.2c", "P3.2d", "P3.2e", "P3.3a", "P3.3b", "P3.3c", "P3.3d",
       "P3.4a", "P3.4b", "P3.4c", "P3.4d", "P3.4e", "P3.5a", "P3.5b", "P3.6a"]
VS = ["U03-fifth-operator:0020", "U04-prime-family:0022", "U04-prime-family:0160"]
DM = ["U03-fifth-operator:0017", "U04-prime-family:0019", "U04-prime-family:0020", "U05-fifth2-offbyone:0017"]
DL = ["U03-fifth-operator:0019", "U04-prime-family:0025", "U05-fifth2-offbyone:0018", "U05-fifth2-offbyone:0028"]
rid = {"P3.1a": VS, "P3.1b": VS, "P3.1c": VS, "P3.1d": VS,
       "P3.2a": ["U04-prime-family:0022", "U04-prime-family:0024", "U04-prime-family:0035", "U05-fifth2-offbyone:0020", "U05-fifth2-offbyone:0032"],
       "P3.2b": ["U04-prime-family:0023"], "P3.2c": ["U04-prime-family:0023", "U04-prime-family:0160"], "P3.2d": ["U04-prime-family:0024", "U06-briefing-cascade:0018"],
       "P3.2e": ["U03-fifth-operator:0020"], "P3.3a": DM + ["U04-prime-family:0025", "U05-fifth2-offbyone:0028"], "P3.3b": DM, "P3.3c": ["U04-prime-family:0019"],
       "P3.3d": DM + ["U04-prime-family:0026"], "P3.4a": DL, "P3.4b": DL, "P3.4c": DL, "P3.4d": DL + ["U01-register-I-IV:0110"], "P3.4e": DL + ["U01-register-I-IV:0110"],
       "P3.5a": ["U04-prime-family:0023"], "P3.5b": ["U04-prime-family:0024"], "P3.6a": VS + DM + DL}
win = {"P3.1": "B_0..B_120 (oracle k <= 40)", "P3.2": "even k <= 120 from the Bernoulli table; rule to k <= 6000 in P3.2c", "P3.3": "even weights k <= 120; primes p <= 1000",
       "P3.4": "tau(n), n <= 2500", "P3.5": "divisors of 60; even k <= 120", "P3.6": "upload texts"}
lanes = {"P3.1": ["2", "3", "5", "7", "11", "13"], "P3.2": ["11", "13", "2", "3", "5", "7"], "P3.3": ["5", "7", "11", "13"], "P3.4": ["2", "3", "5", "7", "11", "13"],
         "P3.5": ["2", "3", "5", "7", "11", "13"], "P3.6": ["11", "13"]}
note = {"P3.2e": "The record's words hold for D_12. 11 returns to D_k at every k = 0 mod 10 (D_10 = 66); the exclusion of 11 is a property of weight 12, not of every weight through 60 (friction F2).",
        "P3.3c": "The list in U04-prime-family:0019 ends with '...'; the complete set in the window ends at 14 (friction F1).",
        "P3.4c": "All seven remembered forms hold in the window; (vi) holds with valuation 11 (mod 2^11) on n = 1 mod 8, three more powers of 2 than the form tested.",
        "P3.4d": "The vanishing form holds at l = 3 and l = 7 as well as at 23 (not predicted, no gate depends on it). At l = 691 the six holding forms are the two exponent classes of sigma_11, plus (11, 679) and (11, 1369) from sigma_b(n) = n^b sigma_{-b}(n).",
        "P3.4e": "Delta is non-ordinary (p | tau(p)) exactly at 2, 3, 5, 7 inside S6, the factors of 210 that U01-register-I-IV:0110 calls dark; 11 and 13 are ordinary. 2411 is the next such prime.",
        "P3.6a": "Waiting on the uploads Prime_family_forced and the skill text."}
sp = {n: dict(claim=claim(n), rids=rid[n], window=win[n[:4]], edge={"lanes": lanes[n[:4]]}, note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P3-D1", "claim": "11 is excluded from the weight-12 Bernoulli denominator, and 2730 * 11 = M.", "test": "P3.2a, P3.2e", "inputs": "B_0..B_120", "gate": "exact equality", "status": "PASS",
  "next": "11 divides D_k for every k = 0 mod 10; if the sheet role of 11 is meant to rest on weight 12 alone, say so with the weight"},
 {"id": "P3-D2", "claim": "No Bernoulli denominator has support exactly S6.", "test": "P3.2c", "inputs": "k <= 120 exact, k <= 6000 by the rule", "gate": "0 weights with support S6", "status": "PASS",
  "next": "the statement for all k is the record's own proof (U04-prime-family:0160); nothing further to run"},
 {"id": "P3-D3", "claim": "Inside S6, the lanes where Delta is non-ordinary ({2,3,5,7}) are the dark lanes and the ordinary ones (11, 13) are the bright lanes.", "test": "P3.4e", "inputs": "tau(p), p <= 2500",
  "gate": "exact list", "status": "PASS", "next": "test the same pairing beyond S6 (primes 17..2500: dark by the star-number rule against p | tau(p)); 2411 is a non-ordinary prime outside S6 to place"},
 {"id": "P3-D4", "claim": "The vanishing form tau(n) = 0 mod l at non-residues holds at l = 3, 7, 23 in the window.", "test": "P3.4d", "inputs": "n <= 2500", "gate": "all non-residue n", "status": "PENDING",
  "next": "write the pairing argument for 3 and 7 (sigma_1 mod 3, sigma_3 mod 7: d and n/d have opposite characters) and preregister a longer window"},
 {"id": "P3-D5", "claim": "The bright lanes 11 and 13 admit no congruence of the shape n^a sigma_b mod l.", "test": "P3.4d with its planted control", "inputs": "n <= 2500", "gate": "0 forms, control found", "status": "PASS",
  "next": "the search covers every a, b class mod l - 1, so for this shape the window is the only limit; extend n"},
 {"id": "P3-D6", "claim": "The weights whose Bernoulli denominator uses S6 lanes only.", "test": "P3.5b", "inputs": "even k <= 120", "gate": "recorded (22 weights, largest 118)", "status": "PENDING",
  "next": "is the set unbounded? preregister a count to k = 10^5 by the rule"},
 {"id": "P3-D7", "claim": "Anchor check of every cited record against its upload text.", "test": "P3.6a", "inputs": "uploads", "gate": "anchor string found", "status": "BLOCKED", "next": "attach Prime_family_forced and the skill text"},
]
fr = ["F1. U04-prime-family:0019 lists dim S_k = 0 at k in {4, 6, 8, 10, 14, ...}; the complete set (even k <= 120) is {0, 2, 4, 6, 8, 10, 14}, so the '...' adds no further weight.",
      "F2. U03-fifth-operator:0020: '11 does not divide D_12 (verified through B_60 in T27)'. True for D_12; 11 divides D_10, D_20, D_30, D_40, D_50, D_60.",
      "F3. The first disagreement of the mutant rule p | k at k = 2 was predicted and observed.",
      "F4. The Delta window is n <= 2500 (the brief says 2000) so that the non-ordinary prime 2411 lies inside it; every congruence node also printed its n <= 2000 count (0 failures).",
      "F5. The prereg's P3.4c(vi) tested mod 2^8; the window shows the congruence on n = 1 mod 8 holds mod 2^11."]
build("P3", "von Staudt-Clausen, Bernoulli denominators, level-one dimensions, Delta and tau, and the lane weights p - 1", "offline exact-integer batch", sp, dag, fr)
