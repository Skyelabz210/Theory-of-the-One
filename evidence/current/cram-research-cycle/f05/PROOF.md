# F05 · Detecting a changed primary coordinate

## Model

Let the primary be the ordered moduli (2,3,5,7,11,13), with M=30,030. The encoded primary word of an integer x is its vector of Euclidean remainders at those moduli. The clean checker is x mod A with A>0. The admitted source window is I={lo,…,lo+W−1} for signed integer lo and 1≤W≤M. A received word is accepted exactly when some y in I gives that primary word and its clean checker value. This membership rule accepts any unmodified word from an admitted source. For the fault model, only the primary coordinate i may be replaced, and detection means every replacement that differs from the true value is rejected. Values outside the lane's canonical range cannot match a codeword. The exhaustive runtime tests every other canonical value.

This is an arithmetic detection guarantee given authentic values in the specified channels. It grants no guarantee against a wrong or stale checker, an unbound epoch, or multiple changed channels. Capacity describes how much the observations distinguish. The acceptance rule and the condition on the clean readings define fault detection. Correction asks whether the actual source can be identified when the failed lane is unknown.

## Sharp contiguous-window criterion

Write R_i=M/m_i and L_i=lcm(R_i,A). Since all other primary moduli are pairwise coprime, agreement on those lanes is equivalent to divisibility of x−y by their product R_i. Agreement on the clean checker is divisibility by A. The combined condition is therefore L_i dividing x−y.

If W≤L_i, two matching sources in I differ in absolute value by at most W−1<L_i. Hence they are equal. The one changed primary coordinate then cannot equal the corresponding coordinate of an accepted codeword.

If L_i<W, pick lo and lo+L_i. Both are admitted and agree on the checker and other lanes. They are distinct and their difference is less than W≤M. If they also agreed on lane i, their entire primary words would agree, forcing M to divide L_i. This is impossible because 0<L_i<M. The received word obtained by changing only lane i from the first source to that of the second is accepted with the same clean checker. This proves exactly

    every wrong lane-i replacement is rejected iff W ≤ lcm(M/m_i,A).

The theorem is valid for negative lower endpoints. Width W is the number of included integers. The last good width is L_i, and the first failing width is L_i+1 if it lies within the full primary window.

Lean gives the exact modular fiber in checked_fiber, the two implications in single_primary_lane_detects_iff, and the codeword membership form in clean_checker_window_iff. detects_at_boundary and first_failing_width record the two adjacent widths separately. The core implementation uses the checked source_readings_iff LCM kernel.

## Exhaustive full-window and signed-boundary controls

The executable constructs all 30,030 genuine words for each checker, then replaces one coordinate at a time with all its other canonical values and tests membership with its original checker. Every attempt is counted as a directed source/replacement pair. For each L_i, there are W−kL_i pairs at distance kL_i in either fixed direction when kL_i<W, so the expected number accepted is 2Σ(W−kL_i) over those positive k. The executable counts by membership independently of this formula and verifies the equality. It also compares the last good and first failing widths at lo=−173.

| Checker A | Guaranteed primary lanes at W=30,030 | Accepted changes in lane order 2,3,5,7,11,13 |
|---:|---|---|
| 4 | 2 | 0, 20,020, 48,048, 77,220, 136,500, 166,320 |
| 17 | all six | 0, 0, 0, 0, 0, 0 |
| 121 | 2,3,5,7,11 | 0, 0, 0, 0, 0, 9,240 |
| 484 | all six | 0, 0, 0, 0, 0, 0 |

For checker 121, sources 0 and 25,410 agree modulo 121 and on all lanes except 13. The failing threshold for that lane occurs at W=25,411. The signed-boundary tests also verify that mod 4 detects all six lanes through W=4,620, while only lane 2 has that guarantee at full width. In total the full-window sweeps cover 4,204,200 changed words. Lean separately checks the period table and the mod-121 witness.

## Correction with an unknown failed primary lane

Two candidates for the same received word and clean checker must differ in at most two primary coordinates. Conversely any two primary words with the same checker and distance one or two have a shared received word at distance at most one from each. At distance one the clean primary word of either can serve. At distance two choose one differing coordinate from each candidate and take their common coordinates everywhere else. Thus unique correction under at most one arbitrary primary fault is equivalent to injectivity for all projections that omit two distinct primary lanes. For omitted pair i,j the period is lcm(M/(m_i m_j),A). The same signed window argument gives the exact correction width threshold, the smallest of those 15 periods, capped by M in this model. No correction algorithm or performance guarantee is required for this conclusion.

With A=17 the sources 0 and 3,570 have checker 0 and differ only at lanes 11 and 13. The shared observed primary word is (0,0,0,0,6,0), obtained by changing lane 11 on source 0 or lane 13 on source 3,570. The proof also finds a composite-checker control: A=484 rejects every changed primary word at full width but sources 0 and 7,260 have checker 0 and share the possible received word (0,0,0,1,0,0). The two candidate faults affect lanes 7 and 13. Both witnesses are kernel-checked. The executable exhausts every omitted pair for the four checkers and checks the correction thresholds 420, 3,570, 3,630 and 7,260 respectively.

The smallest full-window clean detector in this model is A=17. For A<13, dropping lane 13 gives a period at most 2,310A<M. A=13 fails on dropping lane 11 because it already divides the surviving period. Each of 14,15,16 shares a factor with 2,310 and gives a reduced checker factor at most 8 there. A=17 is coprime to every primary modulus and gives a period at least 17·2,310>M.

The smallest full-window clean checker for unique correction under one unknown primary fault is A=149. For A<143 the omitted pair 11 and 13 leaves period 210 before checking, so the combined period is at most 210A<M. A=143 already divides the retained period for the omitted pair 2 and 3. Each of 144 through 148 shares a factor with 210, giving combined period at most 210·148/2<M for the omitted pair 11 and 13. A=149 is coprime to M, and every remaining product after deleting two lanes is at least 210, so every projected period is at least 149·210=31,290. The executable checks this minimality by explicit collision witnesses for every smaller positive modulus and exhaustive projection injectivity at 149.
