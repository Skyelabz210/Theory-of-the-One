import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
sp = {
 "P1.1": dict(claim="A prime divides some star number S_n = 6n(n-1)+1 exactly when p = +-1 mod 12 (bright); 2, 3 and p = 5, 7 mod 12 are dark.", rids=["U01-register-I-IV:0088", "U05-fifth2-offbyone:0040"], window="all 17,984 primes p < 200,000, full period n in [0, p) each", edge={"family": "star lattice dark/bright"}),
 "P1.2": dict(claim="gcd(S_n, 210) = 1 for every integer n; residue sets of S_n mod 2, 3, 5, 7 are {1}, {1}, {1,2,3}, {1,2,3,6}.", rids=["U01-register-I-IV:0088"], window="n in [0, 210) (full period), periodicity on [-1000, 1000]", edge={"lanes": ["2", "3", "5", "7"]}),
 "P1.3": dict(claim="Lanes 11 and 13 are bright with roots {5,7} mod 11 and {2,12} mod 13; the lattice image in the 2,730 x 11 foliation.", rids=["U04-prime-family:0035", "U04-prime-family:0036", "U05-fifth2-offbyone:0027", "docs-root-01:0076", "U04-prime-family:0078"], window="n in [0, p); n and x in [0, 30,030)", edge={"lanes": ["11", "13"]}),
 "P1.4": dict(claim="M = 210 x 143 is the dark x bright factorization; the owner's trays {6,35,143} and {10,21,143} are two of the three dark/bright-pure matchings of S6.", rids=["U01-register-I-IV:0108"], window="x in [0, 30,030); all 16 factorizations of 210; all 15 matchings of S6", edge={"lanes": ["2", "3", "5", "7", "11", "13"]}),
 "P1.5": dict(claim="Primes 17..97: 9 bright and 10 dark; extension lanes 17, 19 dark; Dresden rim 23 bright.", rids=["U01-register-I-IV:0088", "core-laws-01:0033"], window="the 19 primes in [17, 97]", edge={"family": "extension lanes 17, 19 and rim 23"}),
 "P1.6": dict(claim="Law X3: the primes dividing 840 are exactly the dark primes up to 13.", rids=["U01-register-I-IV:0088"], window="S6 and the scales 24, 60, 120, 168", edge={"lanes": ["2", "3", "5", "7"]}),
 "P1.7": dict(claim="Dark/bright against the owner's groupings and the twin, cousin, sexy and Sophie Germain pair families.", rids=["U04-prime-family:0055"], window="groupings as listed; pairs with the larger member < 200,000", edge={"family": "prime pair families"}),
}
dag = [
 {"id": "P1-D1", "claim": "bright iff p = +-1 mod 12 for every prime (beyond the window).", "test": "P1.1", "inputs": "primes >= 200,000", "gate": "pass: 0 exceptions in the window; fail: any prime with scan != C12", "status": "PASS", "next": "run the same script on [200,000, L) in shards; for all p it is the reciprocity form of S2 (p | S_n iff 3 is a square mod p, p >= 5)"},
 {"id": "P1-D2", "claim": "A mechanism reads the dark/bright class of carried primes 17, 19, 23 (open question core-laws-01:0033; register P9 hypothesis).", "test": "none yet", "inputs": "the intended mechanism", "gate": "to be preregistered with the mechanism", "status": "PENDING", "next": "obtain the intended mechanism from Acid and preregister its gate, or run the register's D9 test"},
 {"id": "P1-D3", "claim": "The sheets occupied by star numbers carry meaning.", "test": "P1.3 d (504-cell table)", "inputs": "an owner-stated sheet-class claim", "gate": "to be stated with the claim", "status": "PENDING", "next": "test any sheet-class claim against the 504-cell table; the run records zeros mod 11 on all 11 sheets"},
 {"id": "P1-D4", "claim": "The third pure packing {14,15,143} behaves like the owner's two in the Test 3A family.", "test": "none yet", "inputs": "Test 3A +1/-1 closure comparison", "gate": "pass: same closure pattern as {6,35,143}", "status": "PENDING", "next": "run its +1/-1 closure comparison in the Test 3A family"},
]
fr = ["F1: the brief calls S_n 'centered hexagonal'; 6n(n-1)+1 are the star (centered 12-gonal) numbers; the centered hexagonal 3n(n-1)+1 ran as a negative control.",
      "F2: Prime_family_forced 3.2 writes 2,730 = -1 (mod 11) and k = (r - s) mod 11; 2,730 = 2 (mod 11) and k = 6(s - r) mod 11; the slip formula ran as a mutant (27,300 mismatches).",
      "F3: d55a71ce lists 2 and 3 among p = +-5 (mod 12); they are dark by S1 (they divide 12).",
      "F4: D9_star_check.csv header columns 6 and 7 are in the opposite order to their values; read by position, 0 mismatches.",
      "F5: two role vocabularies for the same lanes (register table and directive tiers); no gate depends on a label.",
      "F6: Prime_family_forced Prop 5.2 writes p = 3 (mod 6) for cousin pairs; the run shows p = 1 (mod 6) for every pair beyond (3,7) and 3 (mod 6) for none.",
      "P1.3 recorded answer to the owner's question: the 84 star values with S = 0 mod 11 occupy all 11 sheets (so they are not confined to one sheet class)."]
build("P1", "Dark and bright primes on the star lattice, the 210 x 143 factorization of M, the lane footprints", "offline exact-integer batch", sp, dag, fr)
