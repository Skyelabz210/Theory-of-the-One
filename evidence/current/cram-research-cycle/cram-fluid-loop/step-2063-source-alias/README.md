# FL-THETA-2063-SELECTOR: finite-source alias from the initial packet

Pin draft PR #5 commit 6204a20962d34ba70d141b03bb5694db143cec8c, archive chart.py blob 9b4c99dc086acca080edde42d8563a7e9924dd35. Independent scalar modular propagation of TWO exactly specified seeds, not the guarded candidate. With b=10000, perturb balanced density d=(1,−1,0) to d′=(1+h,−1,−h), keeping all J=0 exactly, with h=11^cap/(1+11^W). They agree on all four cap-digit source reads, all source valuations in the pressure denominators, fixed background and physical scale, and are in the same proven positive real small-data ball. h<1 and b/100=100, so the real positivity lemma applies. The unit denominator 1+11^W makes h congruent to 11^cap at diagnostic width W. These are different exact seeds with identical finite-source observations, never two continuations of the one original exact seed. An explicit identity fixed to d=(1,−1,0) or other exact source restriction can exclude this alias; the result is not a no-go against reallocation on that exact seed.

For each profile, select W=max(target+1,a(2062)+4)+sum of canonical local valuation losses over cuts 1…2061 =512/650. These are mathematically derived widths for evaluating known alternative rational seeds, not live width, a fresh source read or any guard feedback. The first step has exactly zero pressure because J=0. At each saved cut t=1…2062 subtract the chart center and verify divisibility by 11^a; eliminate the quotient using exactly the saved four-digit echelon basis modulo 11^4. The residual is zero for both paths at each cut, and both shared complete density/momentum valuation tags match the canonical path. After the final update compare independent update outputs and the two pressure contrasts by residue only. The two continuations differ in the needed digit of plane-0 d at cut 2062 by 4, then differ in precisely the rank-one direction [4,9,0,9,9,0] at the requested final digit of (d0,d1,J0,J1,g0−g2,g1−g2); lower digits are identical. This verifies initial-residue compatibility and 8,248 full-packet memberships, not same-capacity recovery or impossibility for a specified exact source.

## Existing local replay boundary control

To replicate, modify pinned step-2063-backward/replay.py: replace t>=2017 by t>=1112, range(2017,2063) by (1112,1113,2062), record [t,"over-cap",W] before the W>cap skip, and assert three rows instead of 46. This establishes that 1113 is the first in-budget point for that conservative witness algorithm (W is monotone); it is not the first possible information loss. Original closure at 2062 still agrees.

```jsonl
{"cap": 252, "target": 6, "witnesses": [[1112, "over-cap", 253], [1113, 124, 252, 0, 5], [2062, 6, 7, 0, 1]]}
{"cap": 390, "target": 144, "witnesses": [[1112, "over-cap", 391], [1113, 262, 390, 0, 5], [2062, 144, 145, 0, 1]]}
```

## Verification

Run `python3 -IB replay.py ../../prime-observables/bundle` from this directory and compare `receipt.jsonl`. A second modular implementation from the two explicit sources (without chart-based membership tests) independently reproduces the selector digit, the step-2063 separation, and the matching lower digits via `node cross-check.cjs`.
