# PREREG P4: Prime gaps: the gap-doubling statement in all windows, family pairs inside S6 (twin, cousin, sexy, Sophie Germain), the uniqueness statements, and the gap corridors of the transport core (written before run.py exists)

Date (UTC): 2026-12-31. Owner: Anthony Diaz. Run kind: **offline exact-integer batch (not a CRAM run)**: no lanes or sisters are loaded through the contract module, so there is no
cram_preflight. Exact integers and Fractions only: no floats, no `/` on ints, no random module, no numpy; decimals are printed with nt.decimal_str (integer arithmetic, display only).
Helpers: S/tests/nt.py (primes_upto, decimal_str, frac_str). One process. Python 3.13, `python3 -I`.

Sources read before this file: TESTSPEC.md; the brief workbench/briefs/P4.md; the register records (statements read in full from workbench/t2): U06-briefing-cascade:0019, :0037, :0038, :0039;
tools-01:0049, :0053, :0098; U04-prime-family:0014, :0031, :0054, :0055, :0057, :0146. **Not available in this session**: the skill text SKILL_prime_family_spacetime.md and the upload
Prime_family_forced (the 29 upload and census inputs are not in the repository or the project files), so the skill's own tables and its gap-corridor percentages are known here only from the
brief's quotation ("33.2%, 24.9%, ..."); the anchor re-read is node P4.6 (BLOCKED until the uploads are attached again).

"Ramanujan prime" in this test means what the records mean: a prime l with a first-order partition congruence p(l n + delta) = 0 mod l, i.e. S_R = {5, 7, 11} (P2 verified this set in its window).
It is not the Ramanujan primes of Ramanujan's 1919 Bertrand-postulate paper; that other meaning is not used.

## 0. A correction to the brief, carried here before the run (FRICTION, the brief is mine, not the owner's)

The brief's "known correction" says 4.40 = 22/5 is the mean over the five primes 19..37 "and not over all primes above 11", and that broader windows give ratios near 1.5 to 1.7. Reading tools-01:0049 (the repository's
own check) shows the window it uses: the 20 primes in (11, 100], whose gap-to-next values sum to 101 - 13 = 88, mean 88/20 = 22/5. The mean gap-to-next over a run of consecutive primes telescopes:
(next prime after the run - first prime of the run) / (number of primes). So for primes <= 11 the mean is (13 - 2)/5 = 11/5 and for primes in (11, 100] it is (101 - 13)/20 = 22/5, ratio exactly 2.
The statement "primes <= 11 average gap 2.20; primes > 11 average gap 4.40" holds exactly with the window (11, 100] that the repository names; the five primes 19..37 also give 22/5. What the brief should
have asked, and what P4.1 asks, is which windows give exactly 2 and how the ratio moves when the upper window grows. The brief's "1.5 to 1.7" is not a computed number and is not used.

## 1. Windows and definitions

- Prime table: sieve to 1,000,100 (contains next_prime(10^6) = 1,000,003). p_1 = 2, p_2 = 3, ...; g(p) = next_prime(p) - p ("gap-to-next"); "preceding gap" = p - previous prime.
- Mean gap over a set of consecutive primes = Fraction(sum of gap-to-next, count) (telescoped value printed beside it as a check).
- Families of a prime p: twin-lower (p + 2 prime), twin-upper (p - 2 prime), cousin-lower/upper (p +- 4), sexy-lower/upper (p +- 6), SG (2p + 1 prime), safe (p = 2q + 1 with q prime).
  A "pair" of family g is (p, p + g) with both prime (for g = 2, 4, 6), and (p, 2p + 1) for SG; pairs are counted with p + g <= 10^6 (SG: 2p + 1 <= 10^6).
- Transport core T = {3, 7, 11, 13}, M_T = 3,003, phi(M_T) = 1,440; full basis S6, M = 30,030, phi(M) = 5,760.

## 2. Nodes. Each is judged by its gate alone. A FAIL is reported as what holds, what is not observed in the window, and the next test, never as a refutation.

