# Diffusive refinement: exact phase lanes and a real heat-shear bound

## Fixed physical input and viscosity

On the unit periodic interval take density 1, zero longitudinal momentum, and transverse velocity u(x)=cos(2πx)/10. Full-relaxation planar D3Q19 preserves density and longitudinal momentum exactly in this pure transverse sector. With x-speed groups s=−1,0,+1, the emitted transverse moments are (1/6,2/3,1/6) times u. The streamed velocity therefore satisfies

    u_i' = (u_(i−1) + 4u_i + u_(i+1))/6 .

The stencil preserves the sum and is a convex average, so |u|≤1/10 at every collision. The full equilibrium factor is bounded below by 1−3/10−3/200=137/200; every population remains positive. Set h=1/N and Δt=8h², giving nominal and limiting diffusivity (1/6)h²/Δt=1/48. Pressure is constant in this fixture; these are shear results, not a nonconstant pressure benchmark.

## Residue-native phase, no rounding

For each N=8,16,32,64, represent the phase symbol z exactly with z^(N/2)=−1. The represented cosine is (z^i+z^(−i))/20. The exact multiplier in this cyclotomic ring is λ=(4+z+z^(−1))/6. The two modular lanes are fixed at four digits per coefficient over 11 and 17; the number of coefficient slots per cell is explicitly N/2, not constant across meshes. The denominators 6 and 20 are units in both lanes. No real value is rounded to create a state. Direct streaming in the phase ring and the spectral multiplier agree on 480 complete site/lane comparisons at T=1/4 and T=1/2. Exact conservation is checked at every step. A single injected output-coefficient error +11^4 is deliberately invisible to the primary lane but detected by the independent mod-17 sister. This is a specified fault control, not generic correction. Real analytic intervals never feed back to either lane.

## Certified real comparison

Read the signed centered shear at x=1/4. Its magnitude is \(D_h(T)= (N/10)\sin(2π/N)\lambda^{T N²/8}\), comparing to the negative derivative of the exact heat solution of magnitude \(D(T)=(2π/10)\exp(-4π²T/48)\). Here λ is evaluated at the real cyclotomic embedding for this argument only.

Let θ=2π/N and y=θ²/6. The real multiplier and exp(−y) are both in [1−y,1−y+θ⁴/72] and both in [0,1], by Taylor bounds on this range. Telescoping powers gives \(|\lambda^n-e^{-ny}|≤nθ⁴/72\); also \(|N\sin θ−2π|≤Nθ³/6\). For T≤1/2 at matched integer steps, together these give

    |D_h(T)−D(T)| ≤ N^−2 [(2π)^3/60 + T(2π)^5/5760] < 5/N².

The exact dyadic interval replay uses Machin's π identity and alternating Taylor bounds, independently of the modular lanes. At N=64 the absolute shear errors are below 0.000822 at T=1/4 and 0.000669 at T=1/2. Every doubling reduces the certified error by a factor between 3 and 5. The result does not need to convert the finite residue packet to a real number: the exact source and symbolic stencil identity support the real enclosure directly.

**Acoustic control.** Switching back to Δt=1/N does not give this heat behavior by merely tuning the nominal viscosity. With equilibrium initial populations, the first update is independent of the relaxation parameter. Its initial acoustic decay slope at x=0 has magnitude N(1−λ)/10≤(2π)^2/(60N), which tends to zero, whereas the heat slope has magnitude π²/120. The replay bounds the acoustic slope below half the heat slope for N≥16, consistent with the [separate transport-relaxation limit](../planar-fixed-viscosity/README.md#scope-control-acoustic-pure-shear).

Run `node replay.cjs` and compare [receipt.json](receipt.json). Classical proof and exact finite arithmetic; neither a general hydrodynamic limit nor a Lean proof.
