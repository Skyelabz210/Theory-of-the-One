# The order 5 and 7 results, run through CRAM (26 Dec 2026)

Asked for on 26 Dec 2026 at 17:47 UTC, his words: "Run them through CRAM". Source of the results: Theory-of-the-One,
branch claude/focused-maxwell-me2fw6, commit 92e32b38dde8b6793ee549b33cbf78b1048a2485
(`evidence/current/remainder-study-2026-12-23/RESULT.md` sections R-1, R-5, R-6, and `order7-split-primes/RESULT.md`).
Coefficient data from the same commit; every data file's SHA-256 matches `data/SHA256SUMS`.
Exact integers throughout (A1). No Garner, no mixed radix, no stored K, no running total on the number line (A2).
Every script here passes the kernel's own static gate (`check_static_compliance`, patched copy of Dec 25).
Nothing was pushed; the push to the branch is listed at the end for his yes.

## 0. The machine used, and what the data is

**Kernel.** The signed copy of the v3.2 contract kernel, `kernel/cram_contract_v3_2_signed.py` (copied into this folder)
(SHA-256 281e05df...753b), the same file as the 25 Dec run and PR 20.

**Tray engine (mine).** `trays.py` holds the kernel's own formulas as one reading array per modulus, so that a whole
4M-coefficient series is ingested once: S6 lanes {2, 3, 5, 7, 11, 13}, the shell reading mod 30,030, the adjacent
star anchor 30,031, extension lanes 17 and 19, and the phase-locked sisters. Gates T05 (lanes against the shell, every
sister locked mod gcd(M, A), every pair of sisters locked mod their gcd), O8 (source and event on every tray), T09 and
T03f on the signed read. K is read only at a read: K_star on 30,031, K_overlap on a sister; transduction as in the kernel.
Every result below was run on the tray engine, and the parity law, the l = 53 cell with its decomposition, and the
1,085 points of the square-locus law were also run per term through the kernel itself, with the same reads.

**Configuration (my choice, his to correct).**
- Coefficient tray: S6 intact; sisters 1166 = 22·53 (phase-locked to lanes 2 and 11, reads K mod 53) and
  46410 = 2730·17 (phase-locked to 2, 3, 5, 7, 13, reads K mod 17); extension 17, 19; adjacent 30,031; signed read.
  Coverage {2, 3, 5, 7, 11, 13}, hooks 2 and 11 on the 1166 sister. Built from his 17 Dec statement on sisters:
  "You phase lock them to 2 and 11 with composite" moduli.
- Index tray (for the index sources N and n, where a locus l | N is read): S6 intact; one sister 22·l for every prime l
  the family needs (36 sisters for the seventh order, about 35 for each fifth order family), plus 46410. Primes 3, 11, 13
  are S6 lanes and are read directly.
- Every coefficient is ingested once, as its own source (source = the series, event = n, Lane 1). A remainder D is formed
  lanewise from two admitted states (the same A / S / M map on every tray, T08) as its own written state and admitted.

**Controls.** Kernel `run_controls` on the coefficient configuration: 30,030 distinct primary tuples; T05, T08b and O8
each fire their own gate; 2,062 of 2,062 T03f mutants rejected; oracle reads at 2, 3, 17, 34, 53, 59, 509 exact.
Tray engine, both trays: T05 incompatible pair, T08b single-tray step, O8 foreign splice on 30,031, T03f off-by-one
defect all reject on 17,143 of 17,143 signed sources each; boundary read and transduction to every readable target
(43 distinct targets on the index tray) equal the source.

