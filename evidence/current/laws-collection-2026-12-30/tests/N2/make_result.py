# Builds result.json and the connections file of N2 from the exact numbers printed in out.txt (copied by hand below,
# then self-checked: every number of four or more digits in an `observed` string must occur in out.txt).
import hashlib
import json
import re

S = "/tmp/claude-0/s/331309591101/scratchpad"
D = S + "/tests/N2"
out = open(D + "/out.txt", encoding="utf-8").read()
sha = hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest()

C = []

C.append({
    "id": "N2.1",
    "claim": "Test 2A (Expected FAIL), prime power as a compute modulus: for m in {4,9,25,49,121} multiplication by a non-unit u collapses fibers of size gcd(u,m) > 1 (H_shadow > 0 read as fiber size > 1), the non-units are exactly the multiples of p, the image of u = p*t is the ideal pZ/mZ of size p^(k-1), iteration x -> u*x never returns to a unit (7*7 = 0 mod 49), and the six prime lanes are fields. PASS here means the predicted FAILURE of the prime-power compute lane was observed exactly; the three mutants (field-assumption classifier, gcd(u,p) predictor, affine map) were refused.",
    "rids": ["U03-fifth-operator:0104", "U03-fifth-operator:0105", "U03-fifth-operator:0027", "U04-prime-family:0068", "U04-prime-family:0070", "U04-prime-family:0072"],
    "status": "PASS",
    "window": "m in {4,9,25,49,121}; all u in [0,m) and all x in [0,m) (17,764 evaluations of u*x mod m, exhaustive); 1,834 orbits (every non-unit u, every x0, t = 1..m iterates); controls: prime moduli 2,3,5,7,11,13. Offline exact-integer batch part.",
    "observed": "17,764 evaluations, 1,834 orbits: units 2, 6, 20, 42, 110 (search = gcd criterion = fiber-1 set); non-units 2, 3, 5, 7, 11 = the multiples of p; u = p*t: fiber p and image p = p^(k-1) (m = 4: fiber 2, image 2; m = 121: fiber 11, image 11); u = 0: fiber m, image {0}; no iterate of any non-unit is a unit; longest steps to reach 0 = 2 for every m (recorded); mutants refused: field-assumption classifier mislabels 1, 2, 4, 6, 10 nonzero non-units, gcd(u,p) fiber predictor disagrees at 1 value (u = 0) per modulus, affine x -> u*x+1 returns to a unit for 8, 27, 125, 343, 1331 (u,x0) pairs; prime lanes: only non-unit 0, no zero divisor: True; gates N2.1a-f PASS 6/6",
    "note": "Collapse reading: H_shadow > 0 iff fiber size > 1 (integer comparison, no logarithm). Friction F2 (sign in source section 1.2) and F5 (u = 0 image) apply.",
})

C.append({
    "id": "N2.2",
    "claim": "The Fermat-inverse MUTANT a^(m-2) mod m is silently wrong on 4 of 6 units mod 9, 16 of 20 mod 25, 36 of 42 mod 49, 100 of 110 mod 121, and on (p-1)(p^(k-1)-1) of the units of any p^k (1 of 2, 3 of 4, 7 of 8, 16 of 18, 96 of 100 for 4, 8, 16, 27, 125); extended Euclid is exact on every unit and refuses every non-unit; prime moduli give 0 wrong. Proof printed in the prereg: a^(m-1) = 1 iff ord(a) divides gcd(m-1, phi(m)) = p-1, and exactly p-1 units satisfy a^(p-1) = 1. PASS = the predicted failure observed exactly.",
    "rids": ["U03-fifth-operator:0106", "U03-fifth-operator:0027", "U04-prime-family:0073", "U07-emission-census:0057"],
    "status": "PASS",
    "window": "all units a in [1,m-1] for m in {9,25,49,121} and {4,8,16,27,125}; non-units a in [0,m); control moduli: primes 2,3,5,7,11,13,101. Every line about the Fermat power carries the word MUTANT. Offline exact-integer batch part.",
    "observed": "MUTANT wrong inverse on 4/6, 16/20, 36/42, 100/110 units (m = 9, 25, 49, 121) and on 1/2, 3/4, 7/8, 16/18, 96/100 (m = 4, 8, 16, 27, 125), each equal to (p-1)(p^(k-1)-1); the three wrongness criteria (mutant != Euclid; a*mutant != 1; a^(m-1) != 1) give the same unit set on every unit; good units = {ord | p-1}, p-1 of them, gcd(m-1, phi(m)) = p-1; MUTANT raised 0 exceptions on [0,m) while extended Euclid raised ValueError on 3, 5, 7, 11, 2, 4, 8, 9, 25 non-units; formula mutants disagree on 6 of 9, 9 of 9, 6 of 9 moduli; prime moduli 2,3,5,7,11,13,101: W = 0 (True); recorded good units mod 9 [1, 8], mod 25 [1, 7, 18, 24], mod 49 [1, 18, 19, 30, 31, 48], mod 121 [1, 3, 9, 27, 40, 81, 94, 112, 118, 120]; MUTANT map is a bijection of the units for 9, 25, 49, 121, 27, 125 and not for 4, 8, 16; max unit order 2 of phi 4 (m = 8) and 4 of phi 8 (m = 16), cyclic for the other seven; gates N2.2a-h PASS 8/8",
    "note": "Euclid is pow(a, -1, m) cross-checked by brute-force search; the Fermat power is used only as measured mutant.",
})

