"""Builds tests/P1/result.json from out.txt of the registered P1 run (quoted, not re-derived)."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read()
summ = dict(re.findall(r"^NODE (P1\.\d) (.+)$", out, re.M))
C = [
 ("P1.1", "Every prime p < 200,000 is bright (divides some S_n = 6n(n-1)+1) iff p = +-1 mod 12; 2 and 3 are dark; chi = (12/p) and (3/p) give the same split; R(p) in {0, 2}, I(p) = (p+1)/2 (register S4, S3).",
  ["U01-register-I-IV:0088", "U01-register-I-IV:0092", "U05-fifth2-offbyone:0040", "on-09:0039", "on-09:0116"], "all 17,984 primes p < 200,000, each over the full period n in [0, p); D9 csv rows; n in [1, p] control for p < 30,000"),
 ("P1.2", "gcd(S_n, 210) = 1 for every integer n (proof by the period 210), with residues mod 2 {1}, mod 3 {1}, mod 5 {1,2,3}, mod 7 {1,2,3,6}; S1 (S_n = 1 mod 12) and S2.",
  ["U01-register-I-IV:0027", "U01-register-I-IV:0110"], "n in [0, 210) (full period), periodicity on [-1000, 1000], S1 on n = 1..36, S2 on [-1000, 1000]"),
 ("P1.3", "Lanes 11 and 13 are bright with roots n = 5, 7 (mod 11) and n = 2, 12 (mod 13); the sheet index k = 6(s - r) mod 11 equals floor(x/2730); the lattice image mod 30,030 is 504 values in 504 cells over 84 shell residues.",
  ["U01-register-I-IV:0109", "docs-root-01:0076", "U04-prime-family:0035", "U04-prime-family:0036", "U05-fifth2-offbyone:0027", "U04-prime-family:0078"], "n in [0, p) for p = 11, 13; n and x in [0, 30,030)"),
 ("P1.4", "M = 30,030 = 210 x 143 with 210 the product of the dark lanes {2,3,5,7} and 143 of the bright lanes {11,13}; the owner's trays {6,35,143} and {10,21,143} are two of the three dark/bright-pure perfect matchings of S6.",
  ["U01-register-I-IV:0110", "U05-fifth2-offbyone:0041"], "x in [0, 30,030); all 16 factorizations of 210; all 15 perfect matchings of S6"),
 ("P1.5", "Among the primes 17..97 the bright ones are 23, 37, 47, 59, 61, 71, 73, 83, 97 and the dark ones 17, 19, 29, 31, 41, 43, 53, 67, 79, 89: the extension lanes 17, 19 are dark, the outer rim 23 is bright.",
  ["core-laws-01:0033"], "the 19 primes in [17, 97], full period scans"),
 ("P1.6", "Law X3: the primes dividing 840 = lcm(24, 60, 120, 168) are 2, 3, 5, 7, exactly the dark primes up to 13; chi on S6 = 0, 0, -1, -1, +1, +1.",
  ["U02-register-V-VII:0006", "U01-register-I-IV:0054"], "the six lanes of S6 and the four order scales"),
 ("P1.7", "Dark/bright against the owner's lane groupings and the prime pair families: twins never mixed, cousins beyond (3,7) and sexy pairs always mixed, Sophie Germain safe primes always bright beyond (2,5), (3,7).",
  ["U04-prime-family:0055"], "the ten groupings; twin, cousin, sexy pairs with larger member < 200,000; Sophie Germain pairs with 2p+1 < 200,000"),
]
crit = []
for cid, claim, rids, win in C:
    st, obs = summ[cid].split(" | ", 1)
    crit.append({"id": cid, "claim": claim, "rids": rids, "status": st.strip(), "window": win, "observed": obs.strip(), "note": None})
conn = []
for lane, fam in (("2", "dark"), ("3", "dark"), ("5", "dark"), ("7", "dark"), ("11", "bright"), ("13", "bright")):
    for rid in ("U01-register-I-IV:0110", "U01-register-I-IV:0092"):
        conn.append({"rid": rid, "edge": {"lanes": [lane], "family": fam}, "basis": "COMPUTED", "test": "P1.1", "result": "holds", "window": "full period n in [0, p)"})
for p, fam in (("17", "dark"), ("19", "dark"), ("23", "bright")):
    conn.append({"rid": "core-laws-01:0033", "edge": {"family": fam, "prime": p}, "basis": "COMPUTED", "test": "P1.5", "result": "holds", "window": "full period n in [0, %s)" % p})
conn.append({"rid": "docs-root-01:0076", "edge": {"lanes": ["11"]}, "basis": "COMPUTED", "test": "P1.3", "result": "holds", "window": "x in [0, 30,030): k = 6(s - r) mod 11 = floor(x/2730)"})
conn.append({"rid": "U02-register-V-VII:0006", "edge": {"lanes": ["2", "3", "5", "7"], "family": "dark"}, "basis": "COMPUTED", "test": "P1.6", "result": "holds", "window": "S6"})
for fam, rid in (("twin", "U04-prime-family:0055"), ("cousin", "U04-prime-family:0055"), ("sexy", "U04-prime-family:0055"), ("SG", "U04-prime-family:0055")):
    conn.append({"rid": rid, "edge": {"family": fam}, "basis": "COMPUTED", "test": "P1.7", "result": "holds", "window": "pairs with larger member < 200,000"})
dag = [
 {"id": "P1-D1", "claim": "bright iff p = +-1 mod 12 for every prime, beyond p < 200,000", "test": "P1.1", "inputs": "primes in [200,000, L), full-period scans in shards",
  "gate": "pass: 0 primes with scan class != C12; fail: any such prime (print it)", "status": "PENDING", "next": "run the same scan on [200,000, L); for all p it is the reciprocity form of S2 (p | S_n iff 3 is a square mod p, p >= 5)"},
 {"id": "P1-D2", "claim": "the class (dark or bright) of a carried prime (17, 19, 23) is read by the machine", "test": "P1.5", "inputs": "the owner's stated mechanism that reads a class",
  "gate": "pass: the mechanism's output equals the computed class for 17, 19, 23; fail: otherwise", "status": "PENDING", "next": "obtain the mechanism and preregister its gate, or run the register's D9 test"},
 {"id": "P1-D3", "claim": "the sheets hit by star numbers carry a stated structure", "test": "P1.3", "inputs": "the 504-cell table of P1.3 d (period 30,030 in n)",
  "gate": "pass: any sheet-class claim the owner states matches the table; fail: a cell disagrees", "status": "PENDING", "next": "the table shows the zero-mod-11 values on all 11 sheets (8, 8, 8, 9, 6, 9, 7, 8, 5, 9, 7), so no single sheet class holds them"},
 {"id": "P1-D4", "claim": "the third pure packing {14,15,143} behaves like {6,35,143} and {10,21,143} in the Test 3A +1/-1 closure", "test": "P1.4", "inputs": "the Test 3A closure comparison",
  "gate": "pass: same closure counts as the owner's two trays; fail: different counts (print both)", "status": "PENDING", "next": "its successors +1: 15, 16, 144 all internal; -1: 13, 14 internal, 142 = 2*71 external (P1.4 e)"},
]
fr = [
 "F1: the brief calls S_n = 6n(n-1)+1 'centered hexagonal'; those are 3n(n-1)+1 = 1, 7, 19, 37, 61, ...; 6n(n-1)+1 = 1, 13, 37, 73, 121 are the star numbers. The register's formula is used; the centered hexagonal numbers make 7 and 13 bright among S6 (P1.4 f).",
 "F2: Prime_family_forced section 3.2 writes '2,730 = -1 (mod 11)' and k = (r - s) mod 11; 2,730 = 2 (mod 11), and k = 6(s - r) mod 11 is right on all 30,030 addresses, the slip form on 2,730 (sheet 0 only; wrong on 27,300).",
 "F3: d55a71ce lists 2 and 3 among the primes = +-5 (mod 12); they are 2 and 3 mod 12, dark by S1. Dark set = {2, 3} u {p = 5, 7 mod 12}.",
 "F4: D9_star_check.csv has header columns 6 and 7 in swapped order (column 6 holds the least n, column 7 yes/no); read by position, all 299 rows with p <= 10,000 agree with the recomputation.",
 "F5: two role vocabularies for the same lanes (register lattice table: parking, guts, shadow, boundary; directive tiers fabric, measurement, boundary, parking); P1.7 crosses each with dark/bright, no gate depends on a label.",
 "F6: Prime_family_forced Prop 5.2 says cousin pairs beyond (3,7) have p = 3 (mod 6); for all 2,134 such pairs below 200,000, p = 1 (mod 6) and none has p = 3 (mod 6) (which would make 3 | p). True form: p = 1 (mod 6), the midpoint p + 2 = 3 (mod 6).",
]
r = {"tid": "P1", "title": "Dark and bright primes on the star lattice S_n = 6n(n-1)+1, the 210 x 143 factorization of M = 30,030, and the lane footprints",
     "run_kind": "offline exact-integer batch", "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(),
     "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1)
S = os.path.dirname(os.path.dirname(D))
with open(S + "/connections/P1.jsonl", "w") as f:
    for c in conn:
        f.write(json.dumps(c) + "\n")
print("criteria", len(crit), [c["status"] for c in crit], "connections", len(conn))
