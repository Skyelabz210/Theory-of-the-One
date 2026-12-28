# whiteFront: report (26 December 2026)

Agent whiteFront, for Anthony Diaz. All numbers below are printed by cells (Claude Science runs) and sit in the log named beside them; the verbatim lines are pasted under each node. No birth value is in this file (the natal tests are given as counts; their files are under `hold/`). Everything labelled "Claude's choice" is mine and says how to undo it. Pass and fail for every node were written in `PREREG.md` before its run, except where this report says otherwise (section 7).

## 0. Words used here, in plain terms

- **lock on lane 37**: the weights w = 32 + 36 K at which lane 37 reads 0 on the numerator of B_w / w (Bernoulli numbers); K is built from base-37 digits [7, 28, 21, 30, 4, 17, 26] (his Ramanujan paper 18, Table I). **lift s**: the s-th digit. **shell**: 36 x 37^(s-1), the span over which digit s cycles. **candidate**: one of the 37 values of the next digit.
- **star tower**: P_0 = 36, A_0 = 37, P_(t+1) = P_t x A_t, A_t = P_t + 1 (the star pair lifted). **lock tower's own pairs**: shell 36 x 37^(s-1) with anchor shell + 1. **K-read at a pair**: one subtraction of two transductions (tray P_t and tray A_t) mod A_t.
- **written on / clear ground** (WF-T3): at the states where a lock lane reads 0, the other lanes' readings differ from the rest more than in any of 10,000 relabelings ("written on"), or not ("clear ground").
- **ledger**: `/home/claude/results/white_gradient_follow_out.csv` of the earlier run. **TONE5_v1**: his measuring transform (white_field.py), rebuilt in `wf_measure.py`. **side letter** R or L: the white centre of a page lies right or left of the midline of the measured region. **R|L fold**: page a is R and the next page b is L (white on both sides of the fold). **H1 to H11**: the eleven headline results of the earlier run, defined in `wf_d1_family.py` and `PREREG.md`.
- Evidence grades: ARITHMETIC (exact integers on the contract or in Python integers), MEASURED (counted against a stated control), OBSERVED (seen by eye on a source image), HYPOTHESIS_ACTIVE, REJECTED_BY_GATE, BLOCKED.

## 1. Results first

| node | what it asks, in plain words | result (source) | status, grade |
|---|---|---|---|
| WF-F1 | at lifts 1 to 7 of the lock on lane 37, do all 37 candidates read, and does only the K-read candidate read 0 one digit deeper? | all 37 candidates read at every lift; the only candidate reading 0 is [7], [28], [21], [30], [4], [17], [26] at lifts 1 to 7; step 21 per candidate at every lift, linear in j (`wf_f1_lifts67_log.txt`) | PASS, ARITHMETIC |
| WF-F6 | can the step 21 be found from sigma readings on lane 37 alone? | at the 32 of 37 weights where the pivot is a unit the sigma route equals the Bernoulli route; step 21 at lift 1 and at lift 2; windings 7 and 28 from the first two weights (`wf_f6_sigma_step_log.txt`) | PASS at lifts 1 and 2, ARITHMETIC. Lifts 3 and up: BLOCKED on compute (section 6) |
| WF-T1 (= F3) | does the lock deepen pair by pair along the star tower, and does tray 1333 read 0? | the resolved 37-part along the star tower is [1, 1, 1, 1]; tray 1333 never reads 0 (`wf_t1_star_tower_log.txt`) | FAIL as written; first stop at pair 1 (1332, 1333). ARITHMETIC |
| WF-T1b | does tray 1,775,557 = 7 x 253,651 carry a Bernoulli lock of its own? | 253,651 is an irregular prime, index k = 122,972 (unique), controls on 8 known pairs and 4 regular primes pass (`wf_t1b_irregular_index_log.txt`) | PASS, ARITHMETIC |
| WF-T2 | does the written order of the seven digits carry an order rule? | no: smaller tails 1856 / 4184 / 1362 of 5,040 orderings (need under 50); readings at 0: 10 / 108 / 22 of 120 (need at most 1) (`wf_t2_orderings_log.txt`) | FAIL (written order is typical), MEASURED |
| WF-T3 | are the lock states "written on"? | tau(n) at lanes 5, 7, 23: written on (0 of 10,000 relabelings reach D); p(n) at lanes 5, 7, 11: clear ground (2,050 / 8,329 / 7,891 of 10,000 reach D) (`wf_t3_lock_tables_log.txt`) | PASS for the 3 tau pairs, FAIL (clear ground) for the 3 p pairs, MEASURED |
| WF-T4 | are opposite cusps a unit of two with one fixed relation (half the circle)? | Placidus and Regiomontanus: 6 of 6 pairs equal the half-circle tuple, one winding (21), 24 of 24 mutants fail exactly their own pair (`hold/wf_t456_natal_log.txt`) | PASS, ARITHMETIC |
| WF-T5 | do reads grow with the units at a level (6 pairs, 2 quadrants), not with the 12 cusps? | 6 pair reads, 2 quadrant reads; derived = direct 12 of 12 and 4 of 4; the four arcs close the circle (same log) | PASS, ARITHMETIC |
| WF-T6 | bodies are units of one page, houses of two? | 10 of 10 body places by one tray read each, 0 pair reads; 48 of 48 cusp mutants caught; body mutants 0 of 10, which is by construction (no pair exists) (same log) | PASS, ARITHMETIC (the 0 of 10 is a design statement, not a measurement) |
| WF-T7 | does every pattern claim carry an exact count or a seeded-shuffle control? | carried: H1, H3, H8, H11, T2, T3, T4 to T6; H6 turns out not to be a pattern (sign test 1 in 7); no chance model in this run for H4 (pooled), H5, H7, H9, H10 (`wf_t7_controls_log.txt`, `wf_d2_slub_log.txt`) | FAIL as written (those five are listed), MEASURED |
| WF-D1 | which of H1 to H11 survive one-at-a-time changes of the thresholds? | rebuilt measurement equals the ledger on 7254 of 7254 values; all 11 pass at the base point; STABLE at all 52 points: H4, H5, H6, H7, H9, H11; fails at points: H1 (7), H2 (5), H3 (1), H8 (1), H10 (9) (`wf_d1_family_log.txt`) | run, MEASURED |
| WF-D2 | same side strings on the second imaging (SLUB)? | F29-F45 and F61-F74 identical; F51-F60 differs at one page (pdf 60: white centre 502 vs 495 per mille, side line 500) (`wf_d2_slub_log.txt`) | FAIL as written, MEASURED |
| WF-D2b | is that page a line case, and is H10's failure on SLUB the ink rendering? | yes to both: largest between-imaging difference of the white centre is 29 per mille; with the SLUB ink threshold matching the facsimile's pooled ink share (97), H10 passes (`wf_d2b_why_log.txt`) | PASS, MEASURED |
| WF-D3 | white at the fold sides outside / inside the painted frame line | not run to the split: no edge rule finds both leaf edges on all 41 pages (`wf_d3_edges_log.txt`) | BLOCKED (section 6) |