**What the data is.** Q:X is the coefficient sequence of (q;q)_infinity · X(q). Checked here from Ramanujan's own
Eulerian forms of the three seventh-order functions (the letter's (i), (ii), (iii), `../mock.py`): (q;q)_infinity times
each, to q^600, equals the repo's G0, G1, G2 on every coefficient.

## 1. The parity law: Q:G_i(n) is odd exactly when N = 28n + c_i is a perfect square

Parity is read as transduce(2), which is lane 2 itself (h_2 = 1). N is ingested as its own source.

| series | coefficients | odd (lane 2) | N square | agree on every n | values at the squares |
|---|---|---|---|---|---|
| G0 (c = 1) | 4,000,001 | 1,512 | 1,512 | yes | -7, -5, -3, -1, 1, 3, 5 |
| G1 (c = -3) | 4,000,001 | 1,512 | 1,512 | yes | -9, -7, -3, -1, 1, 3, 5, 9 |
| G2 (c = 9) | 4,000,001 | 1,512 | 1,512 | yes | -7, -5, -3, -1, 1, 3 |

Kernel, per coefficient (State.ingest, admit, transduce(2), boundary_X on N): 4,000,001 rows per series, 0 refused,
odd 1,512, square 1,512, 0 mismatches, for all three (78 to 83 s each).

**The squares are read on the lanes.** A square has to sit in the square set (the image of the Q operator) of every
lane and of every K-read target. On the coefficient tray (S6, 17, 19 and the targets 17 and 53) that screen keeps 66,780
of the 4,000,001 values of N for G0 (66,742 for G1, 66,741 for G2). On the index tray, with the 36 sisters that read
N mod l for every split prime l < 400 and the targets 59 and 509 off 30,031, the screen keeps exactly 1,512 for each
series, and those 1,512 are the squares. So on that tray the lanes alone pick out the squares in the 4M range; the
isqrt at the boundary read agrees with them on every n.

**Why the law holds (my derivation, from the lattice formula of section 2a).** The lattice points come in pairs
(X, y) and (X, -y) with the same weight, since (-1)^y and (X/7) do not change when y changes sign. Mod 2 every weight
is 1, so Q:G_i(m) is the number of points mod 2, which is the y = 0 point alone: X^2 = N. So the coefficient is odd
exactly when N is a square. The same pairing makes every split-prime remainder even.

## 2. The l = 53 cell and the Z[sqrt 7] lattice formula

### 2a. The lattice formula, every term a written state (`lattice.py`)

Q:Z(m) = (d_Z/7) · sum over X > 7|y|, X^2 - 7y^2 = N = 28m + c_Z of (-1)^y (X/7). Each lattice point (X, y) is
ingested as two sources; N = X^2 - 7y^2 is formed on every tray (Q on X, Q and M by 7 on y, S between them) and
admitted; the weight is read off lane 2 of y and off lane 7 of X through the lane's square set; each weight is
ingested and the weights are summed lanewise, per address m, on every modulus; the summed tray is admitted and set
against the coefficient tray.

| series | lattice points | point states admitted | addresses m | mismatch on any modulus |
|---|---|---|---|---|
| G0 | 2,404,978 | 7,214,934 | 4,000,001 | 0 |
| G1 | 2,404,968 | 7,214,904 | 4,000,001 | 0 |
| G2 | 2,404,940 | 7,214,820 | 4,000,001 | 0 |

Per modulus (2, 3, 5, 7, 11, 13, 30030, 30031, 17, 19, 1166, 46410): 0 mismatches each; the boundary read of every
summed state equals the coefficient.

### 2b. The cell X = G0, Y = G1, s = -1, t = 1, r = 2508 (`cell53.py`)

D(n) = Q:G0(2809n + 2508) + Q:G1(n + 1), N = 28(n + 1) - 3, K = 1,424 terms, D formed lanewise and admitted.

- D read off its own trays equals the record's D on all 1,424 terms. Nonzero at 56 n: value -2 at 27, +2 at 28, -4 at 1.
- First nonzero n = 54 (on the locus); first off the locus n = 153, N = 4,309 = 31·139. Off-locus nonzero: 40.
  The locus 53 | N read by transduce(53) off the 1166 sister: 27 of the 1,424.
- Decomposition, every representation a written state: 2,542 representations X + y sqrt7 of norm 2809N with X > 7|y|
  (7,626 point states admitted). 53 | X and 53 | y read by transduce(53); weights off lane 2 and lane 7.
  - Sum over representations not divisible by 53 equals D, lanewise on every modulus: 1,424 of 1,424, 0 mismatches.
  - Sum over the 53-divisible ones plus Q:G1(n + 1) reads 0: 1,424 of 1,424, 0 mismatches.
  - Non-divisible representations per n (count: number of n): 0: 1,012; 2: 48; 4: 327; 6: 7; 8: 30.
  - Their valuations (v_pi, v_pibar) at pi = 9 + 2 sqrt7: (0,2) 824, (2,0) 824, (0,3) 18, (3,0) 18, (0,4) 1, (4,0) 1.
- Kernel, per term: D 0 mismatches, 56 nonzero; decomposition 0 mismatches; 53-divisible part 0 mismatches.

## 3. The square-locus law at all 36 split primes l < 400 (`mul.py`)

Cells X <- Y with integer r = l^2(1 + d_Y) - d_X, t = 1; points off the locus (read by transduce(l) on the index tray)
where a or b is nonzero and N has no split prime factor but l (selected on the boundary read of N, as the record does).
The cell multiplier m = mu_l P(X, Y) is read lanewise, by unit inversion (the D operator) on lanes 5, 11, 13, 17, 19
wherever a_Y is a unit there; it has to take one value per lane across every point of the cell. Then a - m b is formed
lanewise, admitted and read.

- 108 cells over the 36 primes, 1,085 points (the record's count). In every cell the lanes give one multiplier.
- a - m b reads 0 at every one of the 1,085 points: 0 violations. Kernel, per point: 1,085 points, 0 nonzero.
- The record's mu_l values (h2verify.py, rerun here) are the same at every prime.

### 4. Where mu_l comes from (my derivation; it is checked, not proved)

Let C be the cone X > 7|y| in Z[sqrt 7], w(X + y sqrt7) = (-1)^y (X/7), eps = 8 + 3 sqrt7 (norm 1), and pi a generator
of the prime over l (norm +l or -l). Then, in every one of the 108 cells,

    m = (d_X/7) (d_Y/7) · [ (l/7) + kappa(pi^2) + kappa(pibar^2) ],

where kappa(gamma) is w(eps^k gamma) for the one unit translate eps^k gamma that lies in C, and 0 when none does.
kappa(pibar^2) = kappa(pi^2) at all 36 primes (the cone and w are symmetric under y -> -y), so mu_l = (l/7) + 2 kappa(pi^2).
The weight kappa is read through the tray engine (lane 2 of y, lane 7 of X of the cone translate).

- Prediction against the lanes: 108 of 108 cells equal.
- kappa(pi^2) is nonzero at six primes: 31, 109, 167, 251, 283, 317 (cone translates 32 - 3sqrt7, 116 - 15sqrt7,
  176 - 21sqrt7, 253 + 12sqrt7, 284 - 9sqrt7, 331 + 36sqrt7). Where kappa = (l/7) the multiplier is 3:
  l = 31, 167, 283, 317. Where kappa = -(l/7) it is 1 again: l = 109, 251. Everywhere else kappa = 0 and |mu_l| = 1.
  This answers the record's next test 2 (which primes carry |mu_l| = 3).

Why the formula has this shape (my reading): w is multiplicative on elements prime to 2·7, since (X/7) is the residue
of alpha at sqrt7 and (-1)^y is the character of (Z[sqrt7]/2)^×. A representation of l^2 N with N prime to l is l·beta,
pi^2·beta or pibar^2·beta. The l·beta terms give the closure term (l/7) a_Y(N). When N has no split prime factor its
only totally positive elements of norm N are q·eps^k with q a rational integer, one per orbit, at the centre of C;
then the pi^2 and pibar^2 terms give exactly kappa(pi^2) and kappa(pibar^2) times a_Y(N). When N carries a second split
prime the elements of norm N leave the centre and the shifted cones pi^(-2) C and pibar^(-2) C catch different points,
which is where D lives (section 6).

## 5. R-1, R-5 and the l = 179 (B) lead (`r5.py`)

- R-1 present primes, same function: A 80 cells and G 36 cells read D = 0 on every term (B and C have no same-function
  present cell, as in the record).
- R-5: all 1,401 cells of r4ext12.json (A 408, B 408, C 270, G 315: X, l, locus, best Y, t, s) read here with the
  same n_off on every cell. The loci l | N_Y(n + t), l | n, l | (n + t) were read by transduce(l) on the index tray.
  Longest per family (same as the record): A f1 -> f1 and psi1 -> psi1 at l = 359, 31 of K = 31 (the whole cell);
  B F0 -> F0 at l = 179, 50; C phi1 -> phi1 at l = 251, 6; G G0 -> G1 at l = 53, 153.
- The l = 179 (B) lead, read in full (s = +1 cells):
  - F0 <- F0, t = 1: zero to n = 48, nonzero at 49, 55, 68, 75, 90, 98, 115, values +1, +1, -1, -1, +1, +1, -1
    (7 of 124). With t = 0 the same positions shifted by one, plus n = 0.
  - F1 <- F1, t = 0: zero to n = 20, nonzero 19 of 125, first at 21, 25, 34, 39, 50, 56, 68, 69, values +-1.
  - chi1 <- chi1, t = 0: zero to n = 20, nonzero 4 of 44, at 21, 25, 34, 39, values 3, 3, -3, -3. These are the
    first four F1 positions, with three times the value.
  - The s = -1 cells at 179 are dense (65 to 89 nonzero of 124 or 125).

## 6. The three checks the 26 Dec workflow left open

**(b) The n = 153 onset and the adjacent pairs, from the representations (`onset53.py`).** Before n = 153 every off-locus
n that carries non-53-divisible representations carries them in fours (two conjugate pairs) or eights, with weights
summing to 0, for example n = 2 (N = 81): 484 +- 31 sqrt7 with weight -1 and 491 +- 44 sqrt7 with weight +1.
Over all n: count = 0 mod 4 gives D = 0 at 356 n and D = -4 at one n; count = 2 mod 4 gives D = +-2 at 55 n.
n = 153 (N = 4,309 = 31·139) is the first off-locus n with a single conjugate pair, 3667 +- 438 sqrt7 of type (2,0)
and (0,2), weight -1 each: D = -2.
The seven pairs D(n) = -D(n + 1) at n = 988, 1062, 1100, 1178, 1218, 1300, 1342: in each, the one pair at n moves to the
one pair at n + 1 by the lattice step +-(68 + 74 sqrt7), which adds 2809·28 to the norm, keeps y's parity, and moves
X mod 7 between 1 and 6, so (X/7) changes sign. (At 1342 -> 1343 the second side carries three pairs.)

**(c) Adversarial, every result made to fail where it should (`adversarial.py`).**
- One coefficient moved by +1 (an honest integer, so it is admitted): the parity law flags exactly that n (1,134,016);
  the lattice formula mismatches at exactly that address (1 of 200,001).
- One lane reading moved by +1 (a dishonest state): admit refuses it by T05 at that n and nowhere else.
- The weight cut in half: (X/7) alone mismatches at 25,989 of 200,001 addresses, (-1)^y alone at 26,296.
- The multiplier replaced by -m, m + 2 or m - 2: fails at 1,085 of 1,085 points each.
- The four contract controls on the 36-sister index tray: all reject.

**(a) Broad scan of the l = 53 cell's D against +- Q:Z(an + b), all 17 series, a <= 30, 0 <= b < 2a, lanewise.**
No single shifted series matches D on all 1,424 terms; the best agrees on 1,368 (G1 and G2), and every best agreement
prefix stops at n = 54, D's first nonzero. Read with sections 2b and 4, D is the sum over the shifted cones
pi^(-2) C and pibar^(-2) C, which is an indefinite theta piece of its own, not one of the 17 series.
The scan against binary theta series of other discriminants was not run here.

## 7. Found on the way: the fifth-order families carry the same multiplier law (`fifth_mu.py`)

R-5 tested the order-3 zero-prefix shape on orders 5 and 7. Transposing the seventh-order square-locus selection
instead (off-locus points, N_Y = den(n + t + d_Y) with no prime p != l with (d/p) = 1, d = 10 for A and 5 for B, C),
and reading the multiplier lanewise as in section 3:

- **A (d = 10):** every one of the 34 absent primes l < 400 has a cell where the lanes give one multiplier and
  a - m b reads 0 at every selected point; every (l, X) has such a partner Y (136 of 136). With t = 0: 110 cells with
  m != 0 on 1,217 points, m in {+-1, +-3}; |m| = 3 at l = 43, 67, 89, 227, 241, 283, 347. 52 further cells read m = 0
  (the X side is 0 at every selected point).
- **B (d = 5):** every one of the 34 absent primes has such a cell; 92 of 102 (l, X) have a partner (chi0 at 79, 89,
  101, 131 and F0 at 131, 149, 151, 181, 199, 211 have none yet). With t = 0: 47 cells with m != 0 on 631 points,
  m in {+-1, +-2, +-3}; |m| = 2 at 13 primes (11, 29, 41, 59, 71, 89, 101, 131, 149, 239, 269, 281, 359), |m| = 3 at
  19, 79, 139, 241. At l = 179: chi1 <- chi1 reads m = 1 on its 4 points; F1 <- chi1 reads m = 0 on 8; F0 <- F0 and
  F1 <- F1 carry fewer than 2 selected points in the 4M range, so their multiplier is not read yet.
- **C (d = 5):** 26 of 135 cells hold, at 18 primes, all of them above 139 with few points. With d = 15, 30, 6, 3, 2,
  10, 60 or 120 no cell holds; d = 20 gives the same as 5. C's presence rule carries a second condition (l mod 24 not 7
  or 13), so its selection likely needs a second character; that is the next test for C.

Claude's reading: A and B behave like the seventh order, with the ring changed (Z[sqrt 10] for A, the ring of Q(sqrt 5)
for B). For B the fundamental unit has norm -1, which is a plausible source of the value 2 (two cone translates
of one sign); that is a hypothesis to test with the cone formula of section 4 transposed to Q(sqrt 5).