C.append({
    "id": "N2.3",
    "claim": "Test 2B, prime power as a dependent sister on an unbroken S6 (Expected PASS for Depth Only): A = 121 has d = 11, A = 242 has d = 22, both a = A/d = 11 (zero new prime dimension, added winding depth 11, K_hat exact); the lock s = r' (mod d) detects a single-lane fault on lane p iff p divides d: 242 detects lanes 2 and 11 at 100% and none of {3,5,7,13}; 121 detects lane 11 only (the source's 'Lanes 2 and 11' holds for 242, not for 121: friction F3).",
    "rids": ["U03-fifth-operator:0107", "U03-fifth-operator:0108", "U03-fifth-operator:0028", "U03-fifth-operator:0082", "U03-fifth-operator:0101", "docs-root-01:0333", "U04-prime-family:0071"],
    "status": "PASS",
    "window": "X in [0,30,030) x 6 lanes x (p-1) fault values = 1,051,050 trials per sister, exhaustive, 13 sisters (242, 121; controls 11, 22, 289, 30031, 30029, 30030, 726; schedule 260, 365, 584, 819); depth over X in [0,330,330) (all 30,030 residues r, K = 0..10); extension [0,330,330) x 35 faults = 11,561,550 trials per sister. Offline exact-integer batch part.",
    "observed": "A = 242: lane 2 30,030/30,030, lane 11 300,300/300,300, lanes 3,5,7,13: 0/60,060, 0/120,120, 0/180,180, 0/360,360; total 330,330/1,051,050 detected, missed 720,720. A = 121: lane 11 300,300/300,300, every other lane 0, total 300,300/1,051,050, missed 750,750 (the source's T30 figure for A = 11; observed for A = 11: 750,750 missed). d(121) = 11, a = 11; d(242) = 22, a = 11. Depth: K_hat = K on 330,330/330,330 and 330,330 distinct (X mod M, X mod A) pairs, 11 distinct readings per r (A = 121 and 242); controls A = 11, 22: only 30,030 pairs, 1 reading per r (zero added depth). Oracle: table-lookup r' differs from arithmetic r' in 0 of 1,051,050 trials; detection differs from [p | gcd(M,A)] in 0 (sister, trial) pairs over 13 sisters. Controls: 289, 30031, 30029 detect 0/1,051,050; 30030 detects 1,051,050/1,051,050; 726 detects 390,390/1,051,050 (lanes 2, 3, 11), the pattern of 242 is refused at lane 3 and that of 121 at lane 2. Lock mod A mutant: 300,300/330,330 false alarms for 121 and for 242 (correct lock 0/330,330). Schedule (260,365,584,819,242): 1,051,050/1,051,050; with 242 dropped 750,750/1,051,050 (lane 11: 0 of 300,300); 121 in place of 242 and 121 added: 1,051,050/1,051,050. Extension window: 242: lane 2 330,330/330,330, lane 11 3,303,300/3,303,300, total 3,633,630/11,561,550; 121: lane 11 3,303,300/3,303,300, total 3,303,300/11,561,550; gates N2.3a-g PASS 7/7",
    "note": "Recorded, not predicted: the lock-mod-A mutant on [0,30030) detects 1,041,810 of 1,051,050 faults for both 121 and 242 (it also alarms on clean addresses, so it is not a detector).",
})

C.append({
    "id": "N2.4",
    "claim": "CRAM run through the contract module (four preflights with T05, T08b, O8, T03f first): S6 with sisters 121 and 242 is accepted and S6 readings are unchanged; the coverage gate refuses and accepts as predicted; every single-lane fault is refused (T05 sister lock at the offline counts of N2.3, the remaining faults at T03f) and ADMITTED = 0; sister-reading mutants are refused at T05; foreign-source and event-tag splices at O8; transduce and K_overlap through 121 and 242 are exact on the signed window of two periods and on large and lifted integers; the prime-power schedule (4,9,25,49,121,169) locks every lane at its own sister.",
    "rids": ["U03-fifth-operator:0107", "U03-fifth-operator:0108", "U03-fifth-operator:0025", "U03-fifth-operator:0026", "U03-fifth-operator:0119", "U03-fifth-operator:0082", "docs-root-01:0312", "docs-root-01:0333", "docs-root-01:0335", "U05-fifth2-offbyone:0076"],
    "status": "PASS",
    "window": "Contract module = the repository AGENTS.md reference module loaded unchanged (sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea). Exhaustive: X in [0,30030) (N2.4c), 1,051,050 single-lane faults per sister subset (N2.4d, 6 subsets; N2.4h, 7 subsets), signed window [-330,330, 330,330) per configuration (N2.4f), X in [0, M*p) for p in S6 (N2.4h). Sampled and labelled: X = 97*i, i = 0..309 (N2.4e); seed 20261230, 2,000 LCG integers of 0..192 bits plus 8 boundary values (N2.4g).",
    "observed": "Preflights C_main, C_121first, C_242first, C_pp: all four controls ran and passed (T03f 4294/4294 each). Coverage: Config(260,365,584,819) REFUSED 'missing [11]'; (121,) 'missing [2, 3, 5, 7, 13]'; (242,) 'missing [3, 5, 7, 13]'; (260,365,584,819,121), (260,365,584,819,242), (260,365,584,819,11) ACCEPTED; C_pp without 4/9/25/49/121/169 REFUSED naming exactly [2]/[3]/[5]/[7]/[11]/[13]. Under C_main 30,030/30,030 admitted, S6 readings equal to those without 121: 30,030/30,030. Fault sweeps (1,051,050 trials each): {242}: T05 lock 330,330, T03f 720,720; {121}: T05 lock 300,300, T03f 750,750; all six, without 121, without 242: T05 1,051,050/1,051,050; without both: T05 750,750, T03f 300,300 (lane 11); T05 pairwise 0 and ADMITTED 0 in every subset. Sister-reading mutants (111,910): gate distribution LOCK 105,710, PAIR 6,200, ADMITTED 0; foreign-source splices refused at O8 620/620, event-tag mutants 620/620. Signed window [-330,330, 330,330) under C_121only, C_242only, C_main: 330,330 admitted per half, transduce(121) and transduce(242) wrong in 0 of 660,660 per half, K_overlap != K mod 11 in 0, omitted-K mutant wrong in 300,300/330,330 per target and half; under (260,365,584,819,11) readable(121) = False, readable(242) = False, sister_for(242) = 121, transduce(242) refused at gate 3 readability naming 121; worked call X = 30,031, target 242: shell 1, sister 121 reads 23, K_overlap (1, 11), transduce = 23. Sample: 2008 integers, 1708 past the first rung, failures 0, 0, 0 (C_121only, C_242only, C_main). C_pp = (4,9,25,49,121,169): all six T05 1,051,050/1,051,050 with first flags 4, 9, 25, 49, 121, 169; drop-one T05 totals 1,021,020 / 990,990 / 930,930 / 870,870 / 750,750 / 690,690 (as predicted), ADMITTED 0; transduce(p^2) and K_overlap exact on 1,231,230 X; lcm(a_i) = 30,030. Depth only: lcm(a_i) = 9636 and M x that = 289,369,080 for (260,365,584,819,242), 9636 with 121 appended and with 121 in place of 242, 876 with 11 in place of 242; Config.R = 8689753462764 = 9,636 x 30,031 x 30,029 for C_main, C_121first, C_242first; gates N2.4a-i PASS 9/9",
    "note": "The lock misses are refused by the star-pair defect check at the module's P-1 and P+1 readings (30,029 and 30,031), so 'undetected by the sister lock' is never 'admitted' (friction F4). The module's own T05 and T08b controls mutate the first overlapping sister, so they ran on sister 121 in C_121first and on 242 in C_242first.",
})