What the numbers say about the system (my reading, marked as such):

1. The lock deepens along the lock tower's own pairs, not along the star tower. Along the star tower A_t is 1 mod 37 for t >= 1 and v_37(P_t) = 1, so the 37-part never grows past 37^1 (Claude's reading of the printed rows in WF-T1 A.). The next test I would run is the K-read on the lock tower's own pairs (shell 36 x 37^(s-1), anchor shell + 1; anchors 49,285 = 5 x 9857, 1,823,509 = 23 x 79,283, 67,469,797 = 1093 x 61,729), node WF-X1 in section 4 (PENDING).
2. Tray 1,775,557 carries a Bernoulli lock on lane 253,651 (class w = 122,972 mod 253,650) and Ramanujan locks on lane 7; neither is the lane-37 lock (WF-T1b, WF-T1 D.).
3. The tau(n) lock states carry structure on other lanes that the p(n) lock states do not (WF-T3). My untested reading: the known congruences of the cusp form Delta with divisor sums (HYPOTHESIS_ACTIVE).
4. On the white: side alternation in the three long runs is robust to most threshold changes and to the second imaging except at pages whose white centre sits on the side line (WF-D1, WF-D2b); the strongest count is H11 (1 of 10,000 relabelings reaches it); H6 (warmth falls at more folds than it rises) is at chance level; the ink-based results H9 and H10 depend on how the imaging renders ink (7,237 vs 27,067 ink pixels per million).

## 2. Results with the printed output behind every number

Cell numbers and descriptions below are those of the shared run record `/home/claude/results/log.md` (cells of all agents are in it; mine start with "whiteFront:").

### 2.1 WF-F1 (cell 142, "whiteFront: WF-F1 all 37 candidates at lifts 1-7, slip fixed, rerun"; the first run, cell 120 "whiteFront: WF-F1 all 37 candidates at lifts 1-7 on lane 37", stopped at the slip below; file `wf_f1_lifts67.py`, log `wf_f1_lifts67_log.txt`, 389.3 s)

Verbatim (the 37 readings of lifts 2 to 6 are in the log):

```
builds agree (primes and products against one pow per term) on three weights: [True, True, True]
lift 1: shell 36 | sum below 37^1 | lock 1 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -1 x 21^-1 = 7 | candidates reading 0: [7] | weight 284 | 0.0 s
         the 37 readings, j = 0..36: [1, 22, 6, 27, 11, 32, 16, 0, 21, 5, 26, 10, 31, 15, 36, 20, 4, 25, 9, 30, 14, 35, 19, 3, 24, 8, 29, 13, 34, 18, 2, 23, 7, 28, 12, 33, 17]
lift 2: shell 1,332 | sum below 37^2 | lock 2 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -4 x 21^-1 = 28 | candidates reading 0: [28] | weight 37,580 | 0.0 s
lift 3: shell 49,284 | sum below 37^2 | lock 3 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -3 x 21^-1 = 21 | candidates reading 0: [21] | weight 1,072,544 | 0.1 s
lift 4: shell 1,823,508 | sum below 37^3 | lock 4 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -36 x 21^-1 = 30 | candidates reading 0: [30] | weight 55,777,784 | 2.3 s
lift 5: shell 67,469,796 | sum below 37^3 | lock 5 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -27 x 21^-1 = 4 | candidates reading 0: [4] | weight 325,656,968 | 4.9 s
lift 6: shell 2,496,382,452 | sum below 37^4 | lock 6 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -13 x 21^-1 = 17 | candidates reading 0: [17] | weight 42,764,158,652 | 104.2 s
lift 7: shell 92,366,150,724 | sum below 37^4 | lock 7 digits deep at all 37 candidates: True | step per candidate 21 (linear in j: True) | K-read -9 x 21^-1 = 26 | candidates reading 0: [26] | weight 2,444,284,077,476 | 239.1 s
winding digits, base 37, lift 1 upward: [7, 28, 21, 30, 4, 17, 26]
earlier run digits [7, 28, 21, 30, 4, 17, 26] and weights 284, 37,580, 1,072,544, 55,777,784, 325,656,968, 42,764,158,652, 2,444,284,077,476 reproduced: True
WF-F1 gate (0 only at the K-read, every lift 1..7, lock deep at every candidate, same step 21, linear): True
total 389.3 s
```

Slip found by the first run, fixed in my copy: the weight w = 1184 = 37 x 32 at lift 1 is not a unit on lane 37 (the first version divided by w mod 37 and stopped). `reading()` now writes w = 37^v u and reads digit t + v divided by u. The node, pass and fail did not change (section 4, WF-X2).

Claude's choice: the powers are formed from primes and products (faster than one pow per term); undo: the earlier `low_sum_digits`. The brief's estimate for lifts 6 and 7 was about 13 minutes; the run took 104.2 s + 239.1 s.

### 2.2 WF-F6 (cell 133, "whiteFront: WF-F6 rerun with the evaluation fixed to the PREREG rule"; first run cell 131 "whiteFront: WF-F6 step 21 from sigma readings on lane 37"; `wf_f6_sigma_step.py`, `wf_f6_sigma_step_log.txt`, 14.3 s)

```
tangent numbers to index 2947 and tau to 260 built: 13.9 s
method check, exact rationals at w = 32, 68, 104: constant from sigma readings equals -B_w/(2w): [True, True, True]
  readable weights 32 of 37; the two routes equal at every readable K: True | step per lap between consecutive readable K (sigma route): {21} | winding from K = 0, 1 alone: -1 x 21^-1 = 7 (mod 37)
lift 2, w = 284 + 1332 j, j = 0, 1, 2, reading ((B_w/w)/37^2) mod 37
  sigma route   : [4, 25, 9] | Bernoulli route: [4, 25, 9] | pivot S_B mod 37: [36, 36, 10]
  equal at every j: True | steps: {21} | winding from j = 0, 1 alone: -4 x 21^-1 = 28 (mod 37)
WF-F6 gate (sigma route equals Bernoulli route where the pivot is a unit; step 21 at lifts 1 and 2; windings 7 and 28 from the first two weights): True
weights whose pivot is not a unit mod 37 (not readable on lane 37 alone): [680, 1184, 1220, 1256, 1292]
```

(The lift 1 lines with the two 37-long reading lists and the pivot list are in the log.) Slip found by the first run, fixed in my copy: the first gate also compared the five weights whose pivot is not a unit mod 37; the node already says those are "not readable on lane 37 alone" (not a fail), so the comparison now uses the readable weights and prints the others (WF-X3).

