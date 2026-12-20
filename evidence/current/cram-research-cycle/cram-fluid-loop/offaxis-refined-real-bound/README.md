# Finer pressure: independently enclosed real values and an exact-lift gate

This follows the N=16, four-update stress read in [the packed quartic replay](../offaxis-refined-capacity/README.md). The exact two real values still have not been lifted from the lanes. This pass separates phase selection, real enclosure and exact value selection.

- [Independent separable reference](separable-real.md): real pressure and all four conjugates have directed no-feedback enclosures. The physical q− read alone is below −1/1000, while all alternatives are negative. The 96-bit source-derived enclosures contain the 260-bit full-population check on the physical phase. Neither reference steers the residue producer.
- [Conserved finite-read alias](energy-alias.md): the same base lattice words, all tested residue channels, pointwise kinetic energy, symmetry and arbitrarily narrow real interval allow distinct endpoint pressures, unless the exact source history or another height restriction is enforced.
- [Conditional exact-lift window](norm-window.md): across all four embeddings an algebraic norm gives a strict sufficient denominator condition for uniqueness. The current three primary periods give separate-denominator caps about 5.28×10⁵¹ and 3.43×10⁵¹ for the two modes. An independently authenticated common denominator has a different, larger cap. These are thresholds for a proof, not measured trajectory denominators.

- [Guarded quartic norm prefix](quartic-height.md): exact source-only signed norm reads at the first two collisions agree with the held-out stencil. The sharpened next norm certificate requests 26,098 digits and refuses under the declared 10,000-digit ceiling. This is not a lower bound on the actual reduced target denominator.

Run each `.cjs` module in this directory to replay the corresponding check; `node verify-receipt.cjs` cross-checks saved endpoints and strict windows. The two real enclosures use independent stencils and both speak to this one fixed source and time. The alias does not claim alternative histories from the fixed launch.