## 8. What the machine reads, in one place

| result | what the machine reads | agreement |
|---|---|---|
| parity law, 3 series | lane 2 of each coefficient; squares of N off the lanes and sisters | 1,512 / 1,512 each, every n; kernel same |
| lattice formula, 3 series | 7.2M point states summed lanewise per address | 4,000,001 addresses each, 0 mismatches on every modulus |
| l = 53 cell | D formed lanewise, 1,424 terms | 0 mismatches; kernel same |
| l = 53 decomposition | 2,542 representations, 53-divisibility by transduce(53) | 1,424 / 1,424 both parts; kernel same |
| square-locus law | m read lanewise, a - m b read | 108 cells, 1,085 points, 0 violations; kernel same |
| mu_l | cone formula (l/7) + 2 kappa(pi^2) | 108 / 108 cells |
| R-1 | D = 0 at present primes | A 80, G 36 cells, every term |
| R-5 | n_off per cell, loci by transduce(l) | 1,401 / 1,401 cells equal the record |
| fifth order | multiplier law transposed | A 34 / 34 primes, B 34 / 34, C 18 of 45 |

Nothing in the record came out differently through the machine. What came out new: the lanes alone decide the
squares on the 36-sister index tray; the multiplier mu_l is the cone formula; the n = 153 onset is the first unbalanced
conjugate pair; the adjacent pairs are one lattice step; and families A and B carry the square-locus law.

