# Ramanujan's Collected Papers as exact-integer algorithms, run on CRAM

Record date 26 Dec 2026. Source: *Collected Papers of Srinivasa Ramanujan* (Cambridge, 1927), archive.org item
pli.kerala.rare.28155 (Kerala State Library scan), OCR text in `source/` (sha256 da0bb624…). His own text only:
37 papers (P31–P37 joint with Hardy, marked), his JIMS questions (QNS) and his letter extracts (APP2). The editors'
notes (Appendix I) were not used as a source. Machine: Theory-of-the-One `AGENTS.md` contract module, main 0433d10,
copied verbatim as `scripts/cram_contract.py` (sha256 8d52b69b…).

## 1. Catalogue
1,218 stated results, each with paper, printed 1927 page, equation number, his statement and an exact-integer check:
714 full integer cores, 325 partial (certified rational bounds, no floats), 179 with no integer core (reason given).
368 integer sequences at the heart of the results were exposed for the machine run. Files: `catalog/`, `algorithms/`,
`outputs/PXX_checks.json`. Pages missing from the OCR (P07 p.42, P12 p.63, P15 p.87, P16 pp.129–131, P37 p.313,
QNS p.332, the APP2 seventh-order definitions) are marked; nothing was filled in from memory as his text.

### Where his statement came out wrong or off by one (29 failed checks; diagnosis per entry in the catalogue)
- Wrong: P01 (14), (18), §6 examples — "the numerator of B_n/n is prime". First counterexample n = 20, 174611 = 283 × 617.
- Wrong: P20 — the form x²+2y²+5z²+5u² is not universal; it misses 15 (the only exception up to 50,000). The other 54 hold.
- Wrong (numerical claim): P06 §12 — the error of construction (2) for an 8000-mile diameter is 0.0851 inch, not under 1/12.
- Off by one: P25 conjecture for 7^b. Holds for 5^a 11^c and 7^1, 7^2; for b ≥ 3 the power that holds is 7^(⌊b/2⌋+1)
  (measured on the machine below). The method is right; the exponent needs that adjustment.
- Off by one: P15 (67′) needs λ ≤ p₁ (fails only at λ = P₁, 86 of 29,041 cases); P15 table heading says 102 HCN, there are 103.
- Off by one: P27 (7.12) exceptional case is ±1/(4π), not ±1/(2π); P18 Table VI entries are uniformly half of what (145) gives.
- Printed decimals: P31/P36/P37 circle-method decimals off by about 0.2 in places; the integer claims all hold.
- Likely OCR, not him: P17 (22) constant, P20 §7 (iv), P30 Φ₀,ₛ constant, P36 Table II A₁₁ list (8, not 7).

## 2. CRAM run
Configuration: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken. Ten sister trays, all composite and phase-locked
to lanes 2 and 11: 1650, 1078, 242, 4862, 15202, 9614, 792, 2750, 7546, 2662; the contract adds 30031 and 30029.
Coverage gate passes (guards all six lanes). Four negative controls pass: T05 refused, T08b refused, O8 refused,
T03f 4294/4294 caught. Prime-power moduli are not used as trays; prime powers appear only as Ramanujan's targets.

- Pattern run (`scripts/cram_match.py`, preregistered in `outputs/PREREGISTRATION.txt`): every value of the 368
  sequences entered as a written state, read by lazy K and transduction to 22 targets. 1,789,546 machine readings;
  1,789,546 equal the exact value.
- Residue-native run (`scripts/lanewise_native.py`, `followup_partitions.py`): p(n), τ(n), σ₁₁(n), the
  Rogers–Ramanujan sum G(q) and the third-order mock theta f(q) computed tray by tray, each tray on its own
  modulus, the integer never formed; each coefficient's readings admitted as one contract State. 28,600 + 1,000
  reads, all equal the exact value; the boundary read equals the exact integer at every n.