### 2.3 WF-T1 (cell 209, "whiteFront: WF-T1 lock on the star tower, contract pair reads, tray 1333, atlas lanes"; `wf_t1_star_tower.py`, `wf_t1_star_tower_log.txt`, 1.7 s)

Setup shown in section 3.1. The tower and the verdict, verbatim:

```
   pair 0: P_0 = 36 = 2^2 x 3^2 | A_0 = 37 = 37 | v37(P) = 0, v37(A) = 1 | A mod 37 = 0 | gcd(30030, A) = 1
   pair 1: P_1 = 1,332 = 2^2 x 3^2 x 37 | A_1 = 1,333 = 31 x 43 | v37(P) = 1, v37(A) = 0 | A mod 37 = 1 | gcd(30030, A) = 1
   pair 2: P_2 = 1,775,556 = 2^2 x 3^2 x 31 x 37 x 43 | A_2 = 1,775,557 = 7 x 253651 | v37(P) = 1, v37(A) = 0 | A mod 37 = 1 | gcd(30030, A) = 7
   pair 3: P_3 = 3,152,600,884,692 = 2^2 x 3^2 x 7 x 31 x 37 x 43 x 253651 | A_3 = 3,152,600,884,693 = 13 x 86197 x 2813413 | v37(P) = 1, v37(A) = 0 | A mod 37 = 1 | gcd(30030, A) = 13
   37-part of the modulus resolved by pairs 0..t (exponent of 37 in the lcm of every P_i and A_i, i <= t), star tower, t = 0..3: [1, 1, 1, 1]
   the same for the lock tower's own pairs, lift s = 1..7: [1, 1, 2, 3, 4, 5, 6]
   lock depth the shell carries together with lane 37 (v37(P) + 1), star tower t = 0..3: [1, 2, 2, 2]; lock tower lift s = 1..7: [1, 2, 3, 4, 5, 6, 7]
   lock tower lift 3: shell 49,284 anchor 49,285 = 5 x 9857
   lock tower lift 4: shell 1,823,508 anchor 1,823,509 = 23 x 79283
   lock tower lift 5: shell 67,469,796 anchor 67,469,797 = 1093 x 61729
   K-read at pair t (transduce(P_t) - transduce(A_t)) mod A_t equals floor(w / P_t) mod A_t (number-line oracle, verification only): 28 of 28
   pair 0: K-read mod 37 equals the lock digit 1 at 7 of 7 weights that carry that digit
   pair 1: K-read mod 37 equals the lock digit 2 at 2 of 6 weights that carry that digit
   pair 2: K-read mod 37 equals the lock digit 3 at 0 of 5 weights that carry that digit
   pair 3: K-read mod 37 equals the lock digit 4 at 0 of 4 weights that carry that digit
   lane 31: readings at 196 weights, poles at 14 weights (all multiples of 30: True), readings equal to 0: 0; smallest even period in w seen: 30; a shift by 1332 acts as a shift by 12 on lane 31: reading unchanged at 14 of 177 weights
   lane 43: readings at 200 weights, poles at 10 weights (all multiples of 42: True), readings equal to 0: 0; smallest even period in w seen: 42; a shift by 1332 acts as a shift by 30 on lane 43: reading unchanged at 9 of 176 weights
   tray 1333: weights at which either prime reads 0: 0; joint period lcm(30, 42) = 210; the lock weights modulo 210: [74, 200, 74, 104, 98, 152, 206]
   positive controls all found: True
   p(n) on lane 7: forced classes [5]
   tau(n) on lane 7: forced classes [0, 3, 5, 6]
WF-T1 as written before the run: (1) the resolved 37-part grows at pair t = 0, 1, 2: [True, False, False] | (2) the source reads 0 on tray 1333 at some class: False
   verdict: FAIL | first pair where the resolved 37-part stops growing: 1 (1332, 1333) | lock depth carried by pair t (v37(P_t) + 1): [1, 2, 2, 2] against the lock lift s needing depth s
```