## 9. Next steps

1. C family: find the selection that makes the multiplier law hold (a second character, from C's mod-24 presence rule).
2. B family: transpose the cone formula to Q(sqrt 5) (unit of norm -1) and read whether it predicts the m = +-2 cells;
   the same for A over Z[sqrt 10]; and the ten (l, X) in B with no partner yet.
3. l = 179 (B): a longer range, so that F0 <- F0 and F1 <- F1 get enough selected points to read their multiplier.
4. Why the l = 53 quadruples cancel: the two conjugate pairs in each quadruple come from different ideals of norm N
   (at N = 81: beta = 16 - 5 sqrt7 and 23 + 8 sqrt7); read the cancellation off the ideal classes.
5. The two-split-prime law (record's next test 3): with mu_l now in closed form, test a_X(l^2 N) against
   mu_l, mu_p and the shifted-cone term when N = p·M.
6. The broad scan against binary theta series of other discriminants (part of open check (a)).
7. Push this folder to the branch claude/focused-maxwell-me2fw6, on his yes.

## Files

trays.py (engine), common.py, configs.py; parity.py / parity_out.json, parity_out.txt; lattice.py / lattice_out_4000000.json,
lattice_out_4M.txt; cell53.py / cell53_out.json; mul.py / mul_out.json, mul_out.txt; h2verify_rerun.txt (the record's
script, rerun); r5.py / r5_out_ABCG.json, r5_out.txt; onset53.py / onset53_out.json; adversarial.py / adversarial_out.json;
fifth_mu.py / fifth_mu_out.json (and the C runs with other d).
Reproduce from this folder inside the repo: `python3 -I <script>.py` (the scripts find the repo root four levels up; or set TOT_REPO). The kernel copy is in kernel/.
