# PREREG P2: Ramanujan congruences p(5n+4), p(7n+5), p(11n+6) and the completeness of S_R = {5,7,11} in the tested window (written before run.py exists)

Date (UTC): 2026-12-30. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: the script loads no S6 lanes and no sisters through
the contract module, so there is no cram_preflight; every output block says so. Exact integers and Fractions only: no floats, no `/` on ints, no random module,
no numpy, no python-flint, no mpmath, no Garner / mixed radix, no Fermat inverse (the only inverses are `pow(24, -1, m)`, extended Euclid, cross-checked by brute
force). Helpers: S/tests/nt.py (primes_upto, jacobi, kronecker, fisher_two_sided, frac_str, decimal_str; decimal_str is integer arithmetic, display only).
One process. Python 3.13, `python3 -I`.

Sources read in full before this file: TESTSPEC.md; the brief S/work/briefs/P2.md; the skill text SKILL_prime_family_spacetime.md (sections "Why 13 was excluded",
"Ramanujan Status", "Mod-4 Residue Class", checklist); Prime_family_forced (uploads_txt/e64003ed, all 641 lines; sections 2.1, 2.2, 2.4, 3.1, 8.1, 13, 14);
the corrected contract (skill text) and the reference module (sha256 8d52b69b..., identical to the repository AGENTS.md; not loaded here); the helpers nt.py,
prereg.py, cram_preflight.py, check_result.py; for comparison numbers only (read only, git grep): the repository audit
docs/reviews/2026-12-22-compendium-audit.md (line 28: partition numbers m <= 300,000, "Ramanujan's three congruences hold at all 60,000, 42,857 and 27,273 indices";
line 15 and 137: l = 13 at delta = 6: 21 of 200, best shift 13 of 100; l = 23 and 73: 0 of 20), evidence/current/compendium-audit/groupA.txt (A08a to A08k) and
tools/check_compendium_claims.py (A08, the exact definitions of those windows), evidence/current/open-nodes-2026-12-26/casebook-open-nodes/REPORT.md (lines 11 and 44:
class-0 rows of p mod l at 30,000,000 entries), and the register records U03-fifth-operator:0017, :0019, U04-prime-family:0015, :0016, :0020, :0021, :0026, :0027,
:0033, :0118, U05-fifth2-offbyone:0017, :0019, :0025, :0026, :0031, :0094, U06-briefing-cascade:0004, :0035, :0040. Literature is cited only as a pointer
(Kiming-Olsson, Arch. Math. 59 (1992): necessity of 24 delta = 1 (mod l); Ahlgren-Boylan, Invent. Math. 153 (2003): completeness of {5,7,11} among primes l >= 5;
Watson 1938 and Atkin for the prime powers). I have not read those papers and I do not claim their statements; nothing below depends on them.

## 1. Window, definitions, guard

- Target window N = 1,100,006 = 11 * 100,000 + 6 = 121 * 9,090 + 116. It is the smallest window that contains n = 0..100,000 of all three classes (5,4), (7,5),
  (11,6) (so "n up to 10^5" of U04-prime-family:0021 is covered under either reading of "n") and it ends exactly on the last index of the class (121, 116).