C.append({
    "id": "N2.5",
    "claim": "The Phase 2 laws are not special to 11: the Test 2A fiber and image law holds for every p^k <= 3,200 with p in S6 and k >= 2 (27 moduli), Lemma 7.2 for 36 moduli <= 30,030, the closed form W = (p-1)(p^(k-1)-1) of the Fermat MUTANT for 42 moduli (the 6 primes give 0), the dependent-sister law (d = p, a = p^(k-1), 100% on lane p and 0% on the other five, depth a) for 4, 9, 25, 49, 169, 8, 27, 125, 343, 1331, 2197, and the capacity A/gcd(P,A) of sisters 121 and 1331.",
    "rids": ["U04-prime-family:0068", "U04-prime-family:0069", "U04-prime-family:0071", "U04-prime-family:0072", "U04-prime-family:0076", "U03-fifth-operator:0105", "U03-fifth-operator:0106"],
    "status": "PASS",
    "window": "Exhaustive: all u in [0,m) and x in [0,m) for 27 moduli <= 3,200; 36 moduli <= 30,030 (kernel and image of x -> p*x); all units of 42 moduli <= 30,030; 11 sisters x 1,051,050 fault trials (X in [0,30030)) and depth over r in [0,A), K in [0,A); capacity over K in [0,A) for P = 30,030, 9,699,690, 881,790. Offline exact-integer batch part (extension beyond the brief).",
    "observed": "27 moduli: every fiber has size gcd(u,m) and image m/gcd(u,m) (image p^j Z/mZ of size p^(k-j) for v_p(u) = j), non-units = multiples of p; the mutant 'image of size p^(k-1) for every non-unit' fails on all 27 (e.g. 1 of 2 non-units for m = 4, 125 of 625 for m = 3125); Lemma 7.2 on 36 moduli: kernel of size p, image pZ/mZ of size p^(k-1), p-to-one; W = (p-1)(p^(k-1)-1) holds on all 42 moduli, 36 with W > 0 and the 6 primes 0 (MUTANT); dependent sisters: 4 (d = 2, a = 2, lane 2 30,030/30,030), 9 (d = 3, a = 3, lane 3 60,060/60,060), 25 (d = 5, a = 5, lane 5 120,120/120,120), 49 (d = 7, a = 7, lane 7 180,180/180,180), 169 (d = 13, a = 13, lane 13 360,360/360,360), 8 (a = 4), 27 (a = 9), 125 (a = 25), 343 (a = 49), 1331 (d = 11, a = 121, lane 11 300,300/300,300), 2197 (d = 13, a = 169), all 0 on the other five lanes; capacity of 121: [11, 11, 121], of 1331: [121, 121, 1331] on P = 30,030 / 9,699,690 / 881,790; gates N2.5a-e PASS 5/5",
    "note": "Friction F7: C_8 = 9,699,690 contains 11 once, so a 121 sister has capacity 11 there, not 121 (the 11-free payload 881,790 gives 121).",
})