### P4.1 The gap-doubling statement (brief P4.1; rids U06-briefing-cascade:0037, tools-01:0049)
- **P4.1a** The repository's windows, exact: gaps after 2, 3, 5, 7, 11 are [1, 2, 2, 4, 2], mean 11/5; the 20 primes in (11, 100] have mean 22/5; ratio exactly 2; the five primes 19, 23, 29, 31, 37 also have mean 22/5.
  Telescoping check: each mean equals (next prime after the window - first prime) / count. Gate: all. Predicted PASS.
- **P4.1b** The windows (primes <= 11, primes in (11, x]) for x = 100, 1,000, 10^4, 10^5, 10^6: exact mean, ratio to 11/5 as a Fraction and as a 6-place decimal. Printed; gate: the ratio is exactly 2 at x = 100
  and not exactly 2 at the other four x. Predicted PASS (the ratio grows with x; the run prints it).
- **P4.1c** Every x in [13, 10^6] for which the window (11, x] gives ratio exactly 2: the ratio is constant on each interval [p_k, p_(k+1)), so the run lists the intervals (as [p_k, p_(k+1) - 1]). Recorded; gate: the list contains
  the interval holding x = 100 (i.e. [97, 100]). Predicted PASS; the length of the list is not predicted.
- **P4.1d** First n primes against the next n primes, n = 1..200: ratio = (p_(2n+1) - p_(n+1)) / (p_(n+1) - 2) exact; table printed for n = 1..30 and every 10th n; every n with ratio exactly 2 listed. Recorded;
  n = 5 compares 2..11 (mean 11/5) with 13..29 (gaps 4, 2, 4, 6, 2, mean 18/5), ratio 18/11, so n = 5 is not an exact-2 hit; gate: the n = 5 ratio is 18/11. Predicted PASS.
- **P4.1e** All pairs of consecutive equal-length windows among the first 200 primes (start i >= 1, length n >= 1, i + 2n <= 201): the number with ratio exactly 2, and the hits that start at i = 1. Recorded only; gate: the count
  is computed twice (direct sums and telescoped values) and the two agree. Predicted PASS.

### P4.2 The triples and the Ramanujan / non-Ramanujan split (brief P4.2; rids U06-briefing-cascade:0037)
- **P4.2a** {5, 7, 11}: following gaps [2, 4, 2], mean 8/3; {13, 23, 73}: following gaps [4, 6, 6], mean 16/3; ratio exactly 2. Preceding gaps also printed ({5, 7, 11}: [2, 2, 4]; {13, 23, 73}: [2, 4, 2]). Gate: the
  three following-gap values. Predicted PASS. The record prints 25.33 for the {13, 23, 73} line; see F2.
- **P4.2b** Primes <= 101: mean following gap of S_R = 8/3 against the other 23 primes = (103 - 2 - 8)/23 = 93/23. Gate: both fractions. Predicted PASS. Recorded: the same split for primes <= 10^3, 10^4, 10^5, 10^6,
  with x / pi(x) printed beside the "rest" mean as the exact log-scale comparison (no logarithm is computed: A1).

### P4.3 Family flags (brief P4.3; rids U04-prime-family:0014, :0054, :0057, :0146, U06-briefing-cascade:0019)
- **P4.3a** Oracle: the sieve agrees with trial division for every n <= 20,000. Gate. Predicted PASS.
- **P4.3b** Counts for p <= 10^6 of each of the eight flags and of the pairs; gate: the twin-pair count with p + 2 <= 10^6 is 8,169 (the published count of twin pairs below 10^6, OEIS A007508; I state it from memory).
  The other counts are recorded. Predicted PASS.
