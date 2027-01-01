# Einstein's lambda on the star torus 36 x 37 x 73

> **Control run.** This record uses the earlier star-lift object, the trays 36, 37 and 73 as three directions. The corrected object is the shell with both of its flanks (record of 29 December, sections 23 to 25). These results are kept as the control that the run on the corrected lift, `evidence/current/cone-lift-lambda-2026-12-30` (pull request 39), is compared with.

30 December 2026. Exact whole numbers and rationals throughout. Readings and predictions marked "mine" are Claude's.

## Results first

1. **The equation holds at every site.** (L - lambda) phi = delta_0 with lambda = 1/V holds at 97,236 of 97,236 sites, each one a written source loaded on the Safe Basis and read through the trays. So do the background form L G = delta_0 - 1/V, the flux law on 417 boxes, and L(phi - G) = lambda psi.
2. **The potentials and pulls are proved without a cosine or pi.** A whole-number candidate is judged by its own residual, which bounds its distance from the true field below 1 part in 10^31. It meets all 51 pulls printed in the 29 December record to the ninth decimal, by a separate route.
3. **The three unequal sides act as a tide.** Exchange two axes and subtract: the source cancels, and what is left is a source-free field whose nearest image sits 36 steps away. One number read at the first step, 0.000006158, predicted that the long axis first carries more than half of the pull at half-side 13. It does: 47.6 per cent at 12, 52.0 per cent at 13.
4. **Lambda takes a small, growing share.** phi pulls less than G on every axis at r = 0 to 16. On the long axis that is 2.6 parts per million less at r = 0 and 1,152 at r = 16.
5. **The gradual multiple pulls the beam in.** 27 -> 28 moves the record's beam toward the disc: +0.032, +0.165, +0.299 steps on the screens x = 70, 85, 100. The abrupt 1 -> 2 gave -0.091, -0.452, -2.607. 27 -> 26 moves it away.
6. **The source's own potential, used as the weight, pulls light toward the source.** On the torus the push is +10,756.73 millionths of the forward momentum at offset 7, exactly opposite on the other side, exactly 0 on a uniform weight, with the energy exactly the same throughout.

## 1. The corrected pass

L is the sum of the neighbours minus 2d times the site, so its levels are -mu with mu >= 0. The pass's script runs whole: every check True, preregistration sha256 `b9a3ab015a94ed90d48f4ff5417625434f71117353ac30f1ad2a9e520c96883f`.

- **Test 3 holds.** An integer matrix has a monic integer characteristic polynomial, so a rational level is a whole number, and 1/V is never one. On this torus more is true: the lowest nonzero mu is at least 1/444, from the ring of 73's own closed form ((73^2 - 1)/12 = 444), and 1/97,236 is below it.
- **Test 4, with its two formulas written out again.** With psi = phi - mean phi, mean phi = -1/(V lambda), the k-th mode gives
  - psi_k = -1/(V (mu_k + lambda)) and G_k = -1/(V mu_k), so psi_k / G_k = mu_k/(mu_k + lambda);
  - psi_k - G_k = lambda/(V mu_k (mu_k + lambda)).

  Both hold on all 97,235 nonzero modes.
- **Test 5, the flank congruence: one sign.** Both flanks give ML - I on the right: M(L - cI) = ML - I mod (cM - 1), and M(L + cI) = ML - I mod (cM + 1), because Mc = -1 there. The pass had ML + I on the upper flank. 12 of 12 cases, M = 36 and 30030, c = 1, 2, 3.
- **Test 5, the rational lambda: the certificate is about -c.** With lambda = +c the operator L - cI is one-signed on every tray, since every level is -(mu + c). With lambda = -c it has both signs up to a turning point, and that point depends on the number of directions:

| Tray | both signs | all positive | singular |
|---|---|---|---|
| ring (V = 36c -+ 1) | c = 1, 2, 3 | c = 4, 5 | none at these V; on other rings when 6, 4, 3, 2 divides V, c = 1..4 |
| 36 x 37 x 73 | c = 1..11 | c = 12, 13 | c = 1, 2, 3, 4, with 2, 2, 2, 1 null modes |

  The reason: the highest mu on the torus is 11.990943207, just under 12. The null modes all come from tray 36: a level is a sum of three real cyclotomic numbers of conductors 36, 37 and 73, so it is whole only if each part is, and 37 and 73 offer only the zero mode.
- **Test 6 holds.** The wave-law factorization holds as a polynomial identity for M = 2..200 and at 30030.

## 2. The torus: identities and sizes

| Claim | Kind | Settled by | Result |
|---|---|---|---|
| (L - lambda) phi = delta_0; L G = delta_0 - 1/V | identity | two judge fields, 97,236 written sources each | every site |
| mean phi = -1; L(phi - G) = lambda psi | identity | same | every site; phi - G is not constant |
| summed over two axes, G and phi are the ring's own fields | identity | same, against separate rational solves | 146 of 146 each; the ring at lambda = 1/N meets 0 |
| flux out of a box | identity | 17 cubes and 400 random boxes | 417 of 417 for each field |
| exchanged-axes field is source-free up to its images | identity | 59,049 integer sites | exceptions equal the predicted image set |
| pull at a point, share per axis, isotropy, phi against G | size | whole-number certificate | tables below |
| signs of L + c | size | enclosed levels | c = 12 is the turn |

**Why the identities are exact.** Each mode e_k of the torus has L e_k = -mu_k e_k with mu_k >= 0, so mu_k + lambda > 0 and phi = -(1/V) sum e_k/(mu_k + lambda) exists and is the only solution. Then (L - lambda) phi = (1/V) sum e_k = delta_0, over the rationals. The two fields check the program and the machine's reads against that; they are not what the identity rests on.

**The machine path.** Primary {2, 3, 5, 7, 11, 13}, address 30030. Flanks 30029 and 30031; K read by one subtraction on each, the two agreeing on every source. Star trays 36 (shares 6 with the primary), 37, 73, and the standard seven sisters, which hook all six lanes. The addresses on 36, 37 and 73 come from the address and K by transduction and equal the trays' own readings on 97,236 of 97,236 sources. A step on one tray (2701, 2628, 91908) is a new source read on its own; it moved one tray and rested the others on 20,000 of 20,000. The four controls refused: T05, T08b, O8, T03f.

**The certificate.** For phi: where the error is largest, L(error) <= 0, so |error| <= V max|residual|. For G: 1/mu <= 444, so |error| <= 444 sqrt(V) max|residual|. The candidate comes from conjugate gradients in whole numbers. How it was found does not matter: moving one site makes the certificate fall from 10^-31 to 10^-14.

```
G at the source: -0.248796272583356801715469 ; phi at the source: -1.248788564091370286400114
```

### 2.1 Pull through the faces of the cube of half-side r

| r | across 36 | across 37 | across 73 | share of 73 | (73 less 36) over box share |
|---|---|---|---|---|---|
| 1 | 0.3331228 | 0.3331441 | 0.3334554 | 0.333548 | 1.197639 |
| 4 | 0.3276523 | 0.3282264 | 0.3366240 | 0.339167 | 1.196670 |
| 8 | 0.2952486 | 0.2990279 | 0.3551970 | 0.374099 | 1.186475 |
| 12 | 0.2144709 | 0.2255239 | 0.3993137 | 0.475765 | 1.150296 |
| 13 | 0.1847832 | 0.1982183 | 0.4145734 | 0.519792 | 1.135187 |
| 17 | 0.0246580 | 0.0481265 | 0.4862780 | 0.869810 | 1.046906 |

The three faces add up to 1 - (2r+1)^3/V at every r. Near the source the pull is even to one part in a thousand; the split then grows with the box's volume.

