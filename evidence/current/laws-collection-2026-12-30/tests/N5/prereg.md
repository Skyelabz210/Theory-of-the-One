# PREREG N5: Phase 5, sister-tray phase locking and satisfaction checks (T05, T32, T04, T08c, T25, T03d, T03f) (written before the run)

Date (UTC): 2026-12-30. Kind: **CRAM run** (the script loads S6 and sisters through the repository's AGENTS.md contract module, unchanged, sha256
8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea, through S/tests/cram_preflight.py). run.py calls `preflight(...)` for every
configuration it uses (A, B, C, D below) BEFORE any data; the preflight prints the setup and runs the four negative controls T05, T08b, O8, T03f,
and stops the run if any fails. venv python with numpy int64 for exact vector sweeps (integers only: no floats, no random module, no Garner / mixed
radix / DynCRT, no Fermat inverse, no stored K / epoch / counter, no `x += step` accumulation; sample points are `x0 + i*step`). At most 2
processes. The Safe Basis S6 is closed: dropping a sister or a lane below is a NEGATIVE CONTROL that shows what a guard does, never a candidate.
Mutants are copies or in-memory variants inside run.py (names start with MUTANT_); the contract file is never edited.

Predictions below are pass/fail nodes, not claims of truth. A node that does not pass is reported as what holds, what is not observed in the
tested window, and the next test; it is never read as a refutation of a law, the program or the basis.

## Configurations (each preflighted)
- A = sisters (260, 365, 584, 819, 242), extension (): the five-sister schedule. State = 6 lanes + shell + adj (30,031) + low (30,029) + 5 sisters = 14 readings.
- B = A + 1332 (the agenda baseline, used for fault localisation). 15 readings.
- C = A + coprime sisters (23, 37) + extension lanes (17, 19): coprime views for T03f and O8.
- D = A + 11^6 = 1,771,561 as a sister (d = 11) + extension lanes (17, 19): carrier of the SD-11 signature {11^6, 13, 17, 19} (13 is a primary lane).
- NEGATIVE-CONTROL configurations (the real Config gate 3 refuses them and run.py shows that; the object is then built by bypassing the constructor,
  only to measure what the missing guard lets through): A without 242 (lane 11 unhooked), A without 819 (lanes 3 and 7 unhooked), lone 242, lone 11,
  lone 121.

## Coverage statement
No sweep is capped silently. Every sweep prints its window and count; if a sweep must be sharded or stopped early, run.py prints the share covered
and the node's status says PASS only for that share (or BLOCKED / NOT_RUN for the rest).

## Windows (x are signed integers; computed as x0 + i*step)
- W0 = every address x in [0, 30,030) (30,030 points, exhaustive).
- W1 = 30,030 points x_i = -450,870,420 + 30,029*i, i = 0..30,029 (last point 450,870,421): the whole first rung, no lift.
- W2 = 30,030 points x_i = -2,000,000,000 + 133,333*i (last 2,003,856,657): passes +-M*A_ADJ = +-901,830,930, lifted pairs included.
- W3 = 0 and +-10^n for n = 9, 12, ..., 57 (35 points): several lifts.
- |W0 u W1 u W2| is counted as 90,090 (concatenation, overlaps counted twice); with W3, 90,125.

## Nodes

### N5.1 Locks (T05, T32). rids U03-fifth-operator:0082, U05-fifth2-offbyone:0053, docs-root-01:0035, docs-root-01:0342, docs-root-01:0344
- N5.1a Locks hold on every written state. Configs A, B on W0, W1, W2, W3 (90,125 states each). Gate PASS: `State.ingest` (which runs admit) admits all;
  an independent re-check from the readings with plain `%` (primary-vs-sister s = r (mod gcd(M, A_i)); pairwise s_i = s_j (mod gcd(A_i, A_j));
  lane-vs-shell; lifted shell vs (M, M+1); and the oracle "every reading equals x mod its own modulus") finds 0 violations. Printed: states, readings per
  state, lock checks per state (A: 5 + 10 sister locks + 6 lane locks = 21; B: 6 + 15 + 6 = 27). Mutant (must fail): +1 on each of the five A sisters at
  every x of W0 (150,150 mutants): the independent re-check flags all 150,150. FAIL if any written state is refused, any violation is found, or a mutant passes.
