# PREREG P6b: The forbidden carry ratio and the clustering of the missing 30,030 signatures in the 13-lane, under the definitions in the prime-family-spacetime skill (written before run.py exists)

Date (UTC): 2027-01-01. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: no lanes or sisters are loaded through the contract module, so there is no cram_preflight.
Exact integers and Fractions only: no floats, no `/` on ints, no random module; percentages are exact Fractions, rounded for the comparison by round-half-to-even on the exact Fraction (Python `round(Fraction)`). `python3 -I`.

Why P6b: P6.5a was BLOCKED (no definition of "forbidden carry ratio" in the sources then available) and P6.1d does not yet match under my dispersion reading of "clustering in the 13-lane". P6 stays as registered; this is a new test id.
Sources read before this file: the skill prime-family-spacetime (SKILL.md, read in full, 2027-01-01), which gives the recorded values: on [2,3,5,7] twin 75.0%, SG 68.75%, cousin 87.5%, sexy 93.75%, Goldbach 43.75%;
the fingerprint table (forbidden %, bases 105, 385, 1001, 210, 2310, 30030): twin 50 50 62 75 84 92; cousin 62 62 50 88 94 97; sexy 62 62 50 94 97 98; d=30 75 62 25 88 91 95; d=210 88 75 50 94 94 95;
"monotone in base size", "family-specific on fixed base", "when d | base prime, forbidden DROPS"; "The 177 missing signatures cluster in the 13-lane"; the tiers phi(30), phi(210), phi(2310) fully populated at N = 150,000.
The skill names the carry state but not its construction ("carry spectral fingerprint", "carry chain ... one-bit parity filter only (7/16 forbidden from mod-2)").

**Disclosure of exploration before this prereg (so the fit is not mistaken for a blind prediction).** Before writing this file I tried three constructions by hand-written scripts (scratch, not part of the package; they used
float display, which this run does not): (i) one wrap bit per lane, [r_i + (d mod m_i) >= m_i], over admissible residues: matches the 210 row for twin, cousin, sexy but not the other bases;
(ii) the **mixed-radix carry vector** (below) over all admissible residues of one period: 18 of the 30 table cells; (iii) the same carry vector over the **actual prime pairs p <= N**: 29 of 30 cells at N = 10^4 and at N = 10^5, 27 of 30 at 10^6.
So the carry-vector definition below is a reconstruction fitted to the table. What is new in this run is: the full window scan, the exact 210 fractions, SG and Goldbach under constructions fixed here in advance, the three stated properties, and the 13-lane nodes.

## 1. Definitions
- A base B = (m_1, ..., m_k) in the ascending order written in the skill. Mixed-radix digits of x in [0, M): a_1 = x mod m_1, x_1 = x div m_1, a_2 = x_1 mod m_2, ... (digits only; nothing here is a CRAM path; see F1).
- Carry vector of adding y to x on B: c_0 = 0; s_i = a_i(x) + a_i(y) + c_{i-1}; c_i = [s_i >= m_i]; vector (c_1, ..., c_k) in {0,1}^k, 2^k states.
- For a gap family d: V_N(d, B) = set of carry vectors of adding (d mod M) to (p mod M) over primes p <= N with p + d prime. Forbidden ratio F_N(d, B) = 1 - |V_N| / 2^k (exact Fraction).
  Limit form F_inf(d, B): the same over all r in [0, M) with gcd(r, M) = gcd(r + d, M) = 1.
- SG (fixed here, two constructions): SG-a adds y = p + 1 to x = p (the sum is 2p + 1); SG-b adds y = p to x = p (the doubling); over primes p <= N with 2p + 1 prime.
- Goldbach (fixed here): G-a: for even n in [6, N], every pair of primes p <= q with p + q = n; carry vector of adding q to p (both mod M). F = 1 - |V| / 2^k.
- N grid: 10^3, 2*10^3, 5*10^3, 10^4, 2*10^4, 5*10^4, 10^5, 2*10^5, 5*10^5, 10^6 (Goldbach: 10^3, 10^4, 3*10^4 on 210 only).

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.
- **P6b.1a** Oracle: carry vectors by digit addition agree with the arithmetic identity sum_i c_i * (m_1...m_i) = (x + y) - ((x + y) mod ... ) checked as: the digits of (x + y) mod M equal (a_i(x) + a_i(y) + c_{i-1}) mod m_i for all i, and c_k = [x + y >= M], for all x, y in [0, 210) and 2,000 fixed pairs on 30,030 (x = 7919 t mod M, y = 104729 t mod M, t = 1..2000). Gate. Predicted PASS.
  Mutant: dropping the incoming carry c_{i-1} must break the digit identity on some pair. Gate.
