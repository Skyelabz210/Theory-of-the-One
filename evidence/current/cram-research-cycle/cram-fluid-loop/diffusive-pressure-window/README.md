# Taylor–Green pressure: fixed-window and stress readouts

Same source and viscosity ν=1/48 as [the pressure-bearing benchmark](../diffusive-taylor-green/README.md). No change to the stepper, mesh family, observation window [1/8,1/4], or the vorticity checks at the two ends. The 64² run uses the exact nine-group real stencil; the lane comparison is through 32².

## Replay

```sh
for variant in baseline prepared continuity; do
  node pressure-window.cjs "$variant" 8 16 32 64
  CRAM_SPLIT_PRIME=second node pressure-window.cjs "$variant" 8 16 32
done
node prime11-launch-control.cjs
```

The first command for each variant also verifies the first split ring, modulo 998244353³, through 32²; the second verifies modulo 2013265921³. These are exact modular comparisons of the grouped stream with the full 19-population stream and a second trigonometric identity at all 24 window samples per variant/ring. The real comparator uses directed 260-bit dyadic intervals, separately from the lane arithmetic. Decimal summaries are display only. Integral scores are integrated squared **piecewise-linear interpolants of signed sampled errors**; peaks are over every sampled time. Neither is an enclosure of the unsampled scheme or of all-grid convergence.

## Readouts

1. **Density pressure:** take the inner product of lattice density minus its mean with cos(2X)+cos(2Y), in the normalization that gives the exact continuum point contrast on this solution.
2. **Velocity-stress pressure:** the incompressible pressure equation is Δp = −∂ᵢ∂ⱼ(uᵢuⱼ). On an x-only nonzero mode the Laplacian multiplier cancels the two x derivatives, so the pressure coefficient is the negative of the uₓ² coefficient; similarly for a y-only mode. In this fixture the resulting contrast is −4 times the grid mean of uₓ² cos(2X)+uᵧ² cos(2Y), with physical velocity u=(N/8)J/ρ. In the modular check the common nonzero scale (N/8)² is omitted on both sides, and the real score includes it. This is a diagnostic from the evolving velocity, not a replacement collision law, analytic pressure fitting, or a primal read directly from one finite residue. No analytic answer goes into the read; the known exact pressure is only the independent scoring reference.

## Initialization control and prime-11 seam

The original exploratory replay called its correction the continuity formula but omitted a factor of sin θ in the amplitude. Both versions are retained that differ from the unmodified baseline. Add a sin(2X) and a sin(2Y) to the launch momenta with θ=4π/N and unchanged density:

- `baseline`: a=0.
- `prepared`: a=1/[4N²(1+cos θ)], the original replay.
- `continuity`: a=sin θ/[4N²(1+cos θ)], the stated source-derived correction.

The momentum changes have zero spatial mean. The linear part of the mass stream changes by −a sin θ cos(2X)−a sin θ cos(2Y). For `continuity` this is −(1−cos θ)/(4N²) times the axial profile, since sin² θ=(1−cos θ)(1+cos θ). The full nonlinear flux also changes, so this algebra does not predict the pressure-window score. Collision conserves total mass and momentum by the stencil moments; the real comparator checks all outgoing populations have positive lower endpoints.

At N=8, sin θ=1, so the two nonzero corrections agree. At all 16 original prime-11 poles ρ=253/256, with valuation one. Baseline J=ρu is divisible by 11 in that chart. The correction supplies one nonzero coordinate ±1/256, hence Jₓ²+Jᵧ² is a unit. The rest equilibrium f₀=ρ/3−(Jₓ²+Jᵧ²)/(2ρ) has valuation −1 and 11f₀≡9 (mod 11) on all 16 sites. This is a true integral-chart representation failure at launch, not a proof against a scaled chart or an admissible alternative initializer.

## Verified results

| Launch | Grid | Density peak | Density integrated square | Stress peak | Stress integrated square |
|---|---:|---:|---:|---:|---:|
| baseline | 8 | 6.919146e-3 | 4.647876e-6 | 2.653856e-4 | 3.383219e-9 |
| baseline | 16 | 3.595723e-3 | 7.873720e-7 | 5.340285e-5 | 1.972403e-10 |
| baseline | 32 | 8.004438e-4 | 3.639956e-8 | 1.277439e-5 | 1.351077e-11 |
| baseline | 64 | 6.289243e-4 | 1.791253e-8 | 3.080541e-6 | 8.138077e-13 |
| prepared | 8 | 3.493064e-3 | 5.127103e-7 | 2.942662e-4 | 2.877566e-9 |
| prepared | 16 | 1.812535e-3 | 2.245074e-7 | 5.179230e-5 | 2.171878e-10 |
| prepared | 32 | 2.009531e-3 | 2.277870e-7 | 1.340980e-5 | 1.219994e-11 |
| prepared | 64 | 2.294138e-3 | 2.791874e-7 | 3.247098e-6 | 8.027047e-13 |
| continuity | 8 | 3.493064e-3 | 5.127103e-7 | 2.942662e-4 | 2.877566e-9 |
| continuity | 16 | 1.710486e-3 | 3.095483e-7 | 5.226424e-5 | 2.111325e-10 |
| continuity | 32 | 5.224347e-4 | 6.937373e-9 | 1.301750e-5 | 1.296734e-11 |
| continuity | 64 | 1.164970e-4 | 5.625435e-10 | 3.113029e-6 | 8.109814e-13 |

Directed interval separation verifies the baseline density-pressure rebounds at the two previously selected endpoints, while its sampled peak and integrated square decrease on every grid doubling. The original prepared correction improves both density scores on 8² and 16² but worsens both on 32² and 64². The corrected continuity launch improves both scores over baseline on every tested mesh, and both scores strictly decrease on every doubling. At 64² the corrected peak is about 5.4× smaller and the integrated square about 32× smaller than baseline. The pressure-stress scores and endpoint vorticity errors decrease on each doubling for all three launches. The original integral prime-11 chart still cannot run either nonzero launch on 8². No causal isolation of the baseline individual-time rebound, all-grid rate, lane-only real certificate, or general NS result follows. Run `node verify-receipt.cjs` to check the key strict inequalities using the stored integer interval endpoints.

## Next pressure-bearing source

Use a=(1,2), b=(2,1), a⊥=(2,−1), b⊥=(1,−2), and
`u=ε [a⊥ sin(2π a·x)+b⊥ sin(2π b·x)] exp(−20π²νt)`.
The two stream-function modes share a Laplacian eigenvalue, so their vorticity is proportional to the stream function and the vorticity advection vanishes. The mean-zero pressure has only the modes a+b=(3,3) and a−b=(−1,1); their cosine coefficients are respectively −ε²/2 and −9ε²/2 times exp(−40π²νt). Indeed, the two dyadic cross terms yield (q·a⊥)(q·b⊥) with opposite signs at the sum and difference modes. Each original single-mode velocity is orthogonal to its own wavevector so its self term contributes no pressure. The old axial read correctly gives zero but misses both actual pressure modes. This source forces the next experiment to test the complete tensor contraction, including the off-diagonal stress, and distinguish exact phase observability from a physically accurate real pressure read. No time evolution with this source is claimed here.