- N5.1b Fail closed under broken locks. For every sister of A and of B and every wrong value (x + delta) mod a, delta in [1, a-1]:
  (i) contract, delta = +1 and -1, all of W0 u W1 u W2 (A: 900,900 mutants; B: 1,081,080);
  (ii) contract, every delta, on 596 addresses (x = 101*j in W0 and W2 point i = 101*j, j = 0..297) (A: 1,349,940; B: 2,143,216);
  (iii) independent numpy re-implementation of the three checks, every delta, all 90,090 addresses (A: 204,053,850 faults; B: 323,963,640).
  Gate PASS: every fault is refused in (i), (ii), (iii); the first failing sub-gate per fault follows the closed form: per address A: 1,889 at the
  primary lock (s = r mod d), 363 at the pairwise lock, 13 at the defect check (T03f) = 2,265 = sum(a-1); B: 2,999 / 550 / 47 = 3,596 (times the
  number of addresses; A over 90,090 addresses: 170,180,010 / 32,702,670 / 1,171,170); the set of deltas that the locks cannot see for a sister is the
  multiples of L = lcm(d, gcd(a, a_j) over j != i): A: 584 -> {292}; 819 -> {273, 546}; 242 -> {22, 44, ..., 220}; 260 and 365 -> none; B adds 1332
  -> multiples of 36 (36 values) and 819 -> none. The contract and the numpy oracle agree on every shared fault. Negative control that must be admitted:
  the lock-only admission (MUTANT_LockOnly: T03f removed) admits exactly the lock-quiet faults (A: 13 per address, 390,390 on W0) and the full
  contract refuses them at T03f. Mutant for the oracle: a lock with modulus d replaced by gcd(d, 2) must change the category counts.
  Recorded, not predicted: first failing gate names one gate only (a state with two simultaneous breaks is named by the first; the source asks for
  non-masking collection).
- N5.1c Stated T32 / T05 counts: 549,120 locked faults caught, 952,380 unlocked missed, 67,995 inauthentic pairs rejected (T32 / T05), 26,461,631 T05
  checks. Gate PASS only if the experiment is located in the repository or the uploads AND all counts reproduce exactly; FAIL if located and a count
  differs. Predicted status: BLOCKED(experiment not located in the repo or the uploads). run.py scans the tracked files of the replay clone and the
  uploaded texts for the numbers and for T32 and prints every hit; nothing is fitted to the numbers. Recorded: 549,120 + 952,380 = 1,501,500 (matches the
  stated "1.50M checks" of T32), 26,461,631 matches the stated "26.46M" of T05; their factorisations as arithmetic facts only.