C.append({
    "id": "N2.6",
    "claim": "Cross-checks against numbers already stated in the register and the repository agree exactly with the recomputation, and each comparison fails when the stated number is raised by 1: 12 census Fermat rows (units, mismatches, output collisions), the 10 nonzero nilpotents of Z/121, census H1/H2/H4 and the reduced periods, the repository blocks Z1 (16 rows), Z2 (5 rows), C1 (8 rows), the tray statistics of CODE_TRACE.md and item1_checks_output.txt (484, 65536, 36, 30030, 121, 30031, 60061), the 11 lanes of run_output.txt block S1, and the order row ord_11(2), ord_11(4), ord_121(4), ord_121(81).",
    "rids": ["U07-emission-census:0057", "U07-emission-census:0062", "U07-emission-census:0044", "U07-emission-census:0045", "U07-emission-census:0047", "U07-emission-census:0129", "U04-prime-family:0122", "U03-fifth-operator:0106"],
    "status": "PASS",
    "window": "census_output.txt F rows (12 lanes); Z/121 all a in [1,120] with exponents 1..3; lane 121 under x -> 11x and x -> 2x (121 inputs); sister 121 next to shell 66 (726 compatible pairs); five_tools_run_output.txt Z1 16 moduli, Z2 5 moduli, C1 8 lanes; 7 trays; S1 11 lanes. Offline exact-integer batch part.",
    "observed": "Census rows (units, mismatches, output collisions) all equal the file and the recomputation: lane 4 (2, 1, 1), 8 (4, 3, 3), 9 (6, 4, 0), 25 (20, 16, 0), 36 (12, 11, 9), 121 (110, 100, 0), 169 (156, 144, 0), 484 (220, 219, 165), 1332 (432, 431, 378), 30031 (29464, 29460, 0), 11 (10, 0, 0), 13 (12, 0, 0); nonzero nilpotents of Z/121: 10 [11, 22, 33] ..., none for the primes; lane 121 under x -> 11x: 11 outputs, 110 collisions; x -> 2x injective with inverse 61x: True; shell 66 and sister 121: 726 compatible pairs, 11 outputs K mod 11, 715 collisions; reduced periods 4 -> 2, 121 -> 11; Z1 rows parsed 16, Z2 rows parsed 5, C1 rows parsed 8, all equal to the census and depth recomputed (hit = A/gcd(M,A)); CODE_TRACE sentences located verbatim 7 of 7; trays (units, images, largest fiber, right on): 484 (220, 55, 4, 1), 65536 (32768, 8192, 4, 1), 36 (12, 3, 4, 1), 30030 (5760, 45, 128, 1), 121 (110, 110, 1, 10), 30031 (29464, 29464, 1, 4); 60061 (56512, right on 16), recorded (56512, 56512, 1, 16); S1: 11 lanes, right on p-1 of p^(k-1)(p-1); (10, 5, 55, 5) for ord_11(2), ord_11(4), ord_121(4), ord_121(81); altered-number control 61/61 flagged; gates N2.6a-g PASS 7/7",
    "note": "Tray 60061 images and largest fiber are not stated in the files; recorded only.",
})

R = [
    "N2.1 recorded: TV distance from uniform of the output of x -> u*x: u = 0: 3/4, 8/9, 24/25, 48/49, 120/121; u = p*t: 1/2, 2/3, 4/5, 6/7, 10/11 for m = 4, 9, 25, 49, 121; longest steps to reach 0 = 2; ordered nonzero pairs a*b = 0: 1, 4, 16, 36, 100 (= (p-1)^2)",
    "N2.2 recorded: good units mod 9 [1, 8], mod 25 [1, 7, 18, 24], mod 49 [1, 18, 19, 30, 31, 48], mod 121 [1, 3, 9, 27, 40, 81, 94, 112, 118, 120]; MUTANT map bijective on the units for 9, 25, 49, 121, 27, 125 and not for 4, 8, 16; max unit order 2 of phi 4 (m = 8), 4 of phi 8 (m = 16), cyclic for the other seven",
    "N2.3 recorded: lock-mod-A mutant detects 1,041,810 of 1,051,050 faults on [0,30030) for A = 121 and for A = 242 (and alarms on 300,300 of 330,330 clean addresses)",
    "N2.4 recorded: first sister to flag the lock under all six sisters: lane 2: 260 (30,030), lane 3: 819 (60,060), lane 5: 260 (120,120), lane 7: 819 (180,180), lane 11: 242 (300,300), lane 13: 260 (360,360); with {242} alone T05 flags lanes 2 and 11 first at sister 242 and T03f flags lanes 3,5,7,13 at defect modulus 242; with {121} alone T05 flags lane 11 at 121 and T03f flags the other lanes at defect modulus 121; with the six sisters but neither 242 nor 121 the lane-11 faults (300,300) are refused only by T03f, first at defect modulus 260 (180,180) and 365 (120,120)",
    "N2.4 recorded: C_pp (4,9,25,49,121,169) preflight Config.R = lcm over reduced moduli and anchors = 27081080996970; sister-only lcm(a_i) = 30,030",
    "N2.4 recorded: drop-one subsets of C_pp: the dropped prime lane is refused by T03f alone, first at defect modulus (top 3): without 4 (lane 2): 9 (30,030); without 9 (lane 3): 4 (60,060); without 25 (lane 5): 4 (60,060) and 9 (60,060); without 49 (lane 7): 4 (120,120) and 9 (60,060); without 121 (lane 11): 4 (180,180) and 9 (120,120); without 169 (lane 13): 4 (180,180), 9 (120,120) and 25 (60,060)",
]

CON = []


def con(rid, lanes=None, family=None, basis="COMPUTED", test=None, result="holds", window="", note=None, quote=None):
    e = {}
    if lanes:
        e["lanes"] = lanes
    if family:
        e["family"] = family
    d = {"rid": rid, "edge": e, "basis": basis}
    if test:
        d["test"] = test
    d["result"] = result
    d["window"] = window
    if note:
        d["note"] = note
    if quote:
        d["quote"] = quote
    CON.append(d)