- T[n] = p(n), n = 0..N_eff, exact Python integers, Euler's pentagonal recurrence p(n) = sum_k (-1)^(k+1) [p(n - k(3k-1)/2) + p(n - k(3k+1)/2)].
- Time guard (printed loudly if it fires, never silent): the table build checks the clock every 5,000 values of n; if 900 s have elapsed it stops, and
  N_eff = the last index computed. Then every node that needs N_eff >= its stated requirement prints NOT_RUN(window reduced to N_eff = ..., share = ...) and
  is reported NOT_RUN; all other nodes run on N_eff. Expected: N_eff = N (the same recurrence took 337 s at N = 1,000,000 in a timing probe made before this file;
  that probe printed only a time and p(10^6)'s digit count 1,108, and no claim of this test was looked at).
- Class: for a prime l and delta in [0, l): C(l, delta) = {m <= N_eff : m = delta (mod l)}. count c = (N_eff - delta) // l + 1; hits h = #{m in C : T[m] = 0 (mod l)};
  rate r = Fraction(h, c); relative rate rho = l * r (1 = the chance value 1/l); z2 = (l h - c)^2 / (c (l - 1)) exact (the squared binomial z-score against 1/l).
  "Ramanujan in the window" means r = 1 exactly (every n in the window).
- Primes l <= 101: 26 primes, 1,161 classes (sum of the primes <= 101 = 1,161; checked against nt.primes_upto).
- The rule delta: for l >= 5, delta_rule(l) = the unique delta in [0, l) with 24 delta = 1 (mod l) ("24 delta = 1" of the brief; the skill's and register's "Ono condition").

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P2.1 The exact table and its oracles (brief P2.1)
- **P2.1a** Gate (PASS needs all): len(T) = N_eff + 1; T[0..10] = [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42]; T[100] = 190,569,292 (brief; repository oeis_compare_log). Printed, not gated
  (the repository's own scan also reports these ungated): p(200) = 3,972,999,029,388, p(300) = 9,253,082,936,723,602, p(1000) = 24,061,467,864,032,622,473,692,149,727,991 with match flags;
  digits and bit length of p(N_eff); sha256 of the text stream "n p(n)\n" for n = 0..N_eff (a fingerprint for later replays). Predicted PASS.
- **P2.1b** Second method, exact: partitions into parts (dp[s] += dp[s - part], parts 1..300) for every n <= 300, equal to T on 301 of 301 values. Predicted PASS.
- **P2.1c** Third method, exact: Euler's identity n p(n) = sum_{k=1}^{n} sigma(k) p(n - k) (sigma from an exact sieve), equality (not division) at every n in [1, 3000] and at the 33 points
  j * (N_eff // 32) (j = 1..32) and N_eff. An error at any index below n changes the right side by sigma >= 1 times the error, so passing at the last point certifies the whole prefix
  against a second identity that does not use pentagonal numbers. The sieve for sigma is itself checked first (gate): sigma(n) equals the brute-force divisor sum for every n <= 5,000, and sigma(p) = p + 1 for every prime p <= 5,000 and for the
  largest prime <= N_eff. Predicted PASS (all equal).
- **P2.1d** Sanity: T[n+1] >= T[n] for all n, strictly for n >= 1; T[n] >= 1. Predicted PASS.
- **P2.1e** Mutants that must be caught (the oracle can fail): (i) all signs plus, (ii) only the k(3k-1)/2 family, (iii) alternating every term instead of every pair, (iv) p(0) = 2; each built for n <= 300 and
  compared with the dp table; the first disagreeing n is printed; gate: all four disagree at some n <= 300. (v) Single-entry corruption: patch T in place, T[m0] += 1 with m0 = N_eff // 2 + 4 (restored afterwards; no second copy of the table), then run the same check code of P2.1c at n = N_eff;
  it must fail (the two sides differ by sigma(N_eff - m0)); gate: it fails and the restored table passes again. Predicted: all five caught.

### P2.2 Rates for every prime l <= 101 and every delta, and the S_R classification (brief P2.2)
- **P2.2a** Instrument oracle (precondition): the class statistics (count, hits, first failing n) by the slice method used for the big run equal, for all 1,161 classes, a direct double loop (for m in range, m % l == delta, T[m] % l == 0)
  on the window m <= 20,000; and the instrument reproduces the repository's A08 figures of P2.2e and P2.2g exactly. Predicted PASS.
- **P2.2b** Headline gate: over all 1,161 classes of the window N_eff, the set {(l, delta) : r = 1} equals {(5,4), (7,5), (11,6)} exactly. Predicted PASS. Kill: any other class with r = 1, or any of the three with r < 1, is reported
  with its class and first failing n. Printed: the full table of 1,161 classes (l, delta, count, hits, rate as a fraction, decimal to 6 places, first failing n).
- **P2.2c** The three classes: (i) count in the window = (N_eff - delta) // l + 1 for each (predicted at N_eff = N: 220,001, 157,144, 100,001) and hits = count; (ii) the sub-window m <= 300,000 of the repository's scan:
  counts 60,000, 42,857, 27,273 each with hits = count; (iii) the first 100,001 values of each class (n = 0..100,000, needs N_eff >= 1,100,006): hits = 100,001 each. Predicted PASS (i, ii, iii).
- **P2.2d** First failing index for every class outside the three (1,158 classes): each has a failing n inside the window (gate). Recorded: n_f = first failing n (progression index) and m_f = l n_f + delta: the maximum over l > 11 and over l <= 11
  with the class that attains it, the number of classes failing at n = 0, 1, 2, >= 3. This is the "kill window": the smallest window that excludes every class with l <= 101 other than the three.
- **P2.2e** The repository's figures for l = 13, reproduced exactly from this table: (i) class (13, 6), n = 0..199 (200 values): 21 hits (the "21/200 = 10.5%" of A08c); (ii) hits of each delta in [0, 13) over n = 0..99 equal
  {0: 2, 1: 7, 2: 6, 3: 8, 4: 3, 5: 8, 6: 13, 7: 5, 8: 10, 9: 5, 10: 9, 11: 10, 12: 10} and the best shift is delta = 6 with 13 of 100 (A08d); (iii) T[6] = 11 and 11 is not 0 mod 13 (U04-prime-family:0027). Predicted PASS.
  FRICTION to be recorded if (i) and (ii) hold: the skill's "best delta gives 10.5%" is the rate of the class delta = 6 over its first 200 values, and "best shift" is 13% over 100 values; the skill gives no window.
- **P2.2f** Window dependence of the "10.5%": gate PASS iff the best-delta rate for l = 13 over the full window N_eff lies in [209/2000, 211/2000) (it rounds to 10.5%). Predicted FAIL (the figure is a small-window value: the rate of a class
  of 84,616 values has standard deviation near 0.1 percentage point, and 10.5% is far above 1/13 = 7.69%). Recorded: for the windows "first v values of each class", v = 100, 200, 500, 1,000, 2,000, 5,000, 10,000, 20,000, 50,000, full: the best delta set,
  the best rate as an exact fraction, the rate of delta = 6; and the comparison with the repository's stored-table figures of the open-nodes casebook REPORT.md (30,000,000 entries; class-0 rows with p mod l nonzero: l = 13 2,109,831 of 2,307,692;
  l = 17 1,656,835 of 1,764,706; l = 19 1,490,135 of 1,578,948; l = 23 1,239,197 of 1,304,348; l = 29 398,523 of 413,793; l = 31 374,345 of 387,097; l = 5, 7, 11: 0 of 6,000,000, 4,285,714, 2,727,273):
  their zero fractions (exact) next to this window's rate of the class (l, delta_rule(l)) and both rho values (reported, not gated). Reading caveat: the counts 6,000,000 / 4,285,714 / 2,727,273 / 2,307,692 equal 30,000,000 // l, so I read "class 0" there as one residue class
  mod l of density 1/l and I assume it is the class (l, delta_rule(l)); the text I read does not say which residue. The windows overlap (1,100,006 is inside 30,000,000), so the two figures are not independent samples.
- **P2.2g** "23 and 73 give 0%", reproduced at its window: the classes (23, 1) and (73, 70) over n = 0..19 (20 values each, A08e) have 0 hits each. Predicted PASS. Recorded: the best delta over n = 0..19 for l = 23 and 73
  (the "0%" is the rate-class delta, not the best delta, if the best delta has hits).
- **P2.2h** Window dependence of the "0%": gate PASS iff both full-window rates of (23, 1) and (73, 70) are exactly 0. Predicted FAIL (classes of 47,827 resp. 15,068 values at chance 1/23 resp. 1/73 have hits). Recorded: both rates, hits, counts.
- **P2.2i** The maximum non-1 rate over l > 11 and its distribution (the "what is not observed" statement; NOT a proof of completeness). Gate: the maximum over the 1,133 classes with 13 <= l <= 101 is below 1/2. Predicted PASS. Recorded, not predicted:
  the maximum with its (l, delta); per l: min rate, max rate and its delta, the all-m zero fraction of p(m) mod l and its rho; the histogram of rho over the 1,133 classes in the bins [0,1/2), [1/2,3/4), [3/4,1), [1,5/4), [5/4,3/2), [3/2,2), [2,inf);
  the ten largest z2 and the number of classes with z2 > 9, > 16, > 25 (|z| > 3, 4, 5), with the class of each.
- **P2.2j** Mutants of the classifier, each must fail to look Ramanujan: (i) the six shifted classes p(l n + delta + s), s = +1, -1, for (5,4), (7,5), (11,6) (literal m = l n + delta + s <= N_eff, n >= 0): all six rates < 1;
  (ii) the three classes tested modulo l + 1 instead of l: all three rates < 1; (iii) single-entry corruption: for each of the three classes add 1 to T[m] (in place, restored afterwards) at the first member m >= 500,000 of that class that lies in neither of the other two classes, and reclassify l in {5, 7, 11}:
  exactly that class leaves the rate-1 set and the other two stay; (iv) the table T + 1 (every entry plus one): no class with r = 1 for l in S6. Predicted: all caught.
- **P2.2k** Extension of the primes (beyond the brief): for every prime l in (101, 10,000] (about 1,200 primes) and every delta in [0, l) find a failing index n with l n + delta <= N_eff by the first-failure search (a class is excluded by one failing n).
  Gate: no class survives (0 survivors); positive control: the identical search on l = 5, 7, 11 returns exactly the survivors (5,4), (7,5), (11,6) with the printed number of values checked. Recorded: the number of classes searched, the histogram of the first failing n,
  the maximum first failing n with its class. This extends the range of l for the finite statement "no first-order class other than the three has rate 1" from l <= 101 to l <= 10,000 (window m <= N_eff); it says nothing for l > 10,000.

### P2.3 The lane table (brief P2.3)
- **P2.3a** Gate: the primes of S6 that have a class with r = 1 are exactly {5, 7, 11}; lanes 2, 3, 13 have none; the three further primes 17, 19, 23 named in the brief have none. Printed table over S6 and 17, 19, 23: lane, l, rule delta (24 delta = 1; none for 2 and 3),
  best delta (all ties) and its exact rate, the rate of every delta for l = 2 and l = 3, the rate at the rule delta, status ("Ramanujan class in window" or "none"). Predicted PASS.
- **P2.3b** Tiers and pairs, computed from the statuses of P2.3a (not from the sources): gate: the measurement tier {5,7,11} equals the Ramanujan lanes; the fabric tier {2,3} and the boundary tier {13} contain none; the transport core {3,7,11,13} contains
  exactly {7, 11}; the parking lanes {2, 5} exactly {5}. Pair statuses printed: twin (5,7) both, cousin (7,11) both, twin (11,13) exactly 11, twin (3,5) exactly 5 (the uniqueness claims over all primes are P4.4, not tested here). Predicted PASS.

### P2.4 Mod-4 class and Kronecker facts (brief P2.4)
- **P2.4a** Gate: for l in {5, 7, 11, 13} the computed (l mod 4, is -1 a quadratic residue) equals the skill's table {5: (1, yes), 7: (3, no), 11: (3, no), 13: (1, yes)}; for every odd prime l <= 101 the three computations (nt.jacobi(-1, l), brute force "some x with x^2 = -1 mod l",
  and (-1)^((l-1)/2)) agree and give +1 exactly for l = 1 (mod 4). l = 2 (-1 is 1 mod 2, Kronecker (-1/2) = 1, 2 mod 4 = 2) is printed as degenerate. Predicted PASS.
- **P2.4b** The relation as observed over the primes 5 <= l <= 101 (24 primes, 12 in each class mod 4): the 2 x 2 table [[Ramanujan and 3 mod 4, Ramanujan and 1 mod 4], [not Ramanujan and 3 mod 4, not Ramanujan and 1 mod 4]], with the exact two-sided Fisher p-value
  (nt.fisher_two_sided). Gate: the table equals [[2, 1], [10, 11]] (the Ramanujan primes are 5 | 1 mod 4 and 7, 11 | 3 mod 4). Predicted PASS; p = 1 (the observed table is the most probable one). With three positives the test has almost no power: it can not
  detect an association; it can only fail to find one.
- **P2.4c** The "pattern" is not a rule: gate PASS iff there is a Ramanujan prime with l = 1 (mod 4) (5) and a non-Ramanujan prime with l = 3 (mod 4) (the smallest is 3, the smallest above 11 is 19). Printed: the primes l <= 101 with l = 3 (mod 4) that are not Ramanujan (expected 3, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83),
  and those with l = 1 (mod 4) that are not Ramanujan (expected 13, 17, 29, 37, 41, 53, 61, 73, 89, 97, 101). Predicted PASS (both lists as written).
- **P2.4d** The Kronecker link, computed: the identity (1 - 24 delta | l) = (-1 | l) (24 delta - 1 | l) for every odd prime 5 <= l <= 101 and every delta (gate; the two conventions for the quadratic class of delta differ exactly by the mod-4 character). Recorded, not predicted: for each such l
  the rate and rho of the class e = 0 (delta = delta_rule, one class), and the pooled rate and rho of the (l-1)/2 classes with (24 delta - 1 | l) = +1 and of those with -1; the lists of rho(+1) and rho(-1) for l = 1 (mod 4) and l = 3 (mod 4) side by side.
- **P2.4e** Mutant rule "(-1 | l) = +1 iff l = 3 (mod 4)": must disagree with the computed table at some l (gate; predicted at l = 5).

### P2.5 Prime-power forms (brief P2.5; information only, never a requirement)
- **P2.5a** Gate: p(25 n + 24) = 0 mod 25, p(49 n + 47) = 0 mod 49, p(121 n + 116) = 0 mod 121 for every n in the window (counts at N: 44,000; 22,449; 9,091 values). Predicted PASS (Watson's theorem as the brief states it). Basis COMPUTED, window only.
- **P2.5b** The tower of register record U06-briefing-cascade:0040 for l in {5, 7, 11}, a = 1..4, with delta_a = 24^-1 mod l^a (pow(24, -1, l^a)): for each the count, the minimum l-adic valuation of p over the class, and the rate of "= 0 mod l^e" for e = a (the printed form) and e = a for l = 5, 11 and
  floor(a/2) + 1 for l = 7 (the form the register's own friction note gives as Watson's modulus). Gate: with the Watson exponent every one of the 12 classes has rate 1. Predicted PASS.
- **P2.5c** The printed form (modulus l^a) for all 12 classes: gate PASS iff all 12 have rate 1. Predicted FAIL at (7, 3) and (7, 4) (the register's note: p(243) has 7-adic valuation 2), PASS elsewhere: reported as which of the 12 hold, with the minimum valuations. FRICTION replicated, not new.
- **P2.5d** Mutants: the shifted classes delta_2 +- 1 for 25, 49, 121 and the modulus l^3 for the three a = 2 classes (p(25n+24) mod 125, p(49n+47) mod 343, p(121n+116) mod 1331): all must have rate < 1.

### P2.6 The rule 24 delta = 1 (mod l) (brief P2.6)
- **P2.6a** Exact identities (gate): 24*4 = 96 = 1 mod 5; 24*5 = 120 = 1 mod 7; 24*6 = 144 = 1 mod 11 and mod 13 (144 = 143 + 1 = 11*13 + 1); delta_rule(l) from pow(24, -1, l) equals the brute-force search for every prime 5 <= l <= 101; 24 has no inverse mod 2, 3.
- **P2.6b** Necessity in the window (gate): every class with r = 1 (l >= 5, from P2.2b) has 24 delta = 1 mod l. Predicted PASS (it holds because only the three exist). The statement about all n is the literature's (Kiming-Olsson pointer), not tested.
- **P2.6c** Sufficiency fails in the window (gate): for every prime 13 <= l <= 101 the class delta_rule(l) has r < 1. Predicted PASS (13 at n = 0: T[6] = 11).
- **P2.6d** Table (gate: complete): for every prime l <= 101 (l >= 5 has a rule delta): l, delta_rule, rate of that class, rank of its rate among the l classes (1 + number of classes with strictly larger rate), whether it is the unique best delta, whether it is among the best. Recorded, not predicted.
- **P2.6e** For l = 13: gate PASS iff the set of best deltas over the full window is {6} (the rule delta is the unique best delta). Not predicted (the repository's A08d has delta = 6 best at n < 100; the casebook's 30,000,000-entry figure suggests the class is above chance, but nothing here is assumed).
- **P2.6f** Mutants of the rule: delta' = -24^-1 mod l and delta' = 12^-1 mod l for l = 5, 7, 11 (classes (5,1), (7,2), (11,5) and (5,3), (7,3), (11,1)): all six rates < 1 (gate).

### P2.7 The composite package 385 = 5 * 7 * 11 (beyond the brief; register U04-prime-family:0033 "PROVED by CRT", U05-fifth2-offbyone:0031; 385 divides M with M / 385 = 78 = 2 * 3 * 13)
- **P2.7a** Gate: the CRT offsets Delta in [0, M) with Delta = 4 (5), 5 (7), 6 (11) over the factors of M in {35, 55, 77, 385} are 19, 39, 61, 369 (brute-force search); p(M n + Delta) = 0 mod M for every n in the window (counts printed). Predicted PASS.
- **P2.7b** Mutants (gate: all < 1): Delta +- 1 for M = 385; the modulus 5,005 = 385 * 13 for the class (385, 369).
- **P2.7c** The failure of the 13-composites is carried by lane 13 (recorded + gate): for the classes (65, 19), (65, 24), (91, 19): the hits of p = 0 mod 65 (resp. 91) equal the hits of p = 0 mod 13 over the same class exactly (the other factor is Ramanujan: 24 = 4 mod 5, 19 = 5 mod 7), and all three have rate < 1. The repository's A08i prints 8/50 for (65, 24) and (91, 19): reproduced over n = 0..49 and compared.

### P2.8 Cusp-form dimension next to the classification (beyond the brief; register U04-prime-family:0020, :0118, U03-fifth-operator:0017; the dimensions themselves are P3)
- **P2.8a** Gate: among primes 5 <= l <= 101 the set {l : dim S_{l-1}(SL2(Z)) = 0} equals {l : some class has r = 1} = {5, 7, 11} (an observed equality of two finite sets, not a mechanism). Recorded: for l = 2, 3 (weights 1, 2, outside the theory's l >= 5) dim S = 0 and no class has r = 1: the equivalence is not claimed there.
- **P2.8b** Oracle: dim S_k by the closed formula (k even >= 4: floor(k/12) - 1 if k = 2 mod 12 else floor(k/12); k odd or k = 2: 0) equals max(0, #{(a, b) : 4a + 6b = k} - 1) (monomials E4^a E6^b) for every k <= 100 (gate).
- **P2.8c** Mutant formula "floor(k/12)" for all k >= 4 disagrees with the oracle at some k (gate).

## 3. What is recorded and not predicted
Every rate other than the three and the pooled/class statistics of P2.2i, P2.4d, P2.6d, P2.6e; the best deltas; the first-failure statistics; the 30,000,000-entry comparison of P2.2f; the pair statuses are computed from them.
The run prints each number it records. No recorded number is turned into a claim.

## 4. Mutants that must fail (summary): P2.1e (five), P2.2a (the oracle against the repository's figures), P2.2j (six + three + three + six), P2.2k positive control, P2.4e, P2.5d, P2.6f, P2.7b, P2.8c.
Each prints the number of mutants and the number caught; a mutant that is not caught turns its node into FAIL.

## 5. Hedges as testing DAG nodes (filled in result.json): D1 completeness for l > 10,000 and for all n (pending; next: P3 theory side, literature pointers); D2 the skill's "proved computationally" (only a finite witness here); D3 the mod-4 association (three positives, power too low);
D4 the Ono class looks above chance for l >= 13 (hypothesis from the casebook figures, test = P2.2f/P2.6d window comparison and a longer table); D5 lanes 2 and 3 are outside the l >= 5 theory (no test defined); D6 the "5 is an exception because it ramifies in Q(sqrt 5)" explanation (MENTIONED, no test defined).

## 6. Output conventions
First lines of out.txt name the run kind and the window; every node prints "== P2.x [offline exact-integer batch] ==", its window, each gate as `gate <label> got ... | want ... | OK/MISMATCH`, `recorded` lines, and `RESULT P2.x PASS|FAIL|NOT_RUN`; the final SUMMARY lists all nodes; exit status 1 iff any node is FAIL.
Large tables are printed in full (1,161 class lines). Numbers carry thousands separators. Nothing is capped silently; if the guard fires the window and its share of the target are printed.