- N5.1d Lane-fault detection by lock ("detects lane-p faults iff p | d"; T32 analogue, our own definition). Universe: every address of W0 and every
  single-lane fault of the primary reading (x + t*(M/p)) mod M, t = 1..p-1 (changes lane p only): 35 faults per address, 1,051,050 in all (per lane
  30,030*(p-1)). For each sister alone (260, 365, 584, 819, 242, 1332, 11, 121, 30031, 30029): lock detection equals "p | gcd(M, a)" on every fault,
  caught counts 30,030*sum_{p|d}(p-1): 260: 510,510; 365: 120,120; 584: 30,030; 819: 600,600; 242: 330,330; 1332: 90,090; 11 and 121: 300,300; 30031 and
  30029: 0. Configs: A and B lock-caught 1,051,050, missed 0; NEGATIVE CONTROLS lock-only: A without 242: 750,750 caught / 300,300 missed; A without 819:
  810,810 / 240,240; lone 242: 330,330 / 720,720; lone 11: 300,300 / 750,750 (the stated T30 calibration "A = 11 misses 750,750 of 1,051,050"). The
  full contract admission (with T03f) refuses all 1,051,050 faults in every one of these configurations (the P-1 witness covers what the lock misses);
  MUTANT_DefectOnly (T05 removed) and MUTANT_NoWitness (low reading removed, lock removed) are run on the same faults and their admitted counts are
  recorded, not predicted. Contract-level sweeps: A exhaustive (all 30,030 addresses); B and the negative controls at stride 7 (4,290 addresses; counts
  times 7 must equal the exhaustive predicate counts: X-independence). Failing-sister signature per lane in B equals the agenda's {2: 260, 584, 242, 1332;
  3: 819, 1332; 5: 260, 365; 7: 819; 11: 242; 13: 260, 819} (six distinct); in A lanes 3 and 7 collapse onto {819}. The distinct non-trivial pairwise gcds of
  B equal {2, 4, 5, 9, 13, 73} (the agenda's Test 3B list "mod 4, 9, 13, 5, 2, 73").
- N5.1e Inauthentic pairs (analogue of the 67,995; our own definition). For moduli u, v the pairs (r, s) in Z/u x Z/v with r != s (mod gcd(u, v)) are
  inauthentic; authentic = lcm(u, v). Exhaustive set equality: the pairs realised by x in [0, lcm) equal the pairs that satisfy the lock (0 inauthentic
  admitted, 0 authentic rejected) for the ten sister pairs of A (inauthentic counts 75,920 / 113,880 / 196,560 / 31,460 / 210,240 / 70,664 for the six
  non-coprime pairs) and for (M, a), a in {242, 260, 365, 584, 819} (inauthentic 6,936,930 / 7,747,740 / 8,768,760 / 8,768,760 / 24,504,480). The
  stated example 77 x 143 = 11,011 pairs, 1,001 compatible, 10,010 inauthentic is reproduced. Multi-reading brute force (no constructive solver): on small
  families (4,6,10,12), (6,10,15), (12,18,20), (30,31,4,6,10,12) the tuples that agree pairwise mod the gcds equal the tuples realised by one integer.
  Mutants that must fail: lock modulus d / q (q the least prime of d) admits inauthentic pairs; lock modulus d * q rejects authentic pairs; both counted.
  The stated 67,995 is not reproduced here (see N5.1c).

### N5.2 Lane 2 parity. rids U05-fifth2-offbyone:0057, U03-fifth-operator:0097
Gate PASS: for each even sister (260, 584, 242 in A; 1332 in B) and every x in the joint period lcm(M, a) (60,060; 8,768,760; 330,330; 6,666,660; A total
9,159,150, with 1332 15,825,810) the sister reading mod 2 equals the primary parity x mod 2 (0 disagreements); through State objects the same on W0, W1,
W2 and W3; the parity flip of the primary (x + 15,015 changes lane 2 only; the lanes and the shell are rebuilt from it) is refused at T05 by the contract when
the only sister guarding lane 2 is 260, or 584, or 242 (NEGATIVE-CONTROL configurations (e, 365, 819), e in {260, 584, 242}, built by bypassing the
constructor) and is admitted by MUTANT_LockOnly when no sister guards lane 2 (365, 819) while the full contract still refuses it at T03f; the real Config
gate 3 refuses the sisters (365, 819) naming lanes 2 and 11. Mutant that must fail: the same parity predicate applied to the odd sisters 365 and 819 over their
joint periods (2,192,190; 90,090) fails on a counted number of states (recorded; predicted > 0). `compare_bit` (the residue-native half-period compare
attributed to lane 2): BLOCKED(source not in repo; only NINE65 CODE_TRACE names it), a DAG node, not tested.

### N5.3 Lane 11 sheet index (T04). rids U03-fifth-operator:0021, U05-fifth2-offbyone:0058, U05-fifth2-offbyone:0185, U05-fifth2-offbyone:0027, U04-prime-family:0036, U04-prime-family:0035, U06-briefing-cascade:0061, docs-root-01:0076
Gate PASS: for all 30,030 addresses the formula k = 6*((x mod 11) - (x mod 2730)) mod 11 equals (1) x // 2730, (2) the k in [0, 11) found by search with
(x mod 2730) + 2730*k = x, (3) State.sheet11() of the contract; the inverse s = 2k + r0 (mod 11) holds for all; (r0, k) -> x is a bijection (30,030 distinct
x); 2730 mod 11 = 2, 2*6 mod 11 = 1, pow(2730, -1, 11) = 6 and an own extended-Euclid inverse = 6; on W1 and W2 State.sheet11() equals (x mod M) // 2730
for every point (the index of the shell reading). Mutants that must fail: k' = (r0 - s) mod 11 (the printed Prop 3.2 form "2730 = -1 mod 11"),
(s - r0) mod 11, 6*(r0 - s) mod 11: each disagrees with the truth on exactly 27,300 of 30,030 addresses (right only on the 2,730 addresses with k = 0).
The source slip (2730 = 2 mod 11, not -1) is recorded as FRICTION. If anything disagrees the exact division x // 2730 is the ground truth and the
disagreement is printed.

### N5.4 22-state 2/11 hook tray (T08c). rid U05-fifth2-offbyone:0059
The source states S = b_2 + 2 j_11 (mod 22) without defining b_2 and j_11, and T08c is not in the repo (DAG node). Reading under test: b = x mod 2,
s = x mod 11, j = 6*(s - b) mod 11 (the T04 formula with the lane-2 modulus 2 in place of 2730; 2^-1 = 6 mod 11), S = b + 2j. Gate PASS: (i) x -> (x mod 2,
x mod 11) maps [0, 22) onto Z/2 x Z/11 bijectively (22 distinct pairs) and (b, j) -> b + 2j is a bijection onto [0, 22); (ii) S = x mod 22 for all x of
W0, W1, W2; (iii) the sister-242 reading mod 22 equals S for every x in [0, lcm(M, 242) = 330,330) (0 disagreements; d = gcd(M, 242) = 22; contract
lock on W0); (iv) of the 241 nonzero deltas on sister 242, 231 change the class mod 22 (refused at T05) and 10 (22, 44, ..., 220) keep it (admitted
by the lock, refused at T03f): exhaustive over the joint period for the lock predicate, contract on 298 addresses. Mutants that must fail: S_bad = (b + j)
mod 22 takes 12 values (not a bijection); reading H1 (j = x mod 11, S1 = b + 2*(x mod 11)) is a bijection but not x mod 22 (count of x in [0, 22) with
S1 = x is recorded); reading H2 (j = the 2730 x 11 sheet index) is not a function of x mod 22 (recorded: distinct S values per class), so sister 242 does
not carry it. Which reading the source means is not decided here.

### N5.5 SD-11 (T25). rids U05-fifth2-offbyone:0060, U05-fifth2-offbyone:0061
- N5.5a arithmetic. Gate PASS: 11^6 = 1,771,561; 13*17*19 = 4,199; product 7,438,784,639 = 1,771,561 * 4,199; the four moduli are pairwise coprime;
  gcd(M, product) = 143; lcm(M, product) = 210 * product = 1,562,144,774,190; the SD-11 Sector {0,1,3,4,5,9} equals the set of squares mod 11.
- N5.5b E-X4 machinery. BLOCKED(source not in repo: nnp_arrow_scale.py is not tracked; git grep finds no E-X4 or nnp_arrow).
- N5.5c witnesses (what the four readings can and cannot reject). Gate PASS: for 2,000 seeded points (integer LCG, seed 20261230, x in [-10^12, 10^12]) and
  j in {1, 2, 3, 210, 10^6, -1}: x and x + j*Sigma agree on all four moduli (indistinguishable replay); the control x + j*Sigma + 1 differs on at least one
  modulus in 100% of cases; the M-readings differ iff 210 does not divide j; the readings mod 30,031 and 30,029 differ for every j tested (Sigma is
  coprime to both). For 100,000 seeded pairs with 0 < delta < Sigma the readings differ in 100% (CRT, sampled; full coverage is not claimed). Exhaustive
  scaled analogue {11^2, 13, 17, 19} (period 508,079): the readings are injective on [0, 508,079) (0 collisions) and collide at +508,079; the non-coprime
  mutant {121, 143, 17, 19} (product 5,588,869 but lcm 508,079) has collisions on [0, 5,588,869) (count recorded; predicted 5,080,790 = product - lcm).
  Contract (config D): preflight and the four controls pass; (x, x + 210*Sigma) are each admitted
  (each state is authentic); a splice of the 11^6 / 17 / 19 readings of event 0 into the state of event 1 is refused at O8; the same splice with a forged
  equal event tag is admitted (the signature readings are identical, so the readings alone cannot see the replay; recorded, not a failure).
  So the statement "rejects wrap-around replays" is tested only as: separation for |delta| < Sigma (what holds) and none at multiples of Sigma.

### N5.6 Defect equation (T03d, T03f). rids U03-fifth-operator:0087, U05-fifth2-offbyone:0062, U05-fifth2-offbyone:0063, U05-fifth2-offbyone:0064, docs-root-01:0066, docs-root-01:0067, docs-root-01:0084
- N5.6a D_a = (r_a - s - A*kappa) mod a = 0 inside [0, M*A_ADJ), A = 30,031, kappa = (g - s) mod M (unsigned). Exhaustive over all 901,830,930 x of
  [0, M*A_ADJ), two processes: (g - s) mod M = floor(x/A) for every x, and D = 0 for the views a in {30,029, 23, 37, 584}. Contract: D = 0 for config C on
  W0, W1, W2, W3 (admission passes; independent D recomputed from the readings by plain arithmetic: 0 nonzero). Mutants that must fail: kappa with the
  sign flipped ((s - g) mod M) gives nonzero D (counted); +-1 on any reading gives nonzero D in 100% (counted). Outside [0, M*A_ADJ): D without E equals
  M*A*E mod a with E = floor(x/(M*A)) (closed form = direct, every sample point); with E, D = 0 at every sample point.
- N5.6b +-1 mutants flagged. Config C on W0 u W1 u W2 u W3 (90,125 x): +-1 on each of 23, 37 (sisters), 17, 19 (extension lanes), 30,031 (adj), 30,029 (low):
  1,081,500 mutants, refused in 100% (the locks cannot see a d = 1 reading, so the refusal is at T03f; the one exception predicted from the code is the
  adj reading of a lifted state, which the lifted-pair lock refuses earlier at T05: the first failing gate is printed per reading and window);
  foreign-source splices of the same readings (30,030 x 6 on W0) refused at O8. Preflight's own T03f count is printed beside.
- N5.6c Lift before M*A_ADJ. Bisection through `State.ingest` finds the first lifted x: positive 15,015*M = 450,900,450, negative -15,014*M - 1 =
  -450,870,421, both strictly inside (-M*A_ADJ, M*A_ADJ). At x = +-(M*A_ADJ - 1), +-M*A_ADJ, +-(M*A_ADJ + 1) and at the lift thresholds and their
  neighbours (threshold - 1, threshold, threshold + 1 on each side): every point is admitted and boundary_X() = x; the active pair is (30,030, 30,031)
  strictly below a threshold and (901,830,930, 901,830,931) with the P - 1 witness at and beyond it (so at every +-M*A_ADJ point); step_add(v) from each
  of these points lands on the same common readings (lanes, shell, adj, low, sisters) and the same boundary_X as ingest(x + v) for
  v in {+1, +2, +30,030, -1, -2, -30,030} (a lifted pair stays lifted, so the presence of the star may differ and is printed). Mutant that must fail:
  MUTANT_NoLift (a second copy of the contract with the lift test forced True) refuses or misreads authentic points beyond the base window: the number
  of W2 points it fails is recorded (predicted > 0) and the first misread x is printed.
- N5.6d Stated numbers. T03f toy (M, A) = (30, 31), views {4, 6, 10, 12}: 930 states x (3 + 5 + 9 + 11) = 26,040 inauthentic (x, a, wrong value) triples, all
  refused (26,040 of 26,040; the stated "26,040 of 26,040"), 0 of the 3,720 authentic checks flagged. T03d analogue (our own 12 moduli 260, 365, 584, 819,
  242, 1332, 23, 37, 17, 19, 30,029, 1,771,561; the source's 12 moduli and its 3,576-of-6,000 sample are not given): 2,000 states x 12 moduli = 24,000
  checks inside [0, M*A_ADJ) all D = 0; 6,000 states outside: nonzero without E counted and equal to the closed form, 0 of 6,000 with E. The stated
  3,576 of 6,000 is not reproduced (sample not given; DAG node).

## Recorded, not predicted
Grep hits for the stated numbers; first-hit attribution; masking observation; counts under MUTANT_DefectOnly and MUTANT_NoWitness; H1 / H2 numbers of
N5.4; the odd-sister parity failure counts; the no-E nonzero count of N5.6d; the first misread x of MUTANT_NoLift; run time.

## Kill criteria
Any exhaustive comparison with a nonzero disagreement, any mutant that is not refused or flagged as stated, any control that does not fail when it must,
or any arithmetic identity that does not hold marks that node FAIL with the first failing instance printed. rc 0 if no node FAILs, rc 1 otherwise.