**Why (mine; proof).** Read G on integer coordinates. G(x,y,z) and G(z,y,x) carry the same source at 0 and the same background, so L of their difference is 0, the source site included, until an image of one ordering appears that the other lacks: (36,0,0) first. Near the source such a field starts as a multiple of x^2 - z^2. Its pull along an axis is a multiple of 2r + 1, and its flux a multiple of the volume. The pull at points shows it: (F73 - F36) V/(2r + 1) is 0.5988 at r = 0 and 0.6160 at r = 8.

### 2.2 Same distance, different direction

Spread of the potential over all sites at distance d, as a share of 1/(4 pi d):

| d | 3 | 5 | 7 | 9 | 11 | 13 | 15 | 17 |
|---|---|---|---|---|---|---|---|---|
| spread | 0.0533 | 0.0192 | 0.0268 | 0.0573 | 0.1055 | 0.1766 | 0.2765 | 0.4132 |
| from exchanging axes | 0.0021 | 0.0097 | 0.0268 | 0.0573 | 0.1055 | 0.1766 | 0.2765 | 0.4132 |

Two causes, and they cross between d = 5 and 7: the lattice's grain, which fades with distance, and the tide, which grows.

### 2.3 phi against G

The gap is the pull of G less the pull of phi, times V.

| r | on 36 | on 37 | on 73 | parts per million of the pull on 73 |
|---|---|---|---|---|
| 0 | 0.041039 | 0.041077 | 0.042278 | 2.6 |
| 1 | 0.040694 | 0.040808 | 0.044405 | 10.6 |
| 4 | 0.030593 | 0.030929 | 0.041586 | 101.7 |
| 8 | 0.021399 | 0.022008 | 0.041424 | 370.2 |
| 16 | 0.003396 | 0.004438 | 0.037331 | 1152.2 |

At the source it sits near 1/(8 pi) = 0.039789, the open-space value (mine). Two of my predictions missed here, and each led to a missing term, tested on tori that were not used to find it:

- **The gap has a tide of its own.** It differs between axes by more than the 5 per cent I allowed. L(psi - G) = lambda psi, so the first tide is its source, and L of (x^4 - z^4)/12 is exactly x^2 - z^2. With that term added, (gap73 - gap36)/(2r + 1) stays within 1.06 per cent of its first value to r = 8 (4.9 without it). On 24 x 25 x 49: 1.02. On 18 x 37 x 61: 2.07, against the 2 I had set.
- **The first step.** The averaged gap changes from r = 0 to 1 by a constant of the lattice less a third of G(0). The sum rise + G(0)/3 is -0.082428, -0.082436, -0.082445, -0.082427, -0.082429 on five tori.

## 3. Lensing

### 3.1 The record's beam, with the step made gradual

The set-up is section 26.5's, unchanged; this program gives its three numbers -0.090, -0.451, -2.606. Plus means toward the disc (radius 7, 9 above the axis).

| multiple, outside -> inside | x = 70 | x = 85 | x = 100 |
|---|---|---|---|
| 1 -> 2 | -0.090617 | -0.451950 | -2.606985 |
| 2 -> 3 | +0.318886 | +0.905021 | +0.731728 |
| 4 -> 5 | +0.200527 | +0.847092 | +1.264058 |
| 8 -> 9 | +0.099590 | +0.509404 | +0.874412 |
| 27 -> 28 | +0.032138 | +0.165245 | +0.299372 |
| 27 -> 26 | -0.027343 | -0.175128 | -0.319704 |

The mirrored disc gives exactly the opposite, and no disc gives exactly 0. At 18 and 27 the displacement times the outer multiple has settled: +7.89 and +8.08 at x = 100.

**Why the doubling pushed away.** At a fixed frequency w the law is exactly (four neighbours) - 4 phi = -16 sin^2(c w/2) phi. That is a still medium whose index is about the ratio of the multiples, so the ratio is what counts. With 12 outside, x = 100 turns away between inner 19 and 20, x = 85 between 21 and 22, and x = 70 between 24 and 30. The farthest screen turns first: light bent hard crosses over and spreads before it gets there. A rise to the same doubling made gradually, 12 to 24 toward the centre, goes toward the disc on every screen (+0.322, +0.440, +0.322 at radius 7).

