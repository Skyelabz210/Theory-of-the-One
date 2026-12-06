# Full-width observations across the nonsymmetric triple pole

The [verified shear window](../step-2112-shear-window/README.md) already establishes the sharp 5/143-digit widths of 11S at output 2111 and S at output 2112. This follow-up uses the same original input packet, with no added source observation, and verifies three additional discrete observables at the original 6/144 digits:

| Read | Output | Small-profile residue modulo 11⁶ |
|---|---:|---:|
| Velocity second difference 2u0−u1−u2 | 2112 | 327792 |
| Scaled density deviation d1 | 2112 | 894464 |
| Plane-2 velocity u2 | 2113 | 302210 |

The last digit at this width is fixed; the next digit takes all eleven possible values in each profile for each read. Neither the full state nor the underlying physical trajectory is recovered exactly from these scalar outputs.

## Whole-packet statement

Let w=6 or 144. At input 2109, the complete old-packet ambiguity modulo 11^(w+1) is λ(1,−2,−1,0) in (d0,d1,J0,J1), with λ divisible by 11^(w−1). Retain the existing compensated reads in working residues modulo 11^(w+1); the missing digits of the pressure coordinate can be set to zero for an arbitrary representative, not as a state estimate. In the next two unit-density collisions, quadratic remainders vanish mod 11^(w+1). The successive state directions modulo 121 are (61,120,62,0) and (88,66,32,0), computed from exact derivatives of the pinned update. In particular the second density direction is zero modulo 11. All packet members enter the triple depth-one pole on the same valuation branch.

Retaining the second direction modulo 121 lets us divide its three density changes by exactly 11 before evaluating the pressure derivatives. Their resulting direction is (8,6,8) mod 11; the momentum direction is (10,0,1). Thus the three pressure derivatives normalized at the common bump are (6,0,5) and the outgoing state direction is (4,0,5,1) modulo 11. The linear transport contribution has a factor of 11 and does not enter that derivative. Input errors above the declared width are still zero modulo 11^w after the single division. Quadratic remainders of the normalized perturbations are divisible by 11^(2(w−1)), so the derivatives apply to the whole packet, not only to the tested alternatives.

At output 2112, d1 has zero derivative and (u0,u1,u2) has direction (6,10,2), yielding 2·6−10−2=0 for the second difference. One more unit collision gives state direction (2,7,10,9) and velocity direction (9,10,0), giving zero for u2 at output 2113. The unchanged adjacent-plane difference is retained at its earlier, lower width as a control.

Run `node replay.cjs` and compare [receipt.json](receipt.json). The producer computes before the exact controls. The independent source replay and 127 alternative/control representatives in each profile agree at certified widths. The first same-packet pair changes the first unresolved digit by (2,1,6) for the three additional reads. Classical plus exact computation; no Lean or continuum claim.