- **P6b.1b** The 210 row, exact: F_N(2), F_N(4), F_N(6) on [2,3,5,7] equal 3/4, 7/8, 15/16 at every N of the grid with N >= 10^3. Gate. Predicted PASS (from exploration (iii) at three N).
- **P6b.1c** The fingerprint table: for each N of the grid, the number of the 30 cells where round(100 F_N) equals the skill's integer. Gate: some N of the grid gives 30 of 30. No prediction (exploration saw 29 at 10^4 and 10^5).
  Recorded: the full table at each N, the set of N giving the best count, the cells that differ, and the limit table F_inf (with the count of cells it matches).
- **P6b.1d** SG on 210: F_N for SG-a and SG-b at each N. Gate: either gives 11/16 at N = 10^4. No prediction.
- **P6b.1e** Goldbach on 210: F_N for G-a at the three N. Gate: 7/16 at N = 10^4. No prediction.
- **P6b.1f** "Monotone in base size": on the chain 210 -> 2,310 -> 30,030, at the best N of P6b.1c, F is non-decreasing for each of the five gap families. Gate. Also recorded (no gate): 105 -> 210, 385 -> 2,310, 1,001 -> 30,030.
- **P6b.1g** "Family-specific on a fixed base": on 210 at the best N, the five gap families and SG-a give at least 4 distinct values. Gate. No prediction.
- **P6b.1h** "When d | base prime, forbidden drops": recorded, not gated (the statement does not fix the comparison). For each base and family, whether some prime of the base divides d, against F.
- **P6b.2a** Projections at N = 150,000: for each q in S6, the number of unit classes of 30,030 / q not occupied by primes p <= 150,000 (primes dividing the modulus skipped). Gate: 0 missing mod 2,310 (= 30,030 / 13). Predicted PASS (P6.1 tier result).
  Recorded (no prediction): which other q give 0.
- **P6b.2b** The 13-lane reading of "cluster": for each q in {3, 5, 7, 11, 13}, Z_q = number of the 177 missing classes whose whole lane-q fibre (the q - 1 unit classes with the same residue mod 30,030 / q) is missing.
  Gate (the skill's sentence read as "a missing signature is missing only in its lane-13 coordinate"): Z_13 = 0 and Z_q > 0 for at least one other q. No prediction.
  Control: at N = 10^6 (all 5,760 occupied, P6.1b) every Z_q = 0. Gate includes the control.
- **P6b.2c** The per-lane distribution reading (coordinator's note: "per-lane distribution of the missing classes"): for each q in {3, 5, 7, 11, 13}, the histogram of the 177 missing classes over the q - 1 unit classes mod q,
  the largest class share times (q - 1) (concentration, 1 = even), and the share of the missing classes in the upper half of the unit classes mod q (c > q/2). Recorded, not gated (no measure fixed in the source).
- **P6b.3a** Anchor re-read of the upload the skill's numbers came from (Prime_family_forced and the Hydra session). BLOCKED: waiting on the uploads.

## 3. Frictions
F1. The carry vector is built on mixed-radix digits. A2 keeps mixed radix out of every CRAM path; here it is only the reading of a recorded measurement, offline, and no CRAM result is drawn from it.
F2. The fitted definition depends on a finite window of primes (table cells move between 10^4 and 10^6), so a match says which window the recorded table corresponds to; F_inf is the limit form.
F3. C(d, B) = F_actual / F_product (Hardy-Littlewood product, observed 0.49 to 1.71) is not computed: F_product is not fixed in the skill. DAG node, pending.