L6 = ["2", "3", "5", "7", "11", "13"]
con("U03-fifth-operator:0104", family="Phase 2 protocol: Field/Compute domain separate from Sister/Addressing domain, prime powers 4, 9, 25, 49, 121", lanes=["2", "3", "5", "7", "11"], test="N2.1", result="holds (both domains tested separately: compute N2.1, sister N2.3/N2.4)", window="m in {4,9,25,49,121}; X in [0,30030) and [0,330,330)")
con("U03-fifth-operator:0105", lanes=["2", "3", "5", "7", "11"], family="prime power p^2 in the compute lane (zero divisors, sub-ideal trap)", test="N2.1", result="holds (predicted failure observed: fiber gcd(u,m), image p^(k-1) for u = p*t, no return to a unit; u = 0 image {0} is a friction)", window="m in {4,9,25,49,121}: 17,764 evaluations, 1,834 orbits, exhaustive")
con("U03-fifth-operator:0106", lanes=["3", "5", "7", "11"], family="Fermat mutant a^(m-2) on prime powers", test="N2.2", result="holds: wrong on 4/6, 16/20, 36/42, 100/110 units mod 9, 25, 49, 121", window="all units of 9 moduli; controls 7 primes")
con("U03-fifth-operator:0027", lanes=L6, family="prime power p^k in the Field Layer", test="N2.5", basis="COMPUTED", result="holds for 27 prime powers of the six lanes <= 3,200 (fiber constancy broken, silent Fermat failure); H_shadow sign is a friction", window="27 moduli <= 3,200 exhaustive; 42 moduli <= 30,030 for W")
con("U03-fifth-operator:0028", lanes=["11"], family="prime power as dependent sister: depth a = A/gcd(M,A)", test="N2.3", result="holds: a = 11 for 121 and 242, S6 readings unchanged (N2.4c 30,030/30,030)", window="[0,330,330) and [0,30030)")
con("U03-fifth-operator:0107", lanes=["2", "11"], test="N2.3", result="holds with correction: d(121) = 11, d(242) = 22, a = 11 for both; added depth 11, zero new prime dimension, S6 readings unchanged", window="1,051,050 trials per sister; depth over [0,330,330)")
con("U03-fifth-operator:0108", lanes=["2", "11"], basis="STATED", test="N2.3", result="holds for A = 242 (lanes 2 and 11, 330,330 of 1,051,050 detected, 0% on 3,5,7,13); fails at lane 2 for A = 121 (detects lane 11 only: 300,300 of 1,051,050); 0 admitted through the contract (N2.4d)", window="[0,30030) x 35 faults exhaustive; [0,330,330) extension", quote="100% fault detection on Lanes 2 and 11 vs. 0% on {3, 5, 7, 13} (T32)")
con("U03-fifth-operator:0082", lanes=L6, family="phase lock: detects lane-p faults iff p | d", test="N2.3", result="holds: detection = [p | gcd(M,A)] on all (sister, trial) pairs, 13 sisters x 1,051,050; ledger totals T05 26.46M and T32 1.50M not reproduced (DAG N2.D1)", window="1,051,050 trials x 13 sisters")
con("U03-fifth-operator:0101", lanes=["2", "11"], basis="STATED", test="N2.3", result="holds in part: lane 11 is guarded only by 242 (and 121): without 242 the schedule detects 750,750 of 1,051,050 and lane 11 0 of 300,300; the sheet index and root order parts are not tested here; wording friction (lock modulo 22, not 11/121)", window="schedule (260,365,584,819) with and without 242, 121", quote="Drop Lane 11: ... breaks the mod 11/121 lock on {242}")
con("U03-fifth-operator:0119", lanes=["11", "3", "7"], basis="STATED", test="N2.4", result="holds for the 242 half (Config(260,365,584,819) refused naming missing [11]); the 819 half (missing {3,7}) not observed in this registered run", window="coverage probes N2.4b", quote="drop 242 or 819, Coverage Gate must fail and name missing primes 11 or {3, 7}")
con("U03-fifth-operator:0025", lanes=L6, basis="STATED", test="N2.4", result="holds for the schedule with 242 (preflight C_main/C_121first/C_242first: union of guarded primes = [2, 3, 5, 7, 11, 13], lanes 2 and 11 hooked)", window="4 preflights; coverage probes")
con("U03-fifth-operator:0026", lanes=L6, basis="STATED", test="N2.4", result="holds: coverage gate accepts the six-sister schedules and refuses the dropped ones naming the missing prime", window="N2.4b: 3 refusals + 3 acceptances + 6 C_pp drop-one refusals")
con("docs-root-01:0312", family="sister tray with composite or higher-power modulus: readable only when one sister resolves the target", lanes=["11"], basis="COMPUTED", test="N2.4", result="holds: readable(121) and readable(242) are False under (260,365,584,819,11) and transduce(242) is refused naming a sister at 121; exact on 660,660 X with 121 or 242 attached", window="signed window [-330,330, 330,330)")
con("docs-root-01:0333", lanes=["11"], basis="STATED", test="N2.3", result="holds: 121 supplies a = 11; duplicating the mod-11 lane (A = 11, 22) adds zero depth (30,030 pairs, 1 reading per r)", window="[0,330,330)", quote="A mod-121 sister shares 11 with the primary and supplies one further factor of 11. Duplicating the existing mod-11 lane contributes none.")
con("docs-root-01:0335", lanes=["11"], basis="STATED", test="N2.4", result="holds for the first part (X = 30,031, target 242: shell 1, sister reads 23, class (1, 11), result 23); 'representative 12 gives the same answer' not exercised here (DAG N2.D5)", window="single worked call, plus the full signed window of N2.4f")
con("U05-fifth2-offbyone:0076", lanes=["2", "11"], basis="STATED", test="N2.4", result="holds: 121 gives d = 11, a = 11; (1 + 22*1) mod 242 = 23 reproduced by transduce(242) = 23", window="X = 30,031")
con("docs-root-01:0334", lanes=["2", "11"], basis="HYPOTHESIS", result="untested (pooled reading of sisters 4 and 121 for target 484; the contract allows one sister per target): DAG N2.D4", window="not run", note="N2.4h covers 4 and 121 each as a single-sister reader of its own square only")
con("U04-prime-family:0068", family="Lemma 7.2 kernel and image of multiplication by p on Z/p^k", lanes=L6, test="N2.5", result="holds on 36 moduli p^k <= 30,030 (k >= 2)", window="36 moduli exhaustive")
con("U04-prime-family:0069", family="Lemma 7.3 unit group order and Euler", lanes=L6, test="N2.2", result="holds in part: phi = 2, 6, 20, 42, 110 and a^phi(m) = 1 on all units of nine moduli; unit-group exponent consistent with the stated structure (max unit order 2 of phi 4 for m = 8, 4 of phi 8 for m = 16, cyclic otherwise); the isomorphism itself not tested", window="9 moduli")
con("U04-prime-family:0070", family="R1 squarefree primary: every lane a field", lanes=L6, test="N2.1", result="holds: only non-unit 0, fibers 1, no zero divisor for primes 2,3,5,7,11,13", window="prime moduli 2..13 exhaustive")
con("U04-prime-family:0071", lanes=L6, family="R2 prime powers are sister trays adjoining depth", test="N2.5", result="holds: sisters 4, 9, 25, 49, 169, 8, 27, 125, 343, 1331, 2197: d = p, a = p^(k-1), 100% on lane p and 0% on the other five", window="11 sisters x 1,051,050 trials")
con("U04-prime-family:0072", family="R3 multiplication by a non-unit is a seam projection, not a movement step", lanes=L6, test="N2.1", result="holds: fibers gcd(u,m) > 1 and the iteration is trapped in the ideal for m = 4, 9, 25, 49, 121", window="1,834 orbits")
con("U04-prime-family:0073", family="R4 Fermat/Euler are order statements, not transitions", lanes=L6, test="N2.2", result="holds: a^phi(m) = 1 on all units while the Fermat power fails as an inverse (wrong on 100 of 110 units mod 121)", window="9 moduli")
con("U04-prime-family:0076", lanes=["11"], basis="STATED", test="N2.5", result="holds for the primary and with a correction for C_8: capacity of 121 = 11, 11, 121 and of 1331 = 121, 121, 1331 on P = 30,030, 9,699,690, 881,790 (9,699,690 contains 11 once)", window="K in [0,A)", quote="On 11-free payload (e.g., C_8): 121 sister has capacity 121 (full depth).")
con("U04-prime-family:0122", lanes=["11"], basis="STATED", test="N2.6", result="holds: ord_11(2) = 10, ord_11(4) = 5, ord_121(4) = 55, ord_121(81) = 5", window="exact orders by repeated multiplication")
con("U07-emission-census:0057", lanes=["2", "3", "5", "11", "13"], basis="COMPUTED", test="N2.6", result="holds: 12 rows equal (units, mismatches, output collisions)", window="12 lanes of census_output.txt F")
con("U07-emission-census:0062", lanes=L6, basis="STATED", test="N2.6", result="holds: 10 nonzero nilpotents of Z/121 (11..110), none for the six primes", window="a in [1,120], exponents 1..3")
con("U07-emission-census:0044", lanes=["11"], basis="COMPUTED", test="N2.6", result="holds: lane 121 under x -> 11x: 11 outputs, 110 collisions", window="121 inputs")
con("U07-emission-census:0045", lanes=["11"], basis="COMPUTED", test="N2.6", result="holds: x -> 2x on lane 121 injective with inverse 61x", window="121 inputs")
con("U07-emission-census:0047", lanes=["11"], basis="COMPUTED", test="N2.6", result="holds: sister 121 next to shell 66: 726 pairs, 11 outputs, 715 collisions", window="66 x 121 / 11 = 726 pairs")
con("U07-emission-census:0129", lanes=["2", "11"], basis="STATED", test="N2.6", result="holds: reduced periods 4 -> 2 (shares lane 2), 121 -> 11 (shares lane 11)", window="two moduli")

