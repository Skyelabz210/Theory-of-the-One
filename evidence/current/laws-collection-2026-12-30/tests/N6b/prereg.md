# PREREG N6b: repair of the N6.2c truncated-signature mutant (successor of N6)

Date (UTC): 2026-12-30. Run kind: offline exact-integer batch (not a CRAM run: it loads no S6 lanes or sisters through the contract). Exact integers only; no floats, no random, no numpy.

## 1. Why a new id
The registered preregistration of N6 (prereg_sha256 4f8b50ce04b052fad31622cdf8f0b17ac5f41ddaa1981a338386098bfaa50557, never edited) lists for N6.2c the mutant "a signature truncated to its first 3 compatible pairs (classes merge): count printed and must exceed 1,002,001", and also lists the same count under "RECORDED, not predicted". The registered run printed 1,002,001 for it, so N6.2c reports FAIL on that gate (S/tests/N6/out.txt, the line "MUTANT signature truncated to its first 3 compatible pairs ... FAILED count 1,002,001"). The cause is a wrong expectation of mine: the first three compatible state pairs are W = 0, 1, 2, i.e. x = 0, 1, 2 on Z/77, and the values f(0) = b and f(1) = a + b (mod 11) already fix an affine map mod 11, so the truncation merges no class: it is an EQUIVALENT mutant. This file preregisters the repaired, graded mutant family. The claim of N6.2c itself (1,002,001 = 1,001^2 of 121,242,121 affine map pairs, fraction 1/121) is not re-tested here and is not changed by this file.

## 2. Definitions
Compatible state pairs of Z/77 x Z/143: P_W = (W mod 77, W mod 143) for W in [0, 1001) (the CRT image; N6.2b shows it equals the set of pairs agreeing mod 11). Affine maps f = (a, b) on Z/77 (5,929 maps), g = (a, b) on Z/143 (20,449 maps), f(x) = (a x + b) mod 77, g(y) = (a y + b) mod 143. For a set S of indices W, the S-signature of f is the vector (f(x_W) mod 11) over W in S, and of g the vector (g(y_W) mod 11); count(S) = the number of pairs (f, g) with equal S-signatures = the number of pairs for which f(x_W) = g(y_W) (mod 11) for every W in S, i.e. definition D2 of N6 restricted to the pairs of S. count(S) = sum over signature vectors of c77(sig) * c143(sig).

## 3. Nodes

### N6b.1 (exact grouping): count(S) for graded sets S
Window: S_k = {0, ..., k-1} for k in {1, 2, 3, 4, 11}; S_11 = {0, 11, 22, ..., 990} (the 91 compatible pairs with x = 0 mod 11); the full set S = [0, 1001) as the reference. All 5,929 x 20,449 = 121,242,121 map pairs by exact class grouping, no sampling.
Gates (PASS needs all):
 a. count(full) = 1,002,001 (reference, equal to N6.2c).
 b. count(S_1) > 1,002,001 and count(M_11) > 1,002,001, where M_11 = the multiples of 11 (mutants that must be refused as checkers, shown refused).
 c. count(S_k) = 1,002,001 for k = 2, 3, 4 (equivalent mutants, expected to be admitted, shown equal).
 d. the number of distinct signature vectors on the Z/77 side: 11 for S_1 and for M_11, 121 for S_k with k >= 2 and for the full set (11 is a merged partition, 121 is the partition by induced map).
PREDICTED: count(S_1) = count(M_11) = 11,022,011 = 11 * 539 * 1,859 (539 = 7 * 77 maps of Z/77 per intercept class mod 11, 1,859 = 13 * 143 maps of Z/143); count(S_k) = 1,002,001 for k = 2, 3, 4; signatures 11 / 11 / 121 / 121 / 121 / 121.
Reading: f(0) mod 11 = b mod 11 sees the intercept class only; the pair (0, 1) adds f(1) mod 11 = (a + b) mod 11 and fixes the induced map. The count for S_1 equals the intercept-only agreement count, which is the same number as the slope-only mutant of N6.2c (11,022,011) by symmetry.

### N6b.2 (literal slice): the same sets by literal pair enumeration
Window: f over all 5,929 affine maps of Z/77, g over the 285 distinct maps {(1, b)} union {(c, 0)} of Z/143 (the slice of N6.2c), 1,689,765 pairs, D2 restricted to S, element by element with early exit.
Gates (PASS needs all): literal count over S_1, S_2, S_3 equals the grouping count restricted to the same slice (computed independently by counting for each g the maps f with equal signature).
PREDICTED: S_1: 153,615 (= 285 * 539); S_2: 13,965; S_3: 13,965 (13,965 = 285 * 49 is the value N6.2c printed for the full set).

## 4. What is recorded, not predicted
Nothing beyond the printed counts. No new claim about any source statement is made.

## 5. DAG
N6-D7 (see N6 result.json) is closed by this test: gate "1 pair gives more than 1,002,001, 2 and 3 pairs give 1,002,001". A FAIL here would be reported as what holds, what is not observed in the window, and the next test, never as a refutation.
