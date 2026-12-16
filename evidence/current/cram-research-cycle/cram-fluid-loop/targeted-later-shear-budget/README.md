# Targeted exact later shear: 312 output digits, down from 626

Use the same eight-plane t=1/2 grouped shape and authenticated source family as the [earlier 626-digit certificate](../later-lane-real-shear/README.md). Same positive real bounds, no endpoint-derived prior. Reconstructed only the desired scalar's two integer coordinates, not the rest of the trajectory or any later physical fractions.

## Rooted denominator residue, not endpoint rational reconstruction

Reuse (L_2[j]), (F_i=6\operatorname{lcm}(L_2[j]:j\in G_i)) for the three t3 source cells (i=0,1,2), the reflected source sets (G_0=\{0,1\},G_1=\{0,1,2\},G_2=\{1,2,3\}), the transverse-to-longitudinal denominator factor (C=16384), and the independently source-derived upper bound (L_4^{\max}) from the preceding certificate. These depend on known physical input and rational inequalities, not the held-out real interval. For each admitted exact physical state, the following positive integer expressions exist:
```
a2[j] = L2[j] · rho2[j]
L3[i] = F[i] · product(a2[j] : j in G_i)
a3[i] = L3[i] · rho3[i]
K4 = (6 · lcm(F_i) · product(a2 over union)) · product(a3[i])
A4 = K4 · rho4[1]
Y4 = C · K4 · Jy4[1]
```
Local grouped emission denominators divide (6L_s A_s) for the two longitudinal fields and (6C L_s A_s) for the transverse field. Thus L3[i] clears its designated source fields, and (K_4) clears plane+1 because (lcm(L_3[i])) divides (lcm(F_i)\prod_j a_2[j]). Positivity gives (K_4>0) and (K_4\le L_4^{\max}), the same bound used by the 626-digit certificate. Compute the entire auxiliary chain **in the output residue ring**, at the actual physical time each named moment becomes available. Four a2 slots, one joint accumulator and a local scratch, then only the joint residue; modular folds never construct the integer late clearing denominator. No extra source access. For this positive grouped run scale tags are zero and all projected reads have ample lane width; the producer checks both guards.

Longitudinal bound (\rho\le R=10020) and transverse bound (|J_y|<1) give (0<A_4\le R L_4^{\max}), (|Y_4|< C L_4^{\max}). Once (M=11^w>\max(R L_4^{\max},2C L_4^{\max})), lift **only** A4 as a positive integer and Y4 as a signed integer. The desired S is (Y_4/[(C/8)A_4]), reduced by a gcd. No cross-product height inequality and no Euclidean rational reconstruction are needed; the common source-specific clearing factor is carried as a residue, which previously was not retained. This is additional intermediate computation, not additional source digits or a repair from an isolated same endpoint residue. It does not assert that wider modular ambiguity never occurs for other sources.

## Receipt and controls

* Declared minimum for this single-integer sufficient bound is **312** digits; 316 initialized gives post-update widths 314,313,313,312. The targeted shadow takes 25 modular products by direct count (4 A2 reads, 4 joint A2 products, 8 local products, 3 A3 reads, 3 joint A3 products, 3 scored reads); state-sized residue width falls from 630 initialization to 316. These are counts, not a process memory or timing claim.
* The 315-digit initialization fails the declared target-width gate (no alias proved). The earlier 629-initial/625-final quote remains an honest refusal under the earlier 626-digit cross-product condition, but the exact result is acquired with 629 initialized under the new rule, as well as 316.
* Both integer lifts have 1076 and 1073 bits before gcd; the final fraction is the same 593-/607-bit scalar. A separate 19-population run matches all 48 grouped coordinates at the 312 certified digits after scale-1 alignment. Independently directed real intervals enclose the exact reconstructed scalar. Neither reference supplies any producer digit. The earlier source-lattice off-lattice alias remains excluded; here the improvement is preservation and use of authenticated intermediate residue information, not a broader source assumption.
* No continuum, wider-grid, other-time, or minimum-possible-width claim.


Run `node replay.cjs` and compare [receipt.json](receipt.json).
