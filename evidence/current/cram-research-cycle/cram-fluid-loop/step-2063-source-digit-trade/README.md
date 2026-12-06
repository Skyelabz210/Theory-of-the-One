# One authentic source digit, smaller stored chart, later exact refusal

The original nonsymmetric balanced three-plane pulse now certifies every field and both pressure contrasts through output **2075** in both profiles. The first refusal moves from **2063 to 2076**. The producer uses the pinned chart unchanged: it trades one extra authentic base-11 digit of the initial density for a one-digit reduction in the precision of each shape entry. The center lanes are one digit wider from startup; this is **not** a repair with unchanged per-lane widths or unchanged source observations.

| Output request | Old center / shape widths | Reallocated center / shape widths | Old first refusal | New first refusal |
|---:|---:|---:|---:|---:|
| 6 | 252 / 4 | 253 / 3 | 2063 | 2076 |
| 144 | 390 / 4 | 391 / 3 | 2063 | 2076 |

Each original profile passes 431 poles; each reallocated profile passes 433. Reducing the shape alone does not change the old refusal; giving the center the authentic digit at either shape width moves it to 2076. The independent four-coordinate verifier compares the four balanced field coordinates, two pressure contrasts, scale at every certified state, including the 2050, 2053 and 2063 outputs. There is no rounding, prefix replay, runtime widening, full fraction, or feedback to the candidate.

## Acquisition, not a guess

For source family d=(1+h,−1,−h), J=0, with real deviations inside the positive small-data ball and h divisible by 11^cap in the p-adic read, the initial momentum vanishes structurally and d1 is known. The new observation is the next digit of d0. The previous [source alias](../step-2063-source-alias/README.md) proves it cannot be derived from the old capped source packet. All 11 values of this digit are independently tested as initial representative states with the chart's full source enclosure. Every resulting chart certifies through 2075. At output 2063, relative to digit zero, the lower requested digits are identical and the last digit of (d0,d1,J0,J1,g0−g2,g1−g2) changes by d·(4,9,0,9,9,0) modulo 11, where d is the added digit. This shows sufficiency uniformly across these source residue classes; it does not generalize to arbitrary sources lacking the structural zero-J initialization.

## Budget and the next obstruction

Price the persistent residue payload using four cap-wide center coordinates, two cap-wide pressure contrasts and a padded four-by-four shape. It costs 6·cap+16·shape base-11 digits: 1576→1566 for the small profile, 2404→2394 for the large. The replay packs and unpacks those slots before each attempted update and checks that every integer round-trips. Rounded up to whole bytes, the payloads are 682→678 and 1040→1036 bytes, before unchanged public tags and separately from temporary work, Python objects and execution time. This is a declared packed representation budget, not a measured memory benchmark. The older per-coordinate caps are not preserved.

At input 2075 the pressure pole is on plane 1, with depth one and all momenta units. The exact local input alternative obtained by adding 11^w·(1,328,1054,331) is in the same complete carried packet, preserves the valuation branch, and changes the next requested last digits by (4,3,7,0,0,4) in the above observable order. Lower digits agree. The same result holds at w=6 and w=144; the other stored generator gives the zero direction in this test. Thus the new refusal is a local ambiguity in the carried enclosure, not just a conservative threshold. As before, the pair can be realized as positive local states by a large common real denominator congruent to one modulo all the checked powers. This does not prove failure of the one exact seed or rule out a different packet.

## Reproduction

Use the [pinned chart](../../prime-observables/bundle/chart.py), blob 9b4c99dc086acca080edde42d8563a7e9924dd35. From this directory run `python3 -IB replay.py ../../prime-observables/bundle` and compare `receipt.jsonl`; `node portable.cjs` independently reproduces the 2×2 allocation test. Replay reports direct verification, the 2×2 allocation test, all eleven source digit classes, and both new boundary aliases. See the [separate reflected result](../reflected-projective/README.md) for the all-depth ratio, not absolute pressure.