## 3. Matches, isolated (grades: PROVED, MEASURED, ARITHMETIC; my framings are marked as mine)
M1. His partition congruences are single-lane isolations. p(5n+4), p(7n+5), p(11n+6) each pin one Safe Basis lane
    at 0 while the other five run free (lane-isolation scan). Over every class tested, the lanes carrying a
    congruence p(pn+c) = 0 (mod p) are exactly 5, 7 and 11; lanes 2, 3 and 13 carry none. MEASURED (n < 600 per
    sequence; residue-native to 12,000 for 5, 7, 11).
M2. His higher congruences are sister reads (fifth operator). 25 | p(25n+24) read through 1650; 49 | p(49n+19, 33,
    40, 47) through 1078; 121 | p(121n+116) through 242; 125 | p(125n+99) through 2750. MEASURED.
M3. Beside his 125 | p(125n+99), the scan found 125 | p(125n+74) and 125 | p(125n+124): 96 of 96 each to n = 12,000,
    controls 125n+24 and 125n+49 fail. Proof: (ii) E5⁶/E1⁷ ≡ E5⁴E1³ (mod 5), (iii) Jacobi's E1³ has no exponent
    ≡ 2, 4 (mod 5) and its exponents ≡ 3 come only from k ≡ 2 (mod 5) where 2k+1 ≡ 0 — both PROVED; (i) p(25n+24) ≡
    25·63·[qⁿ]E5⁶/E1⁷ (mod 125), the leading term of the p(25n+24) identity — checked exactly for n < 470, not
    proved here. So: PROVED given (i).
M4. His 7³ case, built on. In the class 24λ ≡ 1 (mod 343): 343 divides p in 20 of 35 terms, 49 in 35 of 35.
    In the class mod 2401: 343 divides p in 5 of 5. MEASURED, read through sisters 1078 and 7546.
M5. Ramanujan's sum is lane-separable. c₃₀₀₃₀(n) from his formula equals the product of one value per lane,
    c_p(n mod p) = p−1 or −1, at all 30,030 addresses (0 disagreements); c_q for q = 6, 10, 14, 15 product-separable
    in the scan. ARITHMETIC (it is his multiplicativity in q, read on the primary address).
M6. Star adjacency in his Bernoulli theorem (P01 (23)). X(m) = 2(2^m−1)B_m/(m/2), m ≡ 2 (mod 4): his theorem pins
    lanes 2, 3, 5 at 1. On lanes 7, 11, 13 the reading is periodic in m with period 6, 10, 12 (0 violations to
    m = 1202), so X ≡ +1 (mod 30030), one step past a multiple of M, exactly on m ≡ 2, 6, 26, 42 (mod 60): 81 of 300
    terms, predicted classes = observed. MEASURED. The missing third expression of (23): for 4 | m,
    |2(2^m−1)B_m/(m/2^v)| ≡ 2^(v−2) (mod 15), v = v₂(m); his "30p+1" is the case v ≡ 1, 2 (mod 4). MEASURED to m = 1202.
M7. Weight 12. τ(n) ≡ σ₁₁(n) (mod 691) read through sister 15202 = 2·11·691 from residue-native trays, n < 700;
    B₁₂ = −691/2730 with 2730 = 30030/11 (the shadow lane absent, canon). MEASURED / ARITHMETIC.
M8. His moduli live in the Safe Basis. Of 207 results that state explicit moduli, 199 use only primes 2, 3, 5, 7,
    11, 13. Lane counts: 2 → 113, 3 → 48, 5 → 64, 7 → 34, 11 → 31, 13 → 7. Outside: 17 (5), 19 (4), 23 (3). ARITHMETIC.
All 2,874 filtered progression hits are in `outputs/cram_match.json` / `isolated_matches.json`; many are
consequences of multiplicativity (e.g. 23 | τ(8n+4) because τ(4) = −2⁶·23) and are listed, not claimed as new.

## 4. Scripts and outputs
`scripts/split_papers.py`, `collect_sequences.py`, `cram_match.py`, `lanewise_native.py`, `isolate_matches.py`,
`followup_bernoulli_star.py`, `followup_partitions.py`, `followup_125_proof_check.py`; outputs in `outputs/`.
Rerun: `python3 -I scripts/<name>.py /path/to/ramanujan_collected`. Integers only; no Garner, no mixed radix,
no Fermat inverses. Interval checks in the partial entries widen outward only (no value is rounded).
