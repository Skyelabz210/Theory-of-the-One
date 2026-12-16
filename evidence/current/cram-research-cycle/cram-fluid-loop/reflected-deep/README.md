# Exact reflected prime-11 pressure through changing pole depth

The [prime-29 chart](../reflected-pressure/README.md) retains an extra normalized source digit across simple poles. This follow-up implements its variable-depth version on the exact reflection-symmetric three-plane seed `d=(2,−1,−1), J=(0,0,0)`, background 10,000. The equations and physical trajectory are unchanged. This is not the nonsymmetric step-2063 fixture, not an equal-total-memory comparison, and not a continuum or global Navier–Stokes claim.

| Maximum source lane width / requested output | Ordinary per-pole debit first refusal | Graded chart last certified output | Graded chart first refusal | Passed poles by depth 1 / 2 / 3 |
|---|---:|---:|---:|---:|
| 32 / 6 | 75 | 764 | 765 | 230 / 21 / 2 |
| 48 / 12 | 105 | 1061 | 1062 | 320 / 29 / 3 |

The ordinary debit comparison charges the entire depth r at each pole starting from the same maximum digit width; it is not the uploaded center-and-shape chart. The graded candidate uses separate amplitude and normalized registers and never increases the declared maximum width. This comparison is in base-11 source digits and certified steps, not total memory, speed, or floating-point accuracy.

## Source-width invariant

Write the reflected physical coordinates at the current public scale as `x=aX, j=aJ`, with a a unit. Let `lambda=b_e/a`. Carry the authentic amplitude at width w, and (X,J,lambda) at width k≥w. The raw startup uses exact a=1; the first J is structurally zero, so the initial density nonunit does not require any inverse. Between true poles the normalized side density `lambda−X` is a unit, so the ordinary normalized update preserves both widths.

At a paired pole of exact depth r, J is a unit and the integer bump is `B=11^r`. The needed side pressure and exact sum are

    g = a*J² / (2*((lambda−X)/B)),
    S = x_plus+j_plus = B*a*(X−J).

Use the exact quotient of the declared residue by B. The new amplitude `a_plus=S/2+g` is a unit and is known at width `w_plus=min(w,k−r)`. The normalized coordinates reset to

    X_plus = 1,
    J_plus = −1 + S/a_plus,
    lambda_plus = b_(e+r)/a_plus.

Both numerators in the normalized reads are divisible by B; the new background has valuation at least r. Therefore neither needs an amplitude inverse beyond w_plus to generate the next normalized width `k_plus=min(cap,w_plus+r)`. No later register contains extra unobserved high digits. The two widths move independently and may only ask for data certified by this recurrence. Once the first pole initializes the chart, the amplitude width loss on a pole is at most the positive rise in depth beyond the preceding pole's reserve, rather than the full depth on each collision. Here the exact conservative reference uses the same local equations directly in four coordinates with 670 initial digits, but does not feed the candidate.

## Replay and the exact first obstruction

Run `node replay.cjs`. Two runs check 1,825 pressure fluxes, 1,827 scale readings and 7,308 field coordinates with no mismatches on admitted steps. The 48-digit case passes depth-three poles at inputs 104, 467 and 830. Those times are finite observations, not a depth-three clock theorem. Total mass and momentum at every step follow from the exact reflected balanced coordinates; positivity is the [existing small-data bound](../../prime-observables/prime-orbits/README.md) for this exact trajectory. There is no rounding, rewind, full fraction or widened reference feedback.

At both first refusals there is a depth-two pole following a one-digit reserve. Input widths (w,k) are (6,7) and (12,13); the next pressure widths are exactly 5 and 11 on the admitted source fiber. Perturb `lambda−X` by `11^k`, leaving the whole stored packet, the amplitude, J and the pole-depth tag unchanged. Dividing by `11^2` gives unit denominators whose difference has valuation `k−2`; since J and a are units, the inverse difference has precisely that valuation too. Thus the next requested last pressure digit is not determined by this packet. The exact replay checks the two differing flux values at each refusal. This is a local observation alias, not two trajectories from the same exact initial pulse. To pass it, a different packet must retain another authentic source digit before it is consumed.

The separate nonsymmetric step-2063 selector remains open. Do not promote this result to its source fiber.
