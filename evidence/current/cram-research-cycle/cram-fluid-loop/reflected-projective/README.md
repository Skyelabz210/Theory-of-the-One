# Exact reflected pressure-to-momentum ratios at arbitrary pole depth

On the same [reflected three-plane seed](../reflected-reserve/README.md), the two-coordinate projective chart carries

    chi = side pressure contribution g / next scaled side momentum j'

with an unchanged declared precision. In both profiles it checked **50,000** successive outputs against independent homogeneous updates and a separate amplitude chart, including the first depth-five pole at input **21,521**. A same-width absolute-pressure chart requesting just one digit first refuses at output **1,557** (width 4) or **21,522** (width 5). At input 21,521 the two ratios are exactly −1 modulo 11⁴ and 11⁵. This is a physical ratio of outputs of the original update, not an assertion that the absolute pressure or full field is observable.

## Classical proof

At a current reflected scale write (x,j,b) for side density magnitude, side momentum, and scaled background, so the side density is b−x. After the first collision the exact values are x=j=1/2 and b=10000. At subsequent input times j is a unit in ℤ₁₁. Set u=x/j, v=b/j, D=v−u and F=(u−1)D−1. If B=11^r with r=v₁₁(D), the reflected update is

    g = Bj/(2D)
    x' = Bj(u−1)/2 + g
    j' = Bj(u−1)/2 − g
    b' = Bb.

The real small-data positivity bound makes the density nonzero. Cancel Bj/(2D) before observation:

    u' = 1 + 2/F,  v' = 2vD/F,  chi = 1/F = (u'−1)/2.

The chart has no pole division and needs no absolute scale, depth, amplitude, or full fraction. Each coordinate is carried modulo 11^k; the only inverse is of F, a unit. Equivalently, carry three homogeneous polynomials (x,j,b) and compute ((x−j)(b−x)+j², (x−j)(b−x)−j², 2b(b−x)); the common gauge has a unit second coordinate and inverses are then needed only for readout. The two-register version uses a fixed peak of 2k stored residue digits, excluding temporaries.

The starting residues (u,v,F) modulo 11 at inputs 1 through 5 are (1,2,10), (10,7,5), (8,7,3), (9,10,7), (6,6,10). At input 6, v=0 and u=−1 modulo 11. Thereafter u cycles −1,1/3,0, with F=8,9,10; v stays zero. Thus F is always a unit. Since B/D is a unit by construction, j' stays a unit, proving the invariant by induction. It follows that chi is exactly readable at every time for each fixed k even though the proved pole depths are unbounded. This result does not require a bound on how far apart the poles are.

## Replays and pressure alias

Run `node replay.cjs` and compare `receipt.json`. Widths 4 and 5 independently track inputs 1 through 50,000; both see 15,150 depth-one, 1,378 depth-two, 125 depth-three, 12 depth-four, and 1 depth-five pole through independent width-seven homogeneous observation. At each input both candidates check chi against that reference and against a separate fixed-width-11 amplitude chart. The candidate receives none of those reference digits. An independent wide four-coordinate conservative replay checks the physical identity on the first 2,400 of those inputs per profile. The width-4 candidate cannot recover exact depth on 13 inputs, and width-5 cannot on one, yet both still recover the declared ratio on all of them. These are measurement checks, not a runtime comparison.

For a genuine deep pole with ord₁₁(v)>r and ord₁₁(v)≥k, keep the public background and scale fixed, and replace (x,j) by c(x,j) with c=1+11^s/(1+11^N), N sufficiently large. This preserves u exactly, v mod 11^k and the exact depth r, and keeps the two positive real states inside the small-data ball when the starting state is interior. At fixed b,

    g_c/g = c²(v−u)/(v−cu),
    (g_c/g−1)/(c−1) = ((c+1)v−cu)/(v−cu),

whose second expression is 1 modulo 11. Since g is a unit, the absolute pressures agree in exactly s leading base-11 digits. Taking s=0 gives first-digit separations 1 versus 2 at input 1556 and 3 versus 6 at input 21521, while the ratio and exact depth agree. These are two admissible local states, not two continuations of the same exact seed. A separate amplitude observation is necessary for an absolute pressure reading across this packet family. No conclusion about nonsymmetric step 2063, viscous shear or continuum dynamics.
