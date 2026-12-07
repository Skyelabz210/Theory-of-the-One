# A single surviving pressure term fixes the next return, not the next reset

This is the balanced three-plane map at b=10,000. Its exact real update stays defined on all named seeds by the [positive small-data envelope](../../cram-fluid-loop/real-decay/README.md): the largest initial coordinate is at most 6, below b/100. The pole is a valuation deficit, not a physical singularity.

## Classical proof

Let a positive scale bump clear the biggest denominator deficit. Suppose exactly one of the three normalized pressure terms remains nonzero mod p. Rotate its plane to index zero and call the nonzero leading term g. All linear terms have the extra p factor from the bump. Thus leading density and momentum become

    d = (-2g,g,g),   J = (0,g,-g).

This step uses no exact reflection of the source; it is a consequence of the stencil coefficients. It creates the projective reflection slope z=-1 with scale exponent at least one. For p>5, while the three leading densities remain units, the mod-p map preserves that leading component and follows z→(1−z+z²)/(1−z−z²). A unit-leading trajectory passes each such step without a pressure pole. At the first infinite slope all three leading densities are zero and both side momenta are units; the side deficits are strictly positive, so this is a genuine next pole of the exact trajectory. Its arrival needs no higher digit. At p=11 the gap is three input steps; at p=29 it is ten. At p=13 the discriminant 5 is nonsquare, so once a single winner enters the unit reflection component no further poles occur, as long as the exact map is defined.

The next pressure terms need deeper digits: no claim about their surviving support follows from the leading reflection component alone. A central zero momentum digit can be outweighed by an even deeper density; the exact reflection constraint that makes that flux identically zero is unavailable on a general source.

## Exact controls

`node replay.cjs` repeats the five named seeds with 36 and 48 initial digits, recording real-admissible seed labels, all leading states and winners. The independent all-trajectory statement above is a classical proof, while these witness checks use the conservative scaled exact modular recurrence from the [previous return proof](../prime-orbits/README.md), never substituting a larger reading as an input to the smaller one.

| Prime | Balanced seed packet (d0,d1,J0,J1) | Single-winner input | Next pole input | Number of surviving terms there | Leading reflection after that pole |
|---|---|---:|---:|---:|---|
| 11 | (−3,−2,−3,−3) | 3 | 6 | 2 | No |
| 11 | (−3,−1,−2,−3) | 0 | 3 | 3 | Yes, with a different center |
| 29 | (−3,−2,−3,−3) | 0 | 10 | 2 | No |
| 29 | (−3,−1,−2,−1) | 17 | 27 | 3 | No |
| 13 | (−3,−2,−3,−3) | 0 | none | n/a | Preserved |

The two seeds at each of 11 and 29 share the same normalized leading reset state after rotating to the winning plane and dividing by the carried nonzero term. Their later surviving supports differ. This is a projective-leading ambiguity, **not** an alias of full source packets. A broad deterministic enumeration is included for exploration: first 180 certified examples per prime, after excluding candidates without a qualifying witness or with a width refusal, not probability data or a classification of the full four-coordinate dynamics. Run `node exploratory-panel.cjs` to reproduce this enumeration.
