# CRAM — Atom registration as a diagnostic: extended verification

Source: Anthony Diaz, *Atoms, Composites, Finite Layers*, 1 January 2027, especially §§1, 6–9 and Appendix B. Input: original attached 11-page PDF. This is a separate computational extension, not a revision of that paper. All prime events used below were regenerated. The user-supplied review's claim of a decaying 0.950, 0.901, ... autocorrelation series cannot be matched to the previous exact receipts. It is not incorporated as evidence.

## 1. Independent extension and disjoint validation

The first comparison ran over 0 through 300,000,000, comparing an ordinary Eratosthenes sieve to a separate line sieve generated with trial-division base primes. The second comparison ran over 300,000,001 through 600,000,000, using a segmented standard sieve and independent trial-division line sieve. On the torus, L=873080, each external q excludes offset r=-kL mod q on sheet k, with exceptions for q itself. All five torus-factor prime exceptions are preserved. The independent ordinary sieve supplies no base-prime data to the line sieve.

- Total 600,000,001 address comparisons; zero mismatches; 31,324,703 primes.
- Prime counts: 5,761,455 (1–100m); 5,317,482 (100m+1–200m); 5,173,388 (200m+1–300m); 15,072,378 (300m+1–600m).
- Complete sheets: 343 under 300m; 343 entirely within the separate 300–600m interval. For the 100–300m wide holdout, sheets 115..342 (inclusive), 228 sheets, 10,441,545 prime events. The separate replicate uses sheets 344..686 (inclusive), with no shared events. Partial sheets are included in census but excluded from recurrence calculations.

The finite test is exact. It does not establish a finite-modulus universal primality oracle, nor a complexity improvement over conventional sieving. It checks the arithmetic implementation and the empirical observation hypotheses at larger bounds.

## 2. Reproducibility of the small-prime effect

For a fixed lag d, let O_d denote the number of pairs with the same unit address on two sheets d apart. With allowed sets A_k and actual counts m_k, the conditional independent-placement expectation is

    E_d = sum_k |A_k intersect A_(k+d)| * m_k*m_(k+d)/(|A_k|*|A_(k+d)|).

The oracle uses actual counts so that magnitude-density drift is controlled; this tests geometry conditional on occupancy, not predictions of m_k or individual prime hits. Pair intersections are exact packed-bit counts. Statistical expectations and ratios are numerical evaluations of the stated formulas.

40-lag RMS deviation of O_d/E_d from 1 (percent):

| Missing primes through | First 100m | Next 100m | Third 100m |
|---|---:|---:|---:|
| none | 33.851854 | 33.841126 | 33.849110 |
| 3 | 6.583969 | 6.584063 | 6.582978 |
| 11 | 2.078691 | 2.088844 | 2.095588 |
| 37 | 0.527124 | 0.560674 | 0.578291 |
| 97 | 0.173894 | 0.210982 | 0.228803 |

The first window exactly reproduces the earlier receipt to reported precision. The other two are forward tests, not fitted. The last decimal differences matter: the residual does not vanish completely, and the small residual grows slightly in these windows.

The per-address variance ratio (observed mean squared residual over the conditional random placement variance) in the next 100m is 0.697007 with four rings and 0.943598 through 97. In the third it is 0.704519 and 0.940193. In the wider 100–300m window it rises from 0.656459 to 0.906152 through 97, then to 0.954530 through 257. Complete-sheet conditioning explains much, but not all, underdispersion.

The previous review's claimed lag-one autocorrelation of 0.950 and slow decay are not verified. For the actual binary prime indicator on same-address sheet pairs in the next 100m, pooled Pearson for lags 1..10 is [-0.052073,-0.052003,+0.075849,-0.052229,-0.052284,+0.075903,-0.026274,-0.052251,+0.075749,-0.051911]. This is a specific different statistic, whose resonance changes sign with divisibility, not evidence of the quoted smooth decay. Raw adjacent prime-gap correlation is approximately -0.0324115 in the wide holdout. No implication follows about a different unspecified trace.

## 3. Missing-atom resonance diagnostic

The two-point local factor for an unregistered q coprime to L is

   q(q-2)/(q-1)^2 when q does not divide d;
   q/(q-1) when q divides d.

For prime lag q, compared to a lag with no external factors, their ratio is (q-1)/(q-2). This gives a candidate layer a predicted normalized contrast 1/(q-2). Use power-of-two lags 1,2,4,8,16,32,64,128 as the reference, since 2 divides L and those lags cannot introduce an external prime. Let B be the median of the ratios at these lags. The fixed diagnostic is

   score(q)=(q-2)*(R_q/B-1), where R_q=O_q/E_q.

Declare a proposed missing layer if score>1/2, the midpoint of the ideal absent/present scores 1/0. This threshold follows the ideal local contrast; it was not altered after observing failures. The classifier function receives the recurrence curve and candidate q list, not the mask's registration flags. The validation labels are computed separately from the known mask and L. The candidate list is 45 odd primes from 3 through 199. It is a statistical discovery tool, not an exact readout from arbitrary observations.