- **P4.3c** The flag table for 2, 3, 5, 7, 11, 13, 17, 19, 23. Gate: twin-lower = {3, 5, 11, 17}, cousin-lower = {3, 7, 13, 19}, sexy-lower = {5, 7, 11, 13, 17, 23}, SG = {2, 3, 5, 11, 23} on this set
  (the skill's tables as the brief quotes them, plus 17 and 23 by definition). Predicted PASS.
- **P4.3d** The forcing statements of U04-prime-family:0054 and :0057 in the window: every twin pair beyond (3, 5) has midpoint = 0 mod 6 (all pairs with p + 2 <= 10^6); every SG prime r > 3 has r = 2 mod 3, and
  every SG prime r > 5 has r mod 5 in {1, 3, 4} (r = 3 is the one SG prime with r = 0 mod 3, F5). Gate: twin midpoints; SG r > 3 all have r = 2 mod 3; SG r > 5 all have r mod 5 in {1, 3, 4}.
  Predicted PASS.

### P4.4 The uniqueness statements (brief P4.4; rids U06-briefing-cascade:0038, :0039, tools-01:0053, :0098)
- **P4.4a** Twin pairs (p, p + 2) with p + 2 <= 10^6 by the number of members in S_R: count >= 1 occurs only at (3, 5) [one: 5], (5, 7) [two], (11, 13) [one: 11]. Gate: that list. So "(11, 13) is the unique twin pair with
  exactly one" holds with the scope of tools-01:0098 ("both members >= 5"); without it, (3, 5) is a second such pair (F3). Predicted PASS.
- **P4.4b** Cousin pairs: both members in S_R only at (7, 11); exactly one at (3, 7) only. Gate: both lists. Predicted PASS.
- **P4.4c** Sexy pairs: both at (5, 11) only; exactly one at (7, 13) and (11, 17). SG pairs (p, 2p + 1): both at (5, 11); exactly one at (2, 5), (3, 7), (11, 23). Gate: all four lists. Predicted PASS.

### P4.5 Gap corridors of the transport core (brief P4.5)
- **P4.5a** For even g = 2..30: the number of units r mod 3,003 with r + g also a unit, by direct count, equals 1,440 * prod over p in T of ((p - 2)/(p - 1) if p does not divide g, else 1). Gate: 15 of 15. Predicted PASS.
  Same for M = 30,030 over S6 (factor for p = 2 is 1 for even g). Gate: 15 of 15. Predicted PASS.
- **P4.5b** The ordering on the transport core alone: the values tie in classes (g with only 3 | g among T: 6, 12, 18, 24, 30 tie; g with no prime of T: 2, 4, 8, 10, 16, 20 tie). Gate: the run's grouping equals these two classes
  (others printed). Predicted PASS. Recorded: on S6 the parking lane 5 lifts 10, 20 and 30 above their ties, so g = 30 is the unique strongest (3 and 5 both divide), and 2, 4, 8, 16 are the weakest; this is the lane
  connection the skill's ordering points at (parking lane 5, transport lane 3).
- **P4.5c** Measured on primes p <= 10^6 (pairs with p + g <= 10^6): the count of p with p + g prime for even g = 2..30. Gate (the skill's ordering as the brief quotes it): g = 30 has the largest count, and the four smallest counts
  are at g in {2, 4, 8, 16}. Predicted PASS. Recorded: each count as a share of pi(10^6) (exact fraction and percent), for comparison with the skill's "33.2%, 24.9%" when its table is available (P4.6).

### P4.6 Source anchors
- **P4.6a** The skill's family tables and gap-corridor percentages re-read from the skill text. BLOCKED(the skill text and Prime_family_forced are not present in this session).

## 3. Frictions known before the run (each becomes a printed check; none changes a gate)
F1. Section 0: the brief's correction text is off; the register's window (11, 100] gives ratio exactly 2.
F2. U06-briefing-cascade:0037 prints "25.33" on the {13, 23, 73} line; the following gaps give 16/3 = 5.33, which is what the record's own "2.00x" needs (16/3 = 2 * 8/3). Read as a stray digit; printed.
F3. U06-briefing-cascade:0038 says (11, 13) is the unique twin pair with exactly one congruence prime; (3, 5) also has exactly one (5). tools-01:0098 already gives the scope "both members >= 5".
F4. P4.1d: the n = 5 value 18/11 is computed by hand above and gated; the run prints it.
F5. P4.3d: SG r = 3 is the one SG prime with r = 0 mod 3, so the mod-3 statement is gated for r > 3.
