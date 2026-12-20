# Acoustic representation gate: the minimum quantum for a linear pressure fixture

Baseline: [grouped pressure candidate](../pressure-carry/README.md), revision `303f6560723a648eba33e2454fb0b87978292d8e`. Run `node replay.cjs`; `replay.txt` records the exact output. These are classical proofs with an independent integer replay, not Lean theorems.

Let the three outgoing group offsets be minus `q`, plus `q+J`, and stationary `d−2q−J`; let S shift an array by one (entry i comes from i−1), and Δ=S+S⁻¹−2I. Independent of how q is chosen, streaming gives

    d' = d + (S−I)J + Δq
    J' = SJ + (S−S⁻¹)q.

1. **Local parity.** Subtract to get d'−J'=d−J+2(S⁻¹−I)q. Each plane's (d−J) mod 2 is invariant, even for nonlinear q or changing the carry phase.
2. **Folded density mod 3.** If the period N is a multiple of three, sum planes by index mod 3. This commutes with S. In the folded module over F₃ let C=S−I. Then Δ=C²=I+S+S² and C³=0, so Cd'−Cd=C²J is the constant vector of total momentum. For zero total momentum mod 3 the folded differences cannot change.
3. **Separate even-row check.** On even rows the sum of (−1)ⁱJᵢ negates each step, since each moving group crosses parity and the stationary group has no longitudinal momentum. The obstruction above persists even on a three-plane row, where this alternating eigenmode is absent.

For d=(s,−s,0), J=0 on three planes, zero moments require both 2|s and 3|s, regardless of all quotient and carry choices permitted by the group rule. Conversely if 6|s, selecting q=(d−3J)/6 gives (d,J)=((s/2,−s/2,0),(s/6,s/6,−s/3)) at step 1, then zero at step 2. Both divisions are integral, so any initial per-plane carry in [0,6) gives the same quotient for those steps. This proves minimality for the exact **linear** fixture, not necessity of six for every input. A different grouping or population representation is outside the no-go result.

## Nonlinear negative control

At scale six and background b=60,000 the first step still matches exactly. At the second step the true nonlinear correction to the moving groups is the rational vector g=(1/120006,1/119994,1/30000). Thus the exact unrounded output is (Δg,(S−S⁻¹)g), with both components nonzero. The pinned polynomial/parking rule with zero initial carry instead yields zero integer moments at step two but retains positive parking residues. Zero integer moments are **not** zero physical reference and **not** proof of rest. In scaled counts the density and momentum residuals of the reference are strictly less than 1/15000 and 1/30000 respectively. The replay checks remainder subtraction on all four reconstruction lanes plus the holdout against direct integer division for both steps; it does not claim a replacement for the longer lane-streamed candidate run.

Next: use this gate to stop carry-phase searches that cannot reach the target; test nonlinear matched-time pressure along the same input under joint spatial and population-precision refinement.