| Registered through | True missing | 100–300m correct /45 | 300–600m correct /45 | Combined correct /45 |
|---|---:|---:|---:|---:|
| none | 41 | 45 | 45 | 45 |
| 11 | 38 | 45 | 45 | 45 |
| 97 | 21 | 45 | 45 | 45 |
| 127 | 15 | 45 | 45 | 45 |
| 199 | 0 | 44 | 45 | 45 |
| 257 | 0 | 44 | 45 | 45 |

The first holdout falsely labels q=199 at cutoffs 199 and 257, with scores 0.556 and 0.593. Lag 199 has only 29 sheet pairs in that window. The independent replicate and pooled pair counts classify every case. Pooled rates are formed by summing observed and expected counts, not averaging scores or changing the classifier. 270/270 correct on pooled observations; 268/270 on first wide window; 270/270 on replicate. This is still a finite diagnostic result sharing mathematical structure across the six configurations, not 270 independent statistical trials.

Across 200 lags (not the 40-lag prior statistic), the independent wide pair RMS percentages are:

| Cutoff | 100–300m | 300–600m | Pooled |
|---|---:|---:|---:|
| none | 35.5601 | 35.5645 | 35.5625 |
| 11 | 2.0014 | 1.9960 | 1.9974 |
| 97 | 0.2636 | 0.2485 | 0.2498 |
| 127 | 0.2060 | 0.1834 | 0.1858 |
| 199 | 0.1120 | 0.0852 | 0.0848 |
| 257 | 0.1001 | 0.0717 | 0.0699 |

The increase in lags exposes primes 101,103,...,199 precisely where the prior receipt said to search. All 21 missing primes 101..199 are detected at cutoff 97 in each window. After registration they disappear from the ideal contrast. The pooled residual drops from 0.2498% at 97 to 0.0699% at 257.

Operational use: infer candidate q from measured recurrence; request independently bound sister read; verify source identity (O8); check residue/winding crossing; only then declare the layer present in the typed registry. A resonance is a prompt for observation, not sufficient authority to bind a register.

## 4. Control moduli isolate roles from size

The local-factor model depends on the radical (prime-factor support) of a period, not the powers in that period. For even period b the normalization predicted by the independent local-factor product is

  C_b = product over q prime, q not dividing b, of (1 - 1/(q-1)^2);
  predicted ratio at d = C_b * product over q|d, q not dividing b, of (q-1)/(q-2).

This is the local independence prediction, not a proof of global prime-pair asymptotics. Compute C_b using all primes through 1,000,000, without fitting amplitude to observations. The omitted log tail is bounded in absolute value by a sum over all integers n>1m, at most about 1.000003e-6. Reproject identical prime events in the 100–300m full-sheet interval onto seven periods, counting complete sheets per control. For each period calculate actual O/E and compare the 40 lags to the product. The detection threshold stays fixed.

| Period | Factor change relative to L | RMS relative prediction error | Missing prime lags through 37 |
|---:|---|---:|---|
| 873080 | Original | 0.04979% | 3,7,11,17,19,29,31,37 |
| 218270 | Same support, divide by 4 | 0.04734% | same |
| 1746160 | Same support, multiply by 2 | 0.04272% | same |
| 738760 | Swap 13 for 11 | 0.05743% | 3,7,13,17,19,29,31,37 |
| 265720 | Swap 23 for 7 | 0.03983% | 3,11,17,19,23,29,31,37 |
| 523848 | Swap 5 for 3 | 0.03849% | 5,7,11,17,19,29,31,37 |
| 30030 | Safe Basis | 0.03172% | 17,19,23,29,31,37 |

All 7 control signatures were correctly recovered from measured lags for the 11 odd primes through 37. The eightfold change in magnitude (218270 versus 1746160) leaves the support signature unchanged. Substituting an atom moves precisely its resonance. The product predicts across control layouts without fitted amplitudes. This strengthens the architectural role definition. It does not make the four-ring periods uniquely necessary for exhibiting the local-factor law. They are one coherent implementation of it.

## 5. Multidimensional interaction: not just pair geometry

For an arbitrary offset collection D={0,d1,...,d_(h-1)}, define nu_q(D)=number of distinct classes of D modulo q. When q does not divide L, the q-admissible share of base addresses is exactly (q-nu_q(D))/q over a complete local phase. The factor relative to independent one-point survival is

  F_q(D)=q^(h-1)*(q-nu_q(D))/(q-1)^h.

When nu_q(D)=q, the joint event is impossible except possible small-prime exceptions. Thus a finite set of local registrations gives higher-order exclusion geometry mechanically without a new primitive. For measured prime h-tuples, conditional expectation generalizes to an intersection of h allowed sets times the product of their sheet hit rates.

On the 100–300m holdout, test 415 offset patterns: 190 triples, 220 quadruples, one 5-point, three 7-point and one 11-point. Of these, 164 have a complete residue cover at an external prime; zero observed joint events in every obstructed pattern. Obstruction labels: 161 by 3, two by 7, one by 11. The 11-point control has very low ungated expectation (0.00494); its zero is a mathematical obstruction, not compelling on statistical power alone.