D_ = [
    {"id": "N2.D1", "claim": "The ledger totals T05 (26.46M checks) and T32 (1.50M checks = 549,120 + 952,380 = 1,501,500 = 30,030 x 50) are reproducible under a stated fault model; the single-lane model of T30 (1,051,050 = 30,030 x 35) is reproduced in N2.3, but 30,030 does not divide 549,120, so T32 uses another fault model.",
     "test": "Reproduce the ledger fault models of T05 and T32 and count the faults and detections.", "inputs": "CRAM_Developer_Architect_Guide_v9_1.md (not in the repository; only the v9 hash is named in evidence/current/compendium-audit/README.md) or the owner's written definition of the T05 and T32 fault models.",
     "gate": "pass: counts equal 26.46M and 1.50M under a stated model; fail: any other count, printed with the model.", "status": "BLOCKED", "next": "Ask the owner for the ledger file or the definitions; N5 (phase lock) can then reproduce the totals. Nothing else in N2 depends on it."},
    {"id": "N2.D2", "claim": "Multi-lane faults, and joint faults of a primary lane together with a sister reading, are refused by the lock or the defect check under the schedules of N2 (sisters 121 and 242, and C_pp).",
     "test": "Phase-lock sweep with all 15 pairs of lanes and all fault values over X in [0,30030) through admit(); plus a primary fault with a sister reading raised to match it.", "inputs": "contract module, C_main, C_121only, C_242only, C_pp, four preflights.",
     "gate": "pass: ADMITTED = 0 and every refusal at T05 or T03f with the counts printed; fail: the first admitted combination printed.", "status": "PENDING", "next": "Run in the phase-lock test (N5)."},
    {"id": "N2.D3", "claim": "The fault sweeps and lock counts of N2.4d (X in [0,30030) only) are unchanged on signed windows and across the first and second lift (|K| >= 15,015).",
     "test": "Same sweep with X = h*M + r for h around +-15,015 and around the second rung, sisters 121 and 242.", "inputs": "contract module, windows around +-(15,015*30,030) and the second lift, sampled with a stated seed or exhaustive over r.",
     "gate": "pass: T05 counts equal the offline counts of N2.3 and ADMITTED = 0; fail: first deviating window.", "status": "PENDING", "next": "Run in the boundary-window test (N8). N2.4f and N2.4g already cover transduction on the signed window of two periods and on 2,008 large and lifted integers."},
    {"id": "N2.D4", "claim": "Target 484 is read by the pooled pair of sisters 4 and 121 (winding mod 2 and mod 11, source period 660,660) as docs/WINDING_ENGINE.md states, while the contract's readability gate allows one covering sister per target.",
     "test": "Config((260,365,584,819,4,121)).readable(484) through the module, and a pooled reading of X mod 484 over X in [0,660,660) labelled baseline outside the contract, with the 'either alone leaves an alias' controls.", "inputs": "contract module, sisters 4 and 121, target 484, h = 484/gcd(30030,484) = 242.",
     "gate": "pass: the module refuses (or accepts) with the message printed and the pooled reading equals X mod 484 on 660,660 of 660,660 while either sister alone aliases; fail: first X where the pooled reading differs.", "status": "PENDING", "next": "Run in the transduction test (N7); state the pooled-readability criterion as a friction against the single-sister gate."},
    {"id": "N2.D5", "claim": "Replacing the winding representative by 12 gives the same answer (docs-root-01:0335): (1 + 30030*12) mod 242 = 23, because M*11 = 330,330 = 242*1365.",
     "test": "transduce with every representative K + 11*j, j in [0,1000], over a window of X; the register collector already computed 360,361 mod 242 = 23.", "inputs": "contract module K_overlap and transduce, sister 121, target 242.",
     "gate": "pass: identical output for all representatives; fail: the first representative that differs.", "status": "PENDING", "next": "Run in the transduction test (N7)."},
    {"id": "N2.D6", "claim": "Composite lock sisters 22^(i+1) beside the stars read 4, 242, 484 and 34 and miss 9, 25, 49, 169 (docs-root-01:0356, :0441), and the localization control 'drop 1332 only' leaves lanes 3 and 7 on the identical failing-sister signature {819} (U03-fifth-operator:0103).",
     "test": "Phase 1 and the star-tower tests on the contract with sisters 22, 484, 10,648 and 1332 declared.", "inputs": "contract module, sisters 22^(i+1) and 1332 = 2^2*3^2*37.",
     "gate": "pass: the stated targets read exactly and the stated misses occur; the dropped-1332 signature is {819} for lanes 3 and 7; fail: first deviation.", "status": "PENDING", "next": "Run in the localization and star-tower tests (N3 and N7)."},
    {"id": "N2.D7", "claim": "A prime-power sister as an extension lane (Config(extension=...)) is guarded by the pairwise locks and the defect check.",
     "test": "Declare 121 or 242 as an extension lane and repeat the fault sweep of N2.4d.", "inputs": "contract module, Config(sisters, extension=(121,)) and (242,).",
     "gate": "pass: ADMITTED = 0 and pairwise T05 counts as predicted from gcd(a, b); fail: first admitted fault.", "status": "PENDING", "next": "Run in the extension-lane test (B8)."},
    {"id": "N2.D8", "claim": "The Update Law moves every tray, sisters 121 and 242 included, by the same map for sequential steps through the first lift.",
     "test": "step_add sequences with sisters 121 and 242 present, with the single-tray step mutant (T08b) applied to 121 and to 242.", "inputs": "contract module step_add; the preflights of C_121first and C_242first ran T08b on sisters 121 and 242 once each (the controls only).",
     "gate": "pass: states admitted at every step, the mutant refused at T05 at the first step; fail: first refusal of a legitimate step.", "status": "PENDING", "next": "Run in the sequential-run test (N6/N8)."},
    {"id": "N2.D9", "claim": "Dropping 819 from the schedule makes the Coverage Gate raise and name exactly {3, 7} (second half of U03-fifth-operator:0119).",
     "test": "Config((260,365,584,242)) refused with the message printed. An unregistered API smoke test in explore/smoke.py printed 'missing [3, 7]'; it is not a registered run.", "inputs": "contract module Config.",
     "gate": "pass: refusal at gate 3 coverage naming missing [3, 7]; fail: any other message or acceptance.", "status": "PENDING", "next": "Run in the negative-control test (N4)."},
]

