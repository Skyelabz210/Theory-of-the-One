# Is the Dec 13 parity pattern in the literature? (checked 2026-12-16)

## The pattern, as the run's own code and output state it

From `parity_shapes.py` and `results_parity_shapes.txt` (series built from Ramanujan's Eulerian forms in `mock.py`, integers only):

| Function | Statement in the run | Range checked in the run |
| --- | --- | --- |
| third order psi(q) | a(n) odd <=> 24n-1 = p^(4k+1) m^2 | n = 1..6000, 6000/6000 |
| fifth order psi0 | a(n) odd <=> 60n-1 = p^(4k+1) m^2 | n = 1..6000, 6000/6000 |
| fifth order psi1 | a(n) odd <=> 60n+11 = p^(4k+1) m^2 | n = 0..6000, 6001/6001 |
| fifth order F0 | a(n) odd <=> 120n-1 = p^(4k+1) m^2 | n = 1..6000, 6000/6000 |
| fifth order F1 | a(n) odd <=> 120n+71 = p^(4k+1) m^2 | n = 0..6000, 6001/6001 |
| Watson's omega | a(n) odd <=> 3n+2 = 2k^2 | n = 0..6000, 6001/6001 |
| Watson's nu | a(n) odd <=> 3n+1 = k^2 | n = 0..6000, 6001/6001 |

"p^(4k+1) m^2" in the code means: exactly one prime has an odd exponent, and that exponent is 1 mod 4.
The run also scanned 19 functions over A in {8,12,24,40,60,120,168} and every B with |B| < A (n up to 2500) and found a law of this shape on every n for exactly the five functions above, and none for the other fourteen.
The task row's "parity held for every n up to 6000" matches the files for these seven.

## What the literature has, statement by statement

1. **psi(q), 24n-1.** Published.
   - Liuquan Wang, "Parity of coefficients of mock theta functions", J. Number Theory 229 (2021) 53-99 (arXiv 2007.03664), Theorem 4.2: c(psi; n) is odd iff 24n-1 = p^(4a+1) m^2, p prime, p not dividing m; with the count (pi^2/3) N / log N + O(N / log^2 N).
   - Earlier, by combination: Andrews, Garvan, Liang, "Self-conjugate vector partitions and the parity of the spt-function", Acta Arith. 158 (2013) 199-218: Theorem 1.3(ii) spt(n) is odd iff 24n-1 = p^(4a+1) m^2 with p = 23 mod 24, (p,m) = 1; Theorem 1.5 spt(n) = (-1)^(n-1) psi(n) mod 4. Wang notes the psi statement follows from these.
   - Same set as the run's: the run's shape test and "p^(4a+1) m^2, p not dividing m" agree on all 72,002 arguments used (`literature_checks.py`). For 24n-1 the lone prime always lands in 23 mod 24 (squares of numbers prime to 6 are 1 mod 24), which is why AGL's extra condition is automatic.
2. **psi0, 60n-1.** Published: Wang 2021, Theorem 5.3 (from Andrews' Hecke-type series and norms in Z[sqrt 15]), with count (2 pi^2/5) N / log N.
3. **psi1, 60n+11.** Published: Wang 2021, Theorem 5.4.
4. **F0, F1.** Published as a direct consequence: Wang 2021, Theorem 5.5, c(F0; n) = c(psi0; 2n) and c(F1; n) = c(psi1; 2n+1) (from Lost Notebook entries 3.4.4 and 3.4.8). Substituting gives the run's 120n-1 and 120n+71; Wang states the parity "follows" and does not print the 120n forms. Identity checked here exactly for n up to 20,000.
5. **nu, 3n+1 = k^2.** Published: Wang 2021, Theorem 4.3 (nu = number of 3-cores mod 2), with an exact count.
6. **omega, 3n+2 = 2k^2.** Published in an equivalent form: Wang 2021, Theorem 4.4 (odd index always even; c(omega; 2n) odd iff 3n+1 = k^2). Earlier: Andrews, Invent. Math. 169 (2007), Theorem 31, as quoted by Ahlgren and Kim (arXiv 1306.4386): c(n) odd iff n = 6j^2 + 4j, j any integer, which is the same set (I read Ahlgren-Kim's quotation, not Andrews' paper itself).
7. **The fourteen with no law on every n.** Wang 2021 proves f = p(n) mod 4 and phi = p(n) mod 2 (Theorem 4.1) and conjectures (Conjecture 1.2) that f, phi, chi, phi0, phi1, chi0, chi1 and the three seventh-order functions have even and odd values half the time each, and f0, f1 three-quarters even. That matches the run's scan finding no law of this shape for them.
   - Two published laws sit on half the indices, which the run's every-n scan was not built to test: Wang Theorem 5.1 (from Gordon 2011, Rogers-Ramanujan parity): f0 at odd index 2n+1 is odd iff 120n+59 = p^(4a+1) m^2; f1 at even index 2n is odd iff 120n+11 = p^(4a+1) m^2. Both checked here exactly for n up to 20,000, no misses.

Verdict on the parity pattern: every one of the seven laws is a proved, published theorem, all collected in Wang 2021.

## One layer further: mod 4 (not found in any paper read)

Chen and Garvan, "A proof of the mod 4 unimodal sequence conjectures and related mock theta functions", Adv. Math. 398 (2022) 108235 (arXiv 2010.14315), Theorem 4.13, prove for psi(q): c = 2 mod 4 iff 24n-1 = p1^(4a+1) p2^(4b+1) m^2 with (p1/p2) = -eps(p2), eps(p) = -1 for p = 5, 19 mod 24. Their conclusion names extending Wang's parity results to mod 4 for other mock theta functions as open.

Run here (`mod4_rule_fit.py`, `mod4_law_check.py`, exact integers, n up to 20,000):
- Fitting eps freely on residue classes recovers Chen-Garvan's eps for psi exactly (control).
- For psi0 (60n-1) and psi1 (60n+11) a single eps fits every case: eps(p) = -1 for p = 7, 17, 43, 53 mod 60, +1 otherwise.
- Full law checked, no misses: psi0 20,000/20,000, psi1 20,001/20,001, and on their own coefficients F0 (120n-1) 10,000/10,000, F1 (120n+71) 10,001/10,001:
  - c odd iff M = p^(4a+1) m^2;
  - c = 2 mod 4 iff M = p1^(4a+1) p2^(4b+1) m^2, (m, p1 p2) = 1, (p1/p2) = -eps(p2);
  - c = 0 mod 4 otherwise.
- Claude's reading of the pattern: for psi (modulus 24, field Q(sqrt 6)) eps = -1 exactly when (2/p) = (3/p) = -1; for the fifth order (modulus 60, field Q(sqrt 15)) eps = -1 exactly when (3/p) = (5/p) = -1. Same rule, with the primes of the field's discriminant.

Status: computed law with no counterexample to n = 20,000; no proof yet; not found in Wang 2021, Chen-Garvan 2022, Chen-Chen (Ramanujan J., arXiv 2107.04809), Kang-Kim-Matsusaka-Yoo (arXiv 2410.06745), Ahlgren-Kim, Andrews-Dixit-Yee, or the searches below.

Next steps to settle it:
1. Proof route: reduce Andrews' Hecke-type series for psi0, psi1 mod 4 (Wang's (5.10), (5.15)) and count classes of u^2 - 15v^2 with signs, as Chen-Garvan did for psi through Andrews-Dyson-Hickerson.
2. Push the check past n = 20,000 with a Hecke-series generator (faster than the Eulerian form).
3. Run the same eps fit on Wang's other functions of this type (eighth order T0, T1, U1; sixth order) to see whether the discriminant-prime rule repeats.

## Where I looked
alphaXiv search and full text (2007.03664, 2010.14315, 1502.06860, 1306.4386, 2410.06745, 2107.04809); Firecrawl research search (two queries); web search (five queries); Andrews-Garvan-Liang read at georgeandrews1.github.io/pdf/289.pdf.