Examples:
- D=(0,1,2): 0 observed versus 234833.59 with four-ring-only placement. External 3 necessarily blocks the event.
- D=(0,3,6): 434324 observed versus 230600.68 with four-ring-only placement, 435109.21 through 257.
- D=(0,3,6,9): 77587 observed versus 34263.82 with rings alone, 77756.20 through 257.
- D=(0,3,6,9,12,15,18): zero versus 112.31 ungated, covered mod 7.
- D=(0,21,42,63,84,105,126): 739 observed versus 54.10 ungated. Registering missing primes through 257 gives 761.95 expected. With 3 and 7 aligned, higher multiplicity becomes feasible; other primes continue to constrain.
- D=(0,21,...,210): zero, covered mod 11.

Admissible patterns only (exclude exact obstructions): relative RMS percent for triples 30.9413 (no extra registration) -> 4.3657 (through 11) -> 0.6673 (through 97) -> 0.3113 (through 257). For quadruples, 43.1821 -> 9.5451 -> 1.2871 -> 0.5950. These are empirical conditional correlations, not proofs of universal higher-order prime distribution. The exact local obstruction is a theorem of modular arithmetic.

This is a constructive recipe for a multidimensional interaction mask: register each missing atom, reduce all shifts to its local phase, mark which local phases are unavailable, and intersect the masks. The number of distinct excluded phases, rather than the numerical size of the offsets, governs the local admissibility.

## 6. Multiple random controls for gaps

Use the same 228 complete holdout sheets and exact prime count per sheet. For each registered cutoff, independently sample uniformly without replacement among allowed addresses in each sheet for six fixed RNG seeds. Each replicate has 10,441,544 inter-event gaps. Report min–max across six, not infer a confidence interval.

| Registration | Raw-gap TV distance range | Lag-one gap correlation range |
|---|---:|---:|
| none | 0.153622–0.154010 | -0.003923 to -0.003328 |
| 3,7,11 | 0.006361–0.006509 | -0.018267 to -0.017279 |
| through 97 | 0.000954–0.001138 | -0.030408 to -0.029763 |

Actual gap correlation -0.0324115. The progressively registered control reproduces the gap shape more closely, and the adjacent-gap correlation moves toward the actual value; both still have a residual. Matching a histogram is not reproducing the sequence.

## 7. Exact-observation architecture and limits

The white paper's exact-observation criterion is the right unifying condition. For the layer-specific computation, one should preserve tags (surface, active support, operation, source event, observation width, depth). Neither prime hits nor statistical resonance permits source authentication. Additive periodic readouts and input-dependent class-sensitive reads remain distinct, as established in prior CRAM work.

Two necessary interpretations of the white paper:
- The 11,960 component factors as 8*5*13*23; 73 belongs to 365 and 584 and to L, not 11960 itself. The slopes are K=r mod3, K=4r mod7, K=r mod11, derived from K=-r*inverse(L,q). The residue-coordinate expressions of the review should not be substituted for these.
- Finite-depth representability of each signed integer is not universal determination by a fixed finite set of residues. A signed bound or independently authenticated terminating representation is needed to know that enough lift capacity has been obtained. A carry tower can grow width rapidly but does not certify that a residue has no unseen higher winding. This preserves the distinction between universal accounting and labeling.

The test concerns arithmetic, not an attribution of this architecture to historical Maya scribes or a claim that physical systems necessarily share it. The original paper explicitly keeps the universe-model register separate; these results are computational support for the stated registration principle.

## 8. Reproduce

Required: C++17 compiler (GCC/Clang with popcount), Python 3 with NumPy and Matplotlib. Run these commands in the evidence directory; use a machine with sufficient RAM and disk for a 600m integer sieve.

    for x in extend replicate higher controls shuffles; do g++ -O3 -std=c++17 -march=native "$x.cpp" -o "$x"; done
    ./extend
    ./replicate
    ./higher
    ./controls
    ./shuffles
    python analyze.py

The replicate and higher-order tests use complete sheets. The full bitmap for extend is packed little-bit-first with row count 343 and unit addresses sorted by integer offset; each row has 304128 bits, 4752 64-bit words. The stored bitmap was written on a little-endian machine. The replicate regenerates its own data and writes pair results without storing a second large bitmap. All source counters and unrestricted arithmetic, floating-point statistics, ordinary divisions and q lists occur in the offline oracles and statistical diagnostics; this is not a replacement for the CRAM primary datapath. Provenance (O8) and proof receipts (O4) remain open, no Git changes or hardware runs were performed.

Results: census.json, sheets.csv, lag_results.csv, variance.csv, replicate_lags.csv, higher_order.csv, control_moduli.csv, shuffle_results.csv, actual_gap_counts.csv, diagnostic.csv, insights.json, accompanying chart and logs. The manifest records hashes. The attached source paper is unchanged and not copied into the evidence archive.