Two readings of "stops growing" (both printed): the lcm-based 37-part stops at pair 1 (pre-registered); the lock depth carried by the shell with lane 37 (v37(P) + 1, Claude's reading, undo: ignore the second list) stalls at pair 2 (needs 3, carries 2). The star shells P_t jump past the lock shell (printed: star shells 36, 1,332, 1,775,556, 3,152,600,884,692 against lock shells 36, 1,332, 49,284, 1,823,508, ...), so the pair read at pair 1 equals the lock digit 2 at the two weights where floor(w / 1332) is below 1333 (28 and 805) and not at the four where it is above (2 of 6 printed). The positive controls in D. (p lanes 5, 7, 11; tau lanes 5 and 23) all fired, so the "no forced classes on lanes 31 and 43" lines are real nulls.

### 2.4 WF-T1b (cell 218, "whiteFront: WF-T1 addendum rerun after fixing the factorial range"; first run cell 217 "whiteFront: WF-T1 addendum irregular index of 253,651 by exact series inversion"; `wf_t1b_irregular_index.py`, log, 91.1 s)

```
controls all pass: True 0.0 s
p = 253651: even k <= p - 3 with p dividing the numerator of B_k: [122972] | 81.9 s
p = 86197: even k <= p - 3 with p dividing the numerator of B_k: [] | 9.2 s
```

(Controls: pairs (37, 32), (59, 44), (67, 58), (101, 68), (103, 24), (131, 22), (157, 62), (157, 110) found; 31, 43, 89, 97 give none; full lines in the log.) Literature: 253,651 is listed in the irregular primes (OEIS A000928 b-file, data of B. Kellner; downloaded b-file sha256 `a784507d53314aacdd4b3f17d2088e456d791c94a0894bc28ba4bc15f8b3dbf8`, 10,000 terms, 37 to 294,001). 2,813,413 (a factor of A_3) lies beyond that list and was not read. Hand arithmetic, not printed by a cell: P_2 = 7 x 253,650 + 6 and gcd(P_2, 253,650) = 6, so the class 122,972 mod 253,650 does not wind over the pair's shell.

### 2.5 WF-T2 (cell 177, "whiteFront: WF-T2 all 5,040 and 120 orderings of the winding digits"; `wf_t2_orderings.py`, log, 45.9 s)

```
written digits, lift 1 to 7: [7, 28, 21, 30, 4, 17, 26] | signed steps [-16, -7, 9, 11, 13, 9]
   sum of |step|                              written  65 | orderings <= it: 3380 | orderings >= it: 1856 | of 5040 | smaller tail 1856 | pass: False
   most digits on one constant nonzero step   written   2 | orderings <= it: 4184 | orderings >= it: 5040 | of 5040 | smaller tail 4184 | pass: False
   turns                                      written   1 | orderings <= it: 1362 | orderings >= it: 4766 | of 5040 | smaller tail 1362 | pass: False
   WF-T2 written digits, lift 1 to 7: FAIL (smaller tail under 50 orderings on at least one statistic)
readings at candidate 0, lift 3 to 7: [3, 36, 27, 13, 9] | signed steps [-4, -9, -14, -4]
   sum of |step|                              written  31 | orderings <= it:   10 | orderings >= it:  114 | of 120 | smaller tail   10 | pass: False
   most digits on one constant nonzero step   written   2 | orderings <= it:  108 | orderings >= it:  120 | of 120 | smaller tail  108 | pass: False
   turns                                      written   0 | orderings <= it:   22 | orderings >= it:  120 | of 120 | smaller tail   22 | pass: False
   WF-T2 readings at candidate 0, lift 3 to 7: FAIL (smaller tail under 2 orderings on at least one statistic)
calibration: 1000 random sets of seven digits, random written order, same rule (smaller tail under 50 of 5,040 on at least one of three statistics): passes 17 of 1000
calibration: 1000 random sets of five readings, random written order, same rule (smaller tail at most 1 of 120 on at least one statistic): passes 0 of 1000
```

The label "under 2 orderings" in the second FAIL line means "at most 1" (the pre-registered rule); harmless. The calibration (seeds 20261226 and 20261227) is Claude's addition: the rule passes by chance in 17 of 1000 sets of seven digits; undo: ignore it.

### 2.6 WF-T3 (cell 237, "whiteFront: WF-T3 what sits at the lock, tables against 10,000 relabelings"; `wf_t3_lock_tables.py`, log, 112.4 s)

Setup in section 3.2. Verdict lines verbatim (the lane-by-lane lists and the literal-table lines are in the log):

```
--- p(n), lock lane 5: ... split by the reading on the lock lane: D = 23,074,372,986; relabelings reaching D: 2050 of 10000; largest relabeled D = 38,806,748,986; verdict: clear ground
--- p(n), lock lane 7: ... split by the reading on the lock lane: D = 17,426,419,478; relabelings reaching D: 8329 of 10000; largest relabeled D = 31,953,987,478; verdict: clear ground
--- p(n), lock lane 11: ... split by the reading on the lock lane: D = 13,412,785,604; relabelings reaching D: 7891 of 10000; largest relabeled D = 26,517,037,604; verdict: clear ground
--- tau(n), lock lane 5: ... split by the reading on the lock lane: D = 163,099,247,892; relabelings reaching D: 0 of 10000; largest relabeled D = 31,577,789,518; verdict: written on
--- tau(n), lock lane 7: ... split by the reading on the lock lane: D = 105,217,953,620; relabelings reaching D: 0 of 10000; largest relabeled D = 31,304,252,958; verdict: written on
--- tau(n), lock lane 23: ... split by the reading on the lock lane: D = 81,946,871,044; relabelings reaching D: 0 of 10000; largest relabeled D = 25,883,828,588; verdict: written on
WF-T3 verdicts (split by reading, tables without the trivial part): {'p(n)@5': 'clear ground', 'p(n)@7': 'clear ground', 'p(n)@11': 'clear ground', 'tau(n)@5': 'written on', 'tau(n)@7': 'written on', 'tau(n)@23': 'written on'}
```

By forced class of addresses (printed): tau@5 and tau@7 written on (0 of 10000 reach D), tau@23 clear ground (6498 of 10000), p@5, p@7, p@11 clear ground (2096, 9383, 1348). Literal tables (full sister readings, which carry the lock prime and so the trivial part): p@5 and p@7 and all three tau pairs "written on", p@11 "clear ground" (2 of 10000). Tables whose own D no relabeling reaches (0 of 10000), read from the lane-by-lane lines: tau@5: lanes 3, 7, 11, sister 341, sister 115 mod 23; tau@7: lanes 2, 3, 5, sister 115, sister 203 mod 29, sister 23 (lane 13 reaches it in 1); tau@23: lanes 5, 7, 13, sister 481.

Claude's choice (decided before the run, in PREREG.md): tau at n = 1..1999, p at 0..1999; sister tables are reduced by the lock prime when it divides the modulus and dropped when the result repeats a table already used, because a sister that holds the lock prime differs from the rest trivially. Undo: the literal tables are printed beside every pair.

### 2.7 WF-T4, WF-T5, WF-T6 (cell 272, "whiteFront: WF-T4 to T6 natal axis pairs, ladder and one-page case on the contract (aggregate output only)"; code `wf_t456_natal.py`; log in `hold/`; 0.9 s; an earlier look at the shapes of the stored natal files, cell 254, failed with a KeyError and was redone as cell 255, no values printed)

Birth-derived files are only in `hold/` (named in `MANIFEST.md`). The code reads them by path and prints counts only. Aggregate lines of the held log (verbatim; the half-circle tuple is chart-independent):

```
   reference tuple of the half circle H over the trays [2, 3, 5, 7, 11, 13, 17, 19] then sisters [34, 57, 115, 203, 341, 481, 108000, 648000, 1296000] : (0, 0, 0, 3, 1, 2, 11, 5, 28, 24, 90, 24, 100, 93, 0, 0, 648000) (chart-independent)
   winding of +H and of -H over the star pair (one subtraction): 21 -22 | H / M = 21 remainder 17370
   [Placidus] WF-T4 number-line difference read lanewise: tuple = +H at 6 of 6 pairs, = -H at 0, other 0; windings of the difference over the star pair {21: 6}; ring read through sister N: difference = H at 6 of 6 pairs; same residue on the half-circle tray at 6 of 6 pairs; pairs where the difference crosses the ring origin (winding over N = -1): 0 of 6
   [Placidus] WF-T4 mutants: 24 of 24 one-unit moves (+1 and -1 on each of the 12 cusps) fail exactly their own pair and no other; mutants caught by some pair: 24 of 24
   [Placidus] WF-T5 ladder: tray reads by level: cusps direct 12; cusp pairs 6 (cusps 1 to 6 read on sister N, cusps 7 to 12 derived by +H); quadrant arcs 2 (cusps 1 and 4 read, arcs 1 to 4 derived); derived equal direct: cusps 12 of 12, arcs 4 of 4; the four arcs close the circle (sum = N): True
   [Regiomontanus] (the same three lines with the same counts)
WF-T6 bodies (baseline (IEEE 754) places admitted as integer arcseconds): 10 bodies, each its own source; place (sign, degree, minute) read by one transduction through sister N each (10 tray reads, 0 pair reads); equal to the integer judge at 10 of 10
   mutants: cusp moves caught by the pair read: 48 of 48 (24 in each system); body moves (10 bodies, +1 unit) caught by a pair read: 0 of 10 (no pair exists for a body)
```

The body places are baseline (IEEE 754) numbers admitted as integer arcseconds; they are labelled so in the held files. The "0 of 10" body mutants is a design statement: the code adds 0 to the count because a body has no pair (the pre-registered PASS condition says the same); it is not a measurement. One thing to flag: the pre-written risk that a wrap at the ring origin would make the lanewise tuples differ did not occur (0 of 6 pairs cross the origin in either system).

### 2.8 WF-D1 (cell 299, "whiteFront: WF-D1 rebuild check against the earlier ledger and the threshold family", and the rerun cell 309, "whiteFront: WF-D1 rerun to completion (the first launch was cut by a wait limit I set)"; module cell 295; `wf_measure.py`, `wf_d1_family.py`, `wf_d1_family_log.txt`, `wf_d1_family.csv`, 88.7 s)

The first launch (cell 299) was cut short by a wait limit I had set inside the cell (TimeoutExpired); the rerun ran to the end and printed the same part A. Verbatim:

```
A. the rebuilt measurement against the earlier ledger white_gradient_follow_out.csv: 7254 of 7254 compared values equal on 78 pages (class pixel counts, white centre x and y at 190/200/210, side letters, halves, thirds, ground sums, 24 row bands, 12 column counts); differing values: 0 {}
   wmn=210: pass 10111111111 | H1 (38, 38) H2 (2, 4) ... 
   wmn=220: pass 00111110101 | H1 (34, 38) H2 (2, 4) H3 (38, 38) H4 (48, 68) H5 (54, 68) H6 falls/rises (46, 32) H7 (24, 24, 28, 28) H8 (54, 78) H11 R|L, L|R (10, 0)
   wsp=20: pass 00011111101 | H1 (36, 38) H2 (2, 4) H3 (36, 38) ...
   ink=60: pass 11111111101 | ...
   x0=16: pass 01111111101 | H1 (36, 38) ... H8 (63, 78) H11 R|L, L|R (128, 10)
   grid=(32, 16): pass 11111111101 | ...
   mid=480: pass 00111111111 | H1 (36, 38) H2 (4, 4) ...
   mid=520: pass 01111111111 | H1 (36, 38) ...
family: 52 points; time 88.7 s
C. stability (STABLE = the pass condition holds at every one of the points of the family):
   H1: fails at 7 of 52 points: [('wmn', '220'), ('wsp', '20'), ('wsp', '35'), ('wsp', '40'), ('x0', '16'), ('mid', '480'), ('mid', '520')]; holds on every point of the axes: ['ink', 'redw', 'redrg', 'blue', 'gsp', 'y0', 'grid', 'cell']
   H2: fails at 5 of 52 points: [('wmn', '210'), ('wmn', '220'), ('wsp', '20'), ('wsp', '25'), ('mid', '480')]; holds on every point of the axes: ['ink', 'redw', 'redrg', 'blue', 'gsp', 'x0', 'y0', 'grid', 'cell']
   H3: fails at 1 of 52 points: [('wsp', '20')]; holds on every point of the axes: ['wmn', 'ink', 'redw', 'redrg', 'blue', 'gsp', 'x0', 'y0', 'grid', 'cell', 'mid']
   H4: STABLE at all 52 points
   H5: STABLE at all 52 points
   H6: STABLE at all 52 points
   H7: STABLE at all 52 points
   H8: fails at 1 of 52 points: [('wmn', '220')]; holds on every point of the axes: ['wsp', 'ink', 'redw', 'redrg', 'blue', 'gsp', 'x0', 'y0', 'grid', 'cell', 'mid']
   H9: STABLE at all 52 points
   H10: fails at 9 of 52 points: [('wmn', '220'), ('wsp', '20'), ('wsp', '25'), ('wsp', '35'), ('wsp', '40'), ('ink', '60'), ('x0', '16'), ('grid', '(32, 16)'), ('grid', '(48, 24)')]; holds on every point of the axes: ['redw', 'redrg', 'blue', 'gsp', 'y0', 'cell', 'mid']
   H11: STABLE at all 52 points
```

Base point (verbatim from the log): `pass 11111111111` with H1 (38, 38), H2 (0, 4), H3 (38, 38), H4 (54, 68), H5 (54, 68), H6 falls/rises (46, 32), H7 (28, 28, 30, 31), H8 (61, 78), H9 (26101, 2802670, 1275636, 45289946), H10 ((4557, 121932, 233416, 6043788), (202, 175510, 44416, 2907350)), H11 (116, 8). The full 52 lines are in the log and the CSV (every value). Changing the red earthy, blue or grey thresholds changed no pass or fail over the ranges tried (a few H7 counts move by 1 to 3); the white threshold, the white spread, the side midline and the left margin of the region are what flip results. H1 shows 36 of 38 (two folds lost) at several points; in WF-D2 the two folds lost on SLUB are the two folds of one page whose white centre sits on the line (WF-D2b). I did not check which page it is at the D1 points.

Claude's choice: STABLE means the pass condition holds at every point of the family; STABLE on an axis means at every point of that axis (undo: the CSV has every value). A STABLE result is stable under thresholds only; it is not a statement about chance (see WF-T7: H6 is stable and at chance level).

### 2.9 WF-D2 (cell 339, "whiteFront: WF-D2 write script and run the SLUB second-imaging gate"; `wf_d2_slub.py`, `wf_d2_slub_log.txt`, 66.9 s; also `wf_d2_slub_pages.csv`, `wf_d2_slub_sources.tsv`)

Second imaging = the SLUB digital collection (Codex Dresdensis Mscr.Dresd.R.310, IIIF manifest `https://iiif.slub-dresden.de/iiif/2/280742827/manifest.json`, 78 canvases, medium derivative 1000 x 2024, Public Domain Mark). **It is the same photograph as the facsimile with a different crop and colour rendering** (seen by eye on page 32, copies in `evidence/`: the same blemishes in both), so the gate tests the transform's dependence on framing and colour rendering, not an independent capture. The SLUB files carry no colour profile; the WDL page JPEGs carry sRGB IEC61966-2.1, which TONE5_v1 does not apply (it reads the decoded RGB); both are read as decoded.

```
0. SLUB files: sha256 recomputed equals the stored list for 78 of 78; sizes [(1000, 2024)]; ICC profiles in the SLUB files: ['none']
   WDL page files (extracted by pdfimages -j; JPEG streams byte-identical to the PDF): ICC profiles {'sRGB IEC61966-2.1 (3144 bytes)': 78}
   control: the histogram count of white at 200 equals the class count of the transform on all 156 page images: True
   control: the facsimile side letters at 200 rebuilt here equal the earlier ledger side_200 on all 78 pages: True
3. GATE at the base thresholds (wmn 200, wsp 30, ink 80, ...; ROI 12-88 % x, 6-94 % y):
   F29-F45 (pdf 32-48, 17 pages): facsimile LRLRLRLRLRLRLRLRL | SLUB LRLRLRLRLRLRLRLRL | identical True | differing pdf pages []
   F61-F74 (pdf 65-78, 14 pages): facsimile RLRLRLRLRLRLRL | SLUB RLRLRLRLRLRLRL | identical True | differing pdf pages []
   F51-F60 (pdf 54-63, 10 pages): facsimile RLRLRLRLRL | SLUB RLRLRLLLRL | identical False | differing pdf pages [60]
   WF-D2 verdict as pre-registered: FAIL (three strings identical: [True, True, False])
   beside: F46-F50 (pdf 49-53) facsimile LLLLL | SLUB LLLLL
   all 78 pages: side letter equal at the base thresholds on 77 of 78
   shift control (SLUB page i against facsimile page i+1; a gate that cannot fail would not tell the difference): F29-F45: 0 of 16; F61-F74: 0 of 13; F51-F60: 1 of 9
4. control of the counting formula against brute force on 4 small cases: True
   facsimile F29-F45: 8 R and 9 L, 16 side changes of 16 folds; arrangements of these letters with at least 16 changes: 1 of 24310
   facsimile F61-F74: 7 R and 7 L, 13 side changes of 13 folds; arrangements of these letters with at least 13 changes: 2 of 3432
   facsimile F51-F60: 5 R and 5 L, 9 side changes of 9 folds; arrangements of these letters with at least 9 changes: 2 of 252
   SLUB F51-F60: 4 R and 6 L, 7 side changes of 9 folds; arrangements of these letters with at least 7 changes: 25 of 210
5. beside the gate (not part of the pre-registered pass condition): same threshold t on both imagings, identical strings of the three runs:
   t=180: [True, True, True]  | pages with equal side letter 78 of 78
   t=190: [True, True, False]  | pages with equal side letter 76 of 78
   t=200: [True, True, False]  | pages with equal side letter 77 of 78
   t=202: [True, True, False]  | pages with equal side letter 75 of 78
   t=210: [True, False, True]  | pages with equal side letter 76 of 78
   t=220: [True, False, False]  | pages with equal side letter 75 of 78
   calibration reading: SLUB at t*=202 against the facsimile at 200:
   F51-F60: facsimile RLRLRLRLRL | SLUB RLRLRLLLRL | identical False | differing pdf pages [60]
   pages with equal side letter, SLUB t*=202 against facsimile 200: 76 of 78
6. H1-H11 at the base point. control: the facsimile result run here equals the base row of the D1 table on all 11 results: True
   H1: facsimile 38/38 pass True | SLUB 36/38 pass False
   H10: facsimile 4557/121932/233416/6043788/202/175510/44416/2907350 pass True | SLUB 1230/601985/76203/12933615/16/474857/12571/6292943 pass False
   pass vectors: facsimile 11111111111 | SLUB 01111111101
7. canvas-index check: SLUB page whose 24 x 12 white per-mille grid is closest (sum of absolute differences) to the facsimile page of the same pdf index: 78 of 78; others (slub canvas, closest facsimile page): []
```

(The calibrated threshold line, the other H lines and the pale-leaf shares are in the log; the calibration t* = 202 gives 133,798 white pixels per million on SLUB against 137,803 on the facsimile at 200.) The same threshold is applied to both imagings in the gate; the calibration is Claude's choice and is reported beside, not instead.

WF-D2b (cell 353, "whiteFront: WF-D2b why the SLUB gate failed at one page and H10 differs"; `wf_d2b_why.py`, `wf_d2b_why_log.txt`, 18.7 s):

```
1. white-centre x, SLUB minus facsimile at 200, per mille of the ROI width, 78 pages: smallest -22, largest 29; median of the absolute differences 9/9 (39th/40th of 78 sorted); pages with absolute difference of 20 or more: 8; 30 or more: 0
   pages where the side letter differs: [60]; of the 14 pages within 29 of the line, 1 differ
   among the 41 pages of the three long runs, pages within 29 of the line: [55, 59, 60, 73]
2. pooled ink pixels (mx < 80) over the 78 interiors: facsimile 1301737 of 48092616 = 27067 per million; SLUB at 80: 764126 of 105577680 = 7237 per million
   calibrated SLUB ink threshold (same pooled ink share as the facsimile at 80): 97; per million 27311 (at 96: 25909, at 98: 28737)
   SLUB at ink 80 (base): pass vector 01111111101 | H1 (36, 38) ...
   SLUB at ink 97 (calibrated): pass vector 01111111111 | H1 (36, 38) H9 91688/8250530/2791754/97327150 H10 18860/601985/497199/12933615/671/474857/100235/6292943
      H10 ink per million px in white-dominant cells / in the other cells: F51-F60 31329 / 38442 (needs white at least 4/5 of the rest); F46-F50 1413 / 15928 (needs white under 1/5 of the rest)
   facsimile at ink 80: ink per million px in white-dominant cells / in the other cells: F51-F60 37373 / 38620; F46-F50 1150 / 15277
```

Reading: the differing page (pdf 60) has its white centre at 502 (facsimile) and 495 (SLUB) per mille against the side line 500, and the largest difference between the imagings is 29, so it is a line case; the other pages within 29 of the line in the long runs (55, 59, 73) kept their letters. H10 fails on SLUB at ink 80 because the SLUB image has about a quarter of the facsimile's ink pixels; with the ink threshold that matches the pooled share (97) it passes, with F51-F60 at 31329 / 38442 (the rule needs 4/5; the margin is small). At t = 180 all three strings are identical and 78 of 78 side letters agree.

### 2.10 WF-D3 (cell 372, "whiteFront: WF-D3 leaf-edge rules on the 41 pages and evidence copies of three source images"; `wf_d3_edges.py`, `wf_d3_edges_log.txt`, `wf_d3_edges.csv`; the first attempt, cell 365 "whiteFront: WF-D3 rim and field split of white at the folds, with evidence crops", crashed; two diagnostic cells, 366 and 367, looked at column profiles and rule variants)

```
1. leaf-edge rules on the 41 pages of the three long runs (a side counts as found when the longest gap run in its 25 % zone is at least 5 columns wide):
   rule A (max < 70, at least 50 % of rows): left edge found 6 of 41, right edge 5 of 41, both 1 of 41; both found by run: F29-F45 0 of 17; F51-F60 0 of 10; F61-F74 1 of 14
   rule B (max < 110, at least 40 % of rows): left edge found 12 of 41, right edge 14 of 41, both 8 of 41; both found by run: F29-F45 6 of 17; F51-F60 1 of 10; F61-F74 1 of 14
   rule C (max < 130, at least 50 % of rows): left edge found 22 of 41, right edge 23 of 41, both 11 of 41; both found by run: F29-F45 8 of 17; F51-F60 1 of 10; F61-F74 2 of 14
   pages with both edges under rule C: [32, 33, 43, 44, 45, 46, 47, 48, 63, 77, 78]
2. WF-D3 status: BLOCKED before the rim / field split. ...
```

By eye (copies in `evidence/`, OBSERVED): the facsimile page pdf 32 has a black gap between its leaf and each neighbour; pdf 56 has no black gap on its left: the fibrous edge strip lies between two painted red bands. So the edge is not a dark gap on all pages. No damage language is used: the measurement is of where the white sits, and the pale field is not called anything but pale. The first version of this script (the full rim / field split, with rule A only) stopped at the split step because edges were found on 1 of 41 pages; I removed that script and its failed log from the folder and replaced it with `wf_d3_edges.py` (the cell's run record keeps the crash).

### 2.11 WF-T7 (cell 384, "whiteFront: WF-T7 chance controls for the headline counts of D1"; `wf_t7_controls.py`, `wf_t7_controls_log.txt`, 4.7 s)

```
control of the counting formula (alternating orderings = 2 x Euler zigzag number) against brute force, n = 2..8: True
   H3 pdf 65-78: 14 pages, centres distinct False; orderings of the 14 pages with every interior page a turning point: 398721962 of 87178291200
   H3 all four runs together (independent orderings): 32253206347356642391 of 804824614453542883200000000 = 1 in 24953321  (observed: every interior page of the four runs is a turning point, 38 of 38)
   H6 falls 46 rises 32 over 78 folds: sign test, outcomes with at least 46 on one side (two-sided, both tails): 42475090728904454833724 of 2^78 = 1 in 7
   H8 top third whiter than bottom third at 61 of 78 pages: sign test, outcomes with at least 61 on one side (two-sided): 171176026718564856 of 2^78 = 1 in 1765617
   H11 bands: 62 folds of the two types (31 R|L); bands at R|L folds 116, at L|R folds 8; in 10000 relabelings of which folds are R|L, the sum of bands at the relabeled R|L folds reaches the observed sum in 1
   claims without a chance model in this run: H4 (per-run side-string counts are in the D2 log), H5, H7, H9, H10
```

Audit by claim: carried: H1 (exact arrangement counts 1 of 24310, 2 of 3432, 2 of 252 in WF-D2's log), H3 (1 in 24,953,321; one run, pdf 65-78, has tied white centres, so its count assumes distinct values: a caveat), H8 (1 in 1,765,617), H11 (1 of 10,000 relabelings), WF-T2 (all orderings), WF-T3 (10,000 relabelings), WF-T4 to T6 (mutants). H6 is not a pattern (1 in 7). Without a chance model in this run: H4 pooled over the 68 folds (54 of 68; the 26 folds of the two other runs have no arrangement count), H5, H7, H9, H10. The exact identities (F1, F6, T1 b) are arithmetic and need none. WF-T7 as written: FAIL (those five are listed). Claude's choice: the sign tests assume each fold or page is equally likely either way; undo: read them as counts only.

## 3. Setup of the contract runs (his instance contract)

Loaded as `ct = types.ModuleType(...); exec(compile(open('/home/claude/skyelabz210/theory-of-the-one/AGENTS.md').read(), 'AGENTS.md', 'exec'), ct.__dict__); M = ct.M`; `run_controls(cfg)` first; every written state its own source (`State.ingest`); no standalone sister trays.

### 3.1 WF-T1 (verbatim from `wf_t1_star_tower_log.txt`)

```
B. setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension lanes (17, 19); sisters (every sister tray takes an arbitrary modulus) and d = gcd(M, a), the lanes each guards:
      sister               34: d = 2, guards [2]
      sister               57: d = 3, guards [3]
      sister              115: d = 5, guards [5]
      sister              203: d = 7, guards [7]
      sister              341: d = 11, guards [11]
      sister              481: d = 13, guards [13]
      sister               36: d = 6, guards [2, 3]
      sister            1,332: d = 6, guards [2, 3]
      sister            1,333: d = 1, guards []
      sister        1,775,556: d = 6, guards [2, 3]
      sister        1,775,557: d = 7, guards [7]
      sister 3,152,600,884,692: d = 42, guards [2, 3, 7]
      sister 3,152,600,884,693: d = 13, guards [13]
   starting offset: none carried; each lock weight w_s = 32 + 36 K_s (K_s from the digits 7, 28, 21, 30, 4, 17, 26 of the earlier run) is written as its own source (State.ingest, source "lock weight w_s", event s)
   declared dependent register: the winding floor(w / P_t) of each lock weight over the tower shell P_t, read at pair t by one subtraction of two transductions (tray P_t and tray A_t), each through one covering sister; no pair is read through two sisters
   controls (run before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "10582/10582", "oracle (transduction, boundary read)": "agree"}
   lock weights: ['284', '37,580', '1,072,544', '55,777,784', '325,656,968', '42,764,158,652', '2,444,284,077,476']
```

K reads run: one per (lock weight, pair) = 28 (7 weights x 4 pairs), each as two transductions through a covering sister (printed: "28 of 28" against the number-line oracle, verification only).

### 3.2 WF-T3 (verbatim from `wf_t3_lock_tables_log.txt`)

```
setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension lanes (17, 19); sisters and d = gcd(M, a), lanes guarded: {34: (2, [2]), 57: (3, [3]), 115: (5, [5]), 203: (7, [7]), 341: (11, [11]), 481: (13, [13]), 23: (1, [])}
   starting offset: none; every written value is its own source (State.ingest, source "p(n)" or "tau(n)", event n); declared dependent register: none (no K read and no transduction run here: every reading is a lane or a sister reading of the state itself)
   controls (before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "10582/10582", "oracle (transduction, boundary read)": "agree"}
p(n): 2000 values ingested, each as its own source, 1.7 s
tau(n): 1999 values ingested, each as its own source, 1.8 s
```

### 3.3 WF-T4 to T6 (verbatim from the held log, aggregate lines only)

```
setup: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken; extension (17, 19); sisters and d = gcd(M, a), lanes guarded: {34: (2, [2]), 57: (3, [3]), 115: (5, [5]), 203: (7, [7]), 341: (11, [11]), 481: (13, [13]), 108000: (30, [2, 3, 5]), 648000: (30, [2, 3, 5]), 1296000: (30, [2, 3, 5])}
   ring: one turn N = 1296000 arcseconds (sister N), half circle H = 648000 (sister H), sign width W = 108000 (sister W); starting offset: none, every written cell is its own source (State.ingest); declared dependent register: the position on the ring, read by transduction through the sister N (the pair read = two such reads and one subtraction); K reads run: K_signed of a lanewise difference state (one subtraction on the star pair (M, M + 1))
   controls (before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
```

(The sisters 108000, 648000 and 1296000 are arbitrary-modulus sister trays with d = 30 guarding lanes 2, 3, 5; no prime power is a lane modulus.)

## 4. Friction as tests (node, claim, test, pass, fail, status)

Items that got in the way. Where the fix is already run, the status is the rerun's printed result and the node is recorded after the fix.

| node | claim | test | pass | fail | status |
|---|---|---|---|---|---|
| WF-X1 | the lock deepens when read on the lock tower's own pairs (shell 36 x 37^(s-1), anchor shell + 1) | K-read at own pair s of the lock weights w_s..w_7 on the contract, compared with floor(w / shell) and the lock digits | pair s reads digit s mod 37 at every weight that carries it | any weight where it does not | PENDING (written now, not run) |
| WF-X2 | F1's `reading()` handles weights divisible by 37 | rerun lifts 1 to 7 with w = 37^v u | all 37 candidates read at every lift; gate True | any assertion or other zero | PASS (recorded after the fix; section 2.1) |
| WF-X3 | F6 gate compares only readable weights | rerun the gate over the 32 readable weights and the 3 lift-2 weights | routes equal; step 21; windings 7, 28 | any difference | PASS (recorded after the fix; section 2.2) |
| WF-X4 | F6 at lifts 3 and up | sigma route at w = 37,580 and 86,864 (dimensions 3,132 and 7,239) | routes equal; step 21 | any difference | BLOCKED (compute; section 6) |
| WF-X5 | T1b's index search covers p = 253,651 | series inversion mod p to index p - 3 | controls pass; index found or none | a control fails | PASS (the first run stopped on an assertion `p > N` from an index range I had set too large; fixed in my copy: N = 2n - 1) |
| WF-X6 | the pixel-by-pixel colour profile (sRGB in the WDL page JPEGs, none in SLUB) does not change the side strings | apply the WDL profile to sRGB and rerun D1's base point and D2's gate | strings equal to those read as decoded | any side letter changes | PENDING (written now, not run) |
| WF-X7 | WF-D2's failing page is a line case, H10's failure is ink rendering | see WF-D2b | both hold | either fails | PASS (section 2.9) |
| WF-X8 | D3 can run once leaf edges are given | an edge table (41 pages x 2 sides, read by eye from the page images) in, the rim / field split and the pre-written decision rule out, plus 10,000 relabelings of the fold types | split runs; rule applied; control printed | any page without both edges | BLOCKED (needs the table or his rule for where a leaf ends) |
| WF-X9 | the OEIS lookup is reproducible | the b-file of A000928 downloaded once (sha256 in section 2.4) | file read, 10,000 terms | any other response | PASS for the b-file (200). One OEIS search query returned HTTP 429 ("IP temporarily blocked"); I did not retry it or use another route (BLOCKED for search) |
| WF-X10 | WF-T6's 0 of 10 body mutants | keep it as a design statement | stated as by construction | reported as a result | PASS (section 2.7) |

## 5. My choices (Claude's choice) and how to undo each

- WF-D1 stable rule: STABLE = holds at every point of the family. Undo: the CSV has every value.
- WF-D2 calibrated white threshold t* = 202 and WF-D2b ink threshold 97 (equal pooled share to the facsimile's). Undo: both are reported beside the gate; the base lines stand alone.
- WF-D3 edge rules B and C (looser than the pre-written rule A). Undo: rule A alone is printed first.
- WF-F1 build of powers from primes and products. Undo: the earlier `low_sum_digits`.
- WF-T1 second reading of "stops growing" (lock depth carried). Undo: use the first, pre-registered, list.
- WF-T2 calibration with random digit sets (seeds 20261226, 20261227). Undo: ignore the two last lines of the log.
- WF-T3 sister tables reduced by the lock prime; literal tables printed beside. Undo: read the literal lines.
- WF-T7 sign tests and the relabeling control for H11 (models written in the docstring of `wf_t7_controls.py` before the run). Undo: read the counts only.
- My readings in section 1 (items 1 to 4) are marked as readings; they are not results of a cell.

## 6. BLOCKED and what unblocks it

1. **WF-X4, F6 at lifts 3 and up (compute).** Lift 3 starts at w = 37,580 (dimension 3,132) and 86,864 (dimension 7,239). The lift-2 run (dimension up to 246) took 14.3 s of which 13.9 s was building tables; the cost of the triangular solve grows with the cube of the dimension, so the two weights are an estimated one to two hours of one core by cube-law extrapolation (order of magnitude, not measured), plus the tangent-number table to index 86,864. Unblocks: a compiled or modular-NTT version of the convolution, or his go-ahead for a run of about that length.
2. **WF-D3 (leaf edges).** Unblocks: a table of the leaf edge x (left and right) for each of the 41 pages read by eye from the page images (`evidence/` shows two such pages), or his rule for where a leaf ends. The split, the frame-line rule and the decision rule are in `PREREG.md`.
3. **OEIS search endpoint** returned HTTP 429 for this machine's address once; not retried. The b-file download worked. Unblocks: his word that the address may be used again; the irregular-prime check for 2,813,413 would then need a larger list than the 10,000 terms read.

## 7. Rule notes (conflicts and slips noticed)

- Pass and fail before the run: WF-D2b, the leaf-edge rules of WF-D3 and the controls of WF-T7 were decided after seeing earlier results; their criteria were in the docstring of each script before its run and were recorded in `PREREG.md` afterwards, labelled as such. That is a weaker record than the rule asks for.
- The T6 pass condition includes a by-construction clause (body mutants 0 of 10); flagged in section 2.7.
- The WDL page JPEGs carry an embedded sRGB profile that TONE5_v1 does not apply; both imagings are read as decoded (WF-X6 is the check).
- The pdfimages extraction keeps the JPEG streams as stored in the PDF; pages that are not JPEG in the PDF come out as raster (`.ppm`) files; the evidence pages used (pdf 32 and pdf 56) are JPEG streams.
- No git command was run. No file outside `whiteFront/` and the scratch folder `/home/claude/agents/whiteFront/` was written. No password, key or token was asked for or written.

## 8. Sources and evidence

- Facsimile: WDL 11621 PDF `service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf`, sha256 `ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b`; page images extracted with `pdfimages -j` (684 x 1350 each); page map in the scratch folder.
- SLUB: the manifest above; the 78 URLs, sha256, size and dimensions are in `wf_d2_slub_sources.tsv`.
- Earlier ledger: `/home/claude/results/white_gradient_follow_out.csv` (read only).
- Evidence copies, byte-identical to their sources (sidecar `.json` beside each: source, sha256, size): `evidence/wdl_pdf032_p-037.jpg` (pdf page 32, sha256 `268a1e0a5c7d075b804bb115083bb89255eba210abecd942aa6a91cd2daaa7f5`), `evidence/wdl_pdf056_p-061.jpg` (pdf page 56), `evidence/slub_032.jpg` (SLUB canvas 32). No crops were made; nothing is drawn on any image.
- Literature used: the irregular-prime list (OEIS A000928 b-file, B. Kellner's data); his Ramanujan paper 18, Table I (the lock tower digits); his contract (AGENTS.md). I did not search for or cite a source for the Kubota-Leopoldt reading of the lock (it is Claude's reading, HYPOTHESIS_ACTIVE, not used in any result).