F = [
    "F1 (ledger absent): the ledger ids T05, T21, T30, T32, T33 refer to CRAM_Developer_Architect_Guide_v9_1.md, which is not in the repository (only the v9 hash is named in evidence/current/compendium-audit/README.md). The statements were tested directly. The ledger totals T05 26.46M and T32 1.50M (= 549,120 + 952,380 = 1,501,500 = 30,030 x 50; 30,030 does not divide 549,120, so T32 is not the single-lane model) are not reproducible here (DAG N2.D1). Reproduced exactly: T30's 1,051,050 = 30,030 x 35 and its 750,750 missed faults for A = 11.",
    "F2 (H_shadow sign): the source section 1.2 writes '(H_shadow = 0)' beside 'breaking fiber constancy', while Phase 2 writes 'H_shadow > 0' for the same collapse. The repository's own usage (evidence/current/ramanujan-mock-theta-2026-12-13/cram_skill_v2/REPORT.md line 36 labels bijective operations '(H_shadow = 0)') settles it: the collapse is H_shadow > 0. Tested as the integer comparison fiber size > 1. Correction for the source: '(breaking fiber constancy, H_shadow > 0)'.",
    "F3 (Test 2B numbers): 'd = gcd(30030, 121) = 11' holds for 121; for 242 d = 22 (a = 11 for both). 'Lanes 2 and 11' holds for 242 only: 242 detects lanes 2 and 11 (330,330 of 1,051,050, missed 720,720); 121 detects lane 11 only (300,300, missed 750,750, the same figure the source gives for A = 11). The 0% on {3,5,7,13} holds for both at the lock level. Correction: state the detection set per attached sister.",
    "F4 (0% is not admitted): '0% on {3,5,7,13}' is the lock-level figure. Through the contract module no single-lane primary fault is admitted under any subset of sisters: the faults the lock misses are refused by the star-pair defect check (T03f) at the P-1 = 30,029 and P+1 = 30,031 readings. {242}: T05 330,330, T03f 720,720; {121}: T05 300,300, T03f 750,750; ADMITTED 0 in all six subsets (6 x 1,051,050 trials) and in all seven C_pp subsets.",
    "F5 (image of a non-unit): the image of x -> u*x is pZ/mZ of size p^(k-1) for u = p*t with p not dividing t (valuation 1); for u = 0 it is {0}, and for valuation j it is p^j Z/mZ of size p^(k-j) (N2.5a, 27 moduli). The mutant 'size p^(k-1) for every non-unit' fails on every modulus.",
    "F6 (lock wording): U03-fifth-operator:0101 'breaks the mod 11/121 lock on {242}': the lock on 242 is modulo d = gcd(M,242) = 22, the reduced modulus (depth) is a = 11, and 121 is a divisor of the sister, not a lock modulus. A lock modulo A raises 300,300 false alarms on 330,330 clean addresses for 121 and for 242; the lock modulo d raises 0.",
    "F7 (C_8 capacity): U04-prime-family:0076 says a 121 sister has full capacity 121 on the 11-free payload C_8; 9,699,690 = 2*3*5*7*11*13*17*19 contains 11 once, so the capacity there is 11. Computed capacities of 121: 11, 11, 121 and of 1331: 121, 121, 1331 on P = 30,030, 9,699,690, 881,790 (881,790 is 11-free).",
    "F8 (two readings of R): the module's Config.R includes the star anchors, 8689753462764 = 9,636 x 30,031 x 30,029 for the six-sister schedules, while the source's sister-only figures are lcm(a_i) = 9636 and M x 9636 = 289,369,080 for (260,365,584,819,242); both are printed, and adding 121 changes neither (9636), while 11 in place of 242 gives 876.",
    "F9 (label reuse): 'T05' is a ledger test id (26.46M checks) in the source and also the module's gate name 'gate 4 (T05)' (phase lock). The Fermat count of Phase 2 is tagged '(T05)' and the 2B detection '(T32)'; the labels did not affect any test here.",
    "F10 (process disclosure): before registration, an unregistered draft prereg from an earlier attempt existed, and arithmetic spot checks (explore/prereg_checks.py), an API smoke test on X = 12345 and X = 30031 (explore/smoke.py) and timing loops were run; none is a registered run. After registration, partial dry runs of single nodes (explore/partial_*.txt) were used to find script bugs (the first N2.6 regexes did not match the repository file layout and were corrected); no claim, gate or predicted number was changed after registration, and out.txt is the single full run of run.py under the runner.",
]

res = {
    "tid": "N2",
    "title": "Prime powers p^k as a compute modulus (negative control: Test 2A and the Fermat-inverse mutant) and as a dependent sister (Test 2B)",
    "run_kind": "CRAM run",
    "prereg_sha256": sha,
    "criteria": C,
    "recorded": R,
    "connections": CON,
    "dag": D_,
    "frictions": F,
}
json.dump(res, open(D + "/result.json", "w"), indent=1, ensure_ascii=True)
with open(S + "/connections/N2.jsonl", "w") as fh:
    for c in CON:
        fh.write(json.dumps(c, ensure_ascii=True) + "\n")

# strict self-check: every number of four or more digits in an observed string occurs in out.txt
bad = []
for c in C:
    for tok in re.findall(r"\d[\d,]{3,}", c["observed"]):
        tok = tok.rstrip(",")
        if tok not in out:
            bad.append((c["id"], tok))
print("criteria", len(C), "connections", len(CON), "dag", len(D_), "frictions", len(F))
print("numbers of 4+ digits in observed strings missing from out.txt:", bad)