### 3.2 A hill 27 + floor(27/r)

Toward on every screen at offsets 9, 14 and 18. At 24 and 30 the screen x = 100 reads -0.317 and -1.601, which missed my prediction. A screen counts only the light that reaches it, so the follow-up counted all of it by its exact momentum: the push is toward the hill at every offset, +41,738, +75,519, +88,225, +86,979 and +67,502 millionths at 9, 14, 18, 24, 30.

### 3.3 The weight taken from the source's potential, on the torus

Each step between x and y has weight (1/4)(1 - a(h(x) + h(y))), h = -G from section 2, and a packet runs along the 73 axis past the source. Push in millionths of the forward momentum:

| run | push |
|---|---|
| a = 1, offset 5, 7, 9, 11 on axis 36 | +9,534.42, +10,756.73, +10,435.91, +8,939.07 |
| offset 7 on axis 37 | +10,997.57 |
| offset -7 | exactly opposite in space, so toward again |
| a = 1/2, offset 7 | +5,340.86 |
| a = -1 (faster near the source) | -10,370.52 |
| uniform weight; offset 0 | 0 exactly; 0 exactly |

- **The dip at offset 5** missed my prediction that the push falls with distance. The packet is as wide as the offset, so 24 per cent of it passes on the far side of the source and is pushed back. Divided by the one-sided share, the push falls: 18,355, 16,730, 15,195, 13,903.
- **With lambda in the weight.** Taking h from psi instead of G gives +10,763.435 against +10,766.232, that is 260 millionths less. Lambda = 1/V leaves the lensing in place and weakens it slightly.

## 4. Friction, and the test each point leads to

| Node | Point | Test | Pass |
|---|---|---|---|
| T1 | The strength a is set by hand; the shape is the source's own | read a from the carry's field through the two flanks at each site, no constant put in, then rerun 3.3 | toward, mirror exact, no hand-set number |
| T2 | The torus is open in three directions only to half-side 17, and the push has no clear law in the offset yet | the same run on larger star shells, 72 x 73 x 145 first, packet narrower than the offset | push times offset steady over a preregistered range |
| T3 | The same weight should move matter as it moves light | section 32.6's two-flank walk on this torus with its coin from the same h | the ratio of the two falls fixed in advance |
| T4 | The lens reads K at multiples 27 and 28, but the beam itself ran on the grid | seat the 27 and 28 shells' flanks as sisters and run 3.1 through them | the same exact numbers |
| T5 | On 18 x 37 x 61 the corrected tide term leaves 2.07 per cent against 2 | add the next source-free term, of order 4, and predict a fourth torus | within 1 per cent |
| T6 | Lambda = 1/V is chosen by V here | find the machine equation that selects it (record node N-lambda) | an equation with one solution |

## 5. How it was run

- **Preregistration.** Every script prints its text and sha256 before its results. Predictions that failed as written: two in section 2.3 with three follow-up misses, one in 3.1 (at ratio 2 the nearest screen, x = 70, reads toward at 4 -> 8 and 8 -> 16), one in 3.2, one in 3.3.
- **One program error.** The first registered lensing run stopped on its own overflow guard. The field's scale assumed no multiple below the outer one, and 27 -> 26 has one. The scale now follows the smallest multiple. The text and its hash are unchanged, and the stopped log is kept. I saw the ladder's values in a diagnostic call between the two.
- **Where numbers are cut.** The certificate's candidate and the two weight tables (1/2^14, once) are cut to whole numbers when they are made; everything after is exact. In section 3.3 the amount taken off each weight is what is floored; flooring the weight itself gives +10,759.49 in place of +10,756.73 at offset 7. A table at 1/2^20 moves the push by 0.09 per cent. Printed decimals are views of exact fractions.
- **Judge fields.** 200111689 and 200403397, both 1 mod 97,236, drawn at random; inverses by extended Euclid.
