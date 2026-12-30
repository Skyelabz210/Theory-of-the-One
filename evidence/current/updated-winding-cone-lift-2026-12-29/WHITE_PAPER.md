# The updated winding: white paper

Dec 29, 2026 · Anthony Diaz

## Summary

The winding K is still read by one modular subtraction, now on each side of the Safe Basis shell, and the two reads together form a cone.

With g the primary reading, u the reading on the lower flank 30029 and v the reading on the upper flank 30031:

```latex
K \equiv u - g \pmod{M-1}, \qquad K \equiv g - v \pmod{M+1}, \qquad M = 30030
```

Both reads were exact on every source tested. They are the predecessor and successor cases of the adjacent-anchor read already proved in the Theory-of-the-One canon.

| What the second flank adds | Statement |
| --- | --- |
| Phase and winding from the flanks alone | g = (u + v)/2 and K = (u − v)/2 inside the window |
| Two steps that each leave one flank untouched | Step M + 1 fixes v; step M − 1 fixes u |
| A wave law | field(X + 1) + field(X − 1) = field(X + M) + field(X − M) for every field of the two flanks |
| A cone | After K windings a disturbance has moved at most K phase steps |
| A composition law | Flank readings multiply, and g² − K² multiplies with them |
| Ramanujan’s f on the flanks | Its exact value carries the flank’s own sign |
| A flank pair for each lane | Lane p has the trays M − e\_p and M + e\_p |

For gravity, the update supplies the cone, the wave law, and the potential equation as its winding-independent case. The experiments add an exact inverse-square law for the mean pull in three open directions and a derived source, the carry. A cone that responds to a source is still missing.

The working name in this paper is the **Ramanujan cone lift**. Every result is exact whole-number or exact-fraction arithmetic on the intact Safe Basis {2, 3, 5, 7, 11, 13}; no floating point is used.

## Attribution and name

The working name is the **Ramanujan cone lift**; the earlier working name, flank lift, is retired in this paper.

Each word is earned by a result:

- **Ramanujan.** Two of his own statements are statements about a flank. His 1919 condition 24λ ≡ 1 (mod δ) says that δ divides 24λ − 1, the lower flank of the shell 24λ ([Some properties of p(n)](https://ramanujan.sirinudi.org/Volumes/published/ram25.html)). In his letter of 12 January 1920 he states that f(q) is bounded at the points q = 1, q³ = 1, q⁵ = 1 and so on ([last letter to Hardy](https://www.imsc.res.in/~rao/ramanujan/newnow/lastletter.pdf)); both flanks of every Safe Basis shell are such odd orders. Anthony Diaz’s statement of 29 December 2026 is that Ramanujan’s work is what led to this winding.
- **Cone.** Each flank reading is constant along one edge of a cone, and a disturbance stays inside it.
- **Lift.** It is the star lift of the Theory of the One with both neighbours held on one source.

Alternates, if a different emphasis is wanted: Ramanujan interval lift (for the space between, and for the quantity g² − K²), or Ramanujan winding.

| Item | Whose |
| --- | --- |
| Partition congruences for 5, 7 and 11, and the condition 24λ ≡ 1 (mod δ) | Srinivasa Ramanujan, 1919 |
| The function f(q) and its behaviour at roots of unity | Srinivasa Ramanujan, letter of 12 January 1920 |
| Nonzero terms of Euler’s product exactly where 24n + 1 is a square | Leonhard Euler (pentagonal number theorem) |
| The carry chain, its stationary law and eigenvalues | John Holte |
| CRAM, the Safe Basis, the star lift, K by one subtraction, both orientations of the adjacent read, the space between the shell and its neighbour, the seating with lanes 5 and 13 | Anthony Diaz |
| The tests in this paper, the closed form for f at odd orders prime to 3 (measured, proof open), the wave-law and cone reading, the words “flank” and “cone lift” | Worked out in this session by Claude; open to change |

## The object: a shell and the space on both sides

The Ramanujan cone lift holds one source on the Safe Basis and on both neighbours of a shell, and reads the winding from each neighbour.

A shell is a multiple cM of the Safe Basis period M = 30030. Its lower flank is cM − 1 and its upper flank is cM + 1. “Flank” is a working word of this paper for a neighbour of the shell.

| Reading | Tray at c = 1 | Symbol |
| --- | --- | --- |
| Primary (phase) | Safe Basis, period 30030 | g |
| Lower flank | 30029 | u |
| Upper flank | 30031 | v |

The star lift as first written used the shell and its upper neighbour only. Anthony Diaz’s correction of 29 December 2026 places the object in the space between the shell and its neighbour. Holding that space on both sides of the shell at once is the reading used in this paper.

### Seating with lanes 5 and 13

Each flank sits in its own sister tray as a composite: 5 × lower and 13 × upper. At c = 1 the trays are 150145 and 390403. The seating is Anthony Diaz’s.

A composite tray holds the flank reading and one Safe Basis lane together. The lane part must agree with the primary, so arithmetic locks the tray and no source tag is needed.

| Seating | Sisters that need a source tag | Flank tray stepped alone by 1: refused | Foreign reading: refused by arithmetic alone |
| --- | --- | --- | --- |
| Bare flanks | 8 | 0 of 200,000 | 0 of 200,000 |
| 5 × lower, 13 × upper | 0 | 200,000 of 200,000 | 160,070 below, 184,560 above |

### Shells tested

| c | Shell cM | Lower flank | Upper flank |
| --- | --- | --- | --- |
| 1 | 30030 | 30029 (prime) | 30031 = 59 × 509 |
| 2 | 60060 | 60059 = 19 × 29 × 109 | 60061 = 17 × 3533 |
| 4 | 120120 | 120119 = 113 × 1063 | 120121 (prime) |
| 8 | 240240 | 240239 = 79 × 3041 | 240241 = 37 × 43 × 151 |
| 27 | 810810 | 810809 (prime) | 810811 = 29 × 73 × 383 |

Prime and composite flanks read alike. The lift needs the flank to stand next to the shell and nothing else.

The reads also hold at the shell with multiple c = M² − 1, whose flanks have 14 digits, and at the next one, whose flanks have 41 digits: 20,000 of 20,000 sources each.

## The winding by one modular subtraction

Each flank gives the winding by one subtraction of two readings, with no multiplier, no inverse and nothing stored.

The source is X = g + M·K, where K is derived at the read and never kept. M leaves remainder 1 on the lower flank and remainder −1 on the upper flank. So the lower flank holds g + K and the upper flank holds g − K.

```latex
u \equiv g + K \pmod{M-1}, \qquad v \equiv g - K \pmod{M+1}
```

At a shell multiple c the same read carries the multiplier c, which is the inverse of M read by inspection:

```latex
K \equiv c\,(u_c - g) \pmod{cM-1}, \qquad K \equiv c\,(g - v_c) \pmod{cM+1}
```

**Standing in the canon.** These are the two orientations of the adjacent-anchor read, K = e·c·(r − s) mod A for A = cM + e. The Lean statements are `positive_adjacent_congruence`, `negative_adjacent_congruence` and `adjacent_orientations` in `formal/universal/StarLift.lean`. The runs here apply that read to check this implementation; they do not re-test K-Elimination.

**From the composite trays.** The read works straight from the 5 × lower and 13 × upper tray readings, with no reduction to the bare flank first.

**Period.** One flank reads K within its own period of 30029 or 30031 windings. Larger shells continue the same read, so no single rung is a limit.

**Any two readings give the winding.** From g and u, from g and v, or from u and v alone.

```
lower: K = u - g mod 30029 : exact 200000 of 200000
upper: K = g - v mod 30031 : exact 200000 of 200000
straight from the composite tray readings, no reduction first: lower 200000 ; upper 200000
F1 total exact reads 1600000 of 1600000; the three seatings give identical reads: True
PASS star K-read  K = e*c*(r-s) mod A  (composite and prime M, c in 1,2,3,5, both signs)  [3073385 sources]
```

The fourth line is from the seating run of the same day. The last line is the canon’s own check script, run once; all 14 of its checks and all 17 of its worked numbers passed.

## Laws and observables that appear with the second flank

Holding both flanks on one source turns the winding read into a set of exact laws. Each row was run in CRAM under the instance contract.

| Law | Statement | Result |
| --- | --- | --- |
| Midpoint | Inside the window K ≤ g ≤ M − 2 − K the flanks alone give g = (u + v)/2 and K = (u − v)/2 | 180,063 of 180,063 inside; 0 of 19,937 outside |
| Null steps | Stepping every tray by M + 1 leaves v fixed and moves u by 2. Stepping by M − 1 leaves u fixed and moves v by −2 | True on 200,000; a step of M fixes neither |
| Wave law | Every field F\[u\] + H\[v\] satisfies field(X + 1) + field(X − 1) = field(X + M) + field(X − M) | 200,000 of 200,000; a field of g alone: 73 of 200,000 |
| Cone | Under the wave law a unit disturbance is zero farther than K steps from its origin after K windings, with fronts of size 1 | True at each of 1,000 windings |
| Energy | The sum of (φ\[K+1\] − φ\[K\])² plus the sum of (Dφ\[K+1\])(Dφ\[K\]) is the same at every winding | 675113699 at each of 500 windings |
| Composition | Multiplying two sources multiplies u and multiplies v, and g² − K² multiplies with them | True on 200,000 pairs; 2,000 pairs in whole numbers |
| Mutual check | The two reads of K agree; a stale or foreign flank reading shows as a disagreement | 200,000 of 200,000 agree; 199,994 of 200,000 caught |
| Shell check | A fault d in the shell reading moves the two reads to K − d and K + d, so their mean is still K; one wrong lane is located and corrected | 700,000 of 700,000 |
| Reversal | Reversing the winding reflects each sister reading about the shell reading: s goes to 2g − s | True on 15 trays |
| Lane flanks | Lane p has its own flank trays M − e\_p and M + e\_p, where e\_p is the lane idempotent | Six lanes, 200,000 of 200,000 each |
| Cone slope | At shell cM the edge step moves the phase by 1 and the winding by c | c = 8: True on 200,000 |
| The mirror | The lower flank reading is the digit sum of the source in base M; the upper is the alternating digit sum | 200,000 of 200,000 each |

D is the difference between neighbouring phase sites, and φ\[K\] is the field at winding K.

### The wave law as an identity

With U the step that moves every tray by 1:

```latex
U + U^{-1} - U^{M} - U^{-M} \;=\; -\,U^{-M}\,\bigl(U^{M-1}-1\bigr)\bigl(U^{M+1}-1\bigr)
```

The first bracket is zero on every field of the lower flank and the second on every field of the upper flank. The identity holds with cM in place of M at c = 1, 2, 4, 8 and 27. With plus signs in place of the two minus signs the law fails: 41 of 200,000.

A field of u = g + K keeps its shape while it moves down the phase one step per winding. A field of v = g − K moves up the phase.

### Composition

For sources with phase and winding (g₁, K₁) and (g₂, K₂), the flank readings of the product are a + b and a − b with:

```latex
a = g_1 g_2 + K_1 K_2, \qquad b = g_1 K_2 + K_1 g_2, \qquad (g_1^2-K_1^2)(g_2^2-K_2^2) = a^2 - b^2
```

The ratio winding/phase then combines by the rule (x + y)/(1 + xy), the rule that velocities obey in special relativity.

### Exact output

```
inside: g = (u+v)/2 and K = (u-v)/2 on 180063 of 180063; outside (mutant): holds on 0 of 19937
step M+1: locks hold True ; v unchanged True ; u moves by 2 True
step M-1: locks hold True ; u unchanged True ; v moves by -2 True
mutant, step M: u unchanged on 0 ; v unchanged on 0 of 200000
phi = F[u] + H[v], random whole-number tables: phi(X+1) + phi(X-1) - phi(X+M) - phi(X-M) = 0 on 200000 of 200000
mutant, plus signs (elliptic combination) = 0 on 41 of 200000; a function of the phase g alone gives 0 under the wave combination on 73 of 200000
  shell 30030: U + U^-1 - U^S - U^-S = -U^-S (U^(S-1) - 1)(U^(S+1) - 1): True
  shell 810810: U + U^-1 - U^S - U^-S = -U^-S (U^(S-1) - 1)(U^(S+1) - 1): True
1000 windings from a unit disturbance at g0 = 15015: nothing outside |g - g0| <= K and both fronts equal 1 at every winding: True; the field is 1 on every second site inside the cone and 0 elsewhere: True
one direction, weight 1, ring of 1001, random whole-number start, 500 windings: energy 675113699 at every winding: True
product source passes every lock: True ; u(XY) = u(X) u(Y): True ; v(XY) = v(X) v(Y): True
pair law: u(XY) = a + b and v(XY) = a - b with a = g1 g2 + K1 K2, b = g1 K2 + K1 g2: True
(g1^2 - K1^2)(g2^2 - K2^2) = a^2 - b^2 on 2000 pairs, whole numbers: True ; b/a = (K1/g1 + K2/g2)/(1 + (K1/g1)(K2/g2)) as exact fractions: True
five base-M digits cover the sources: True ; lower flank reading = digit sum mod M-1 on 200000 ; upper flank reading = alternating digit sum mod M+1 on 200000 of 200000
```

## Ramanujan’s function on the two flanks

Ramanujan’s third-order function f takes the flank’s own sign on both flanks of every Safe Basis shell tested: minus on the lower flank and plus on the upper.

**His own statement.** In the letter of 12 January 1920 he writes that f(q) is bounded at the points q = 1, q³ = 1, q⁵ = 1 and so on, and calls this obvious ([last letter to Hardy](https://www.imsc.res.in/~rao/ramanujan/newnow/lastletter.pdf)). Every flank cM ± 1 of a Safe Basis shell is odd, so the flanks are among those points. The same letter gives the two-signed statement at the even orders: f plus a theta product is bounded where an odd power of q is −1, and f minus it where an even power is −1.

**The exact value on a flank.** Take a primitive root of unity z of odd order h prime to 3. Let W be the sum over m below h of z^(m+1)·((1+z)…(1+z^m))², so that f(z) = (4/3)·W. Then:

```latex
2W \;=\; \sigma \sum_{|\nu| \le (h-1)/2} \bigl(3\,[\,3 \mid \nu\,] - 1\bigr)\; z^{-(2\nu-1)(2\nu+1)/24}, \qquad \sigma = +1 \ \text{for}\ h \equiv 1,\quad \sigma = -1 \ \text{for}\ h \equiv 2 \pmod 3
```

This closed form is proved in the section on the proof below, through an identity from Ramanujan’s lost notebook.

**Why the sign is the flank’s.** Lane 3 is in the Safe Basis, so every shell cM is a multiple of 3. The lower flank is then 2 mod 3 and the upper flank is 1 mod 3, for every c.

**The exponents are flank products.** Each exponent is minus the product of the two neighbours of the even number 2ν, divided by 24. The terms of weight 2 sit at ν = 3μ, with exponents −(6μ − 1)(6μ + 1)/24. The first three products are 35 = 5 × 7, 143 = 11 × 13 and 323 = 17 × 19.

**One over 24 by inspection.** When 24 divides the shell cM, the value of 1/24 on a flank is −e·cM/24, read without computing an inverse. The first such Safe Basis shell is 120120 = 24 × 5005.

**A flank’s roots of unity are its elementary waves.** If z^(M−1) = 1, one winding multiplies the wave z^X by z^M = z. If z^(M+1) = 1, one winding multiplies it by 1/z. So the points where f is evaluated above are the waves that each flank carries.

```
  c =  1, lower flank h = 30029 = {30029: 1}, h mod 3 = 2, field 1001767441: 2 W = e * theta with e = -1 at 3 primitive roots: True; opposite sign fits at 0
  c =  1, upper flank h = 30031 = {59: 1, 509: 1}, h mod 3 = 1, field 1000212487: 2 W = e * theta with e = +1 at 3 primitive roots: True; opposite sign fits at 0
  c =  8, lower flank h = 240239 = {79: 1, 3041: 1}, h mod 3 = 2, field 1006120933: 2 W = e * theta with e = -1 at 3 primitive roots: True; opposite sign fits at 0
  c =  8, upper flank h = 240241 = {37: 1, 43: 1, 151: 1}, h mod 3 = 1, field 1009012201: 2 W = e * theta with e = +1 at 3 primitive roots: True; opposite sign fits at 0
  c = 27, lower flank h = 810809 = {810809: 1}, h mod 3 = 2, field 1007024779: 2 W = e * theta with e = -1 at 3 primitive roots: True; opposite sign fits at 0
  c = 27, upper flank h = 810811 = {29: 1, 73: 1, 383: 1}, h mod 3 = 1, field 1002162397: 2 W = e * theta with e = +1 at 3 primitive roots: True; opposite sign fits at 0
R1: 30 evaluations from the definition, failures 0; mutant sign fits at 0  (7 s)
every multiple of M is a multiple of 3, so cM - 1 = 2 mod 3 and cM + 1 = 1 mod 3 for every c: True
  h = 30029: 2 W = e [3 sum_mu z^(-(6mu-1)(6mu+1)/24) - sum_nu z^(-(2nu-1)(2nu+1)/24)]: True; terms in the first sum 10009, in the second 30029
  h = 30031: 2 W = e [3 sum_mu z^(-(6mu-1)(6mu+1)/24) - sum_nu z^(-(2nu-1)(2nu+1)/24)]: True; terms in the first sum 10011, in the second 30031
  c = 4, 8, 12, 16, 24, 100 (cM divisible by 24), both flanks: 1/24 = -e cM/24: True ; at c = 4 the shell is 120120 = 24 x 5005
```

The shells c = 2 and c = 4 gave the same result and are in the run log.

### His 1919 condition as a flank statement

Ramanujan conjectured that p(λ) is divisible by δ = 5^a·7^b·11^c whenever 24λ ≡ 1 (mod δ) ([Some properties of p(n)](https://ramanujan.sirinudi.org/Volumes/published/ram25.html)). The condition says that δ divides the lower flank of the shell 24λ. Euler’s product has a nonzero coefficient at n exactly when the upper flank 24n + 1 is a square (checked for n up to 4000).

Recomputed here with exact partition numbers for n up to 4000:

| δ | Values of n with δ dividing 24n − 1 | Of these, p(n) not divisible by δ |
| --- | --- | --- |
| 5 | 800 | 0 |
| 7 | 571 | 0 |
| 11 | 364 | 0 |
| 25 | 160 | 0 |
| 35 | 114 | 0 |
| 49 | 81 | 0 |
| 55 | 73 | 0 |
| 77 | 52 | 0 |
| 121 | 33 | 0 |
| 125 | 32 | 0 |
| 343 | 11 | 6, first at n = 243 |
| 13 | 308 | 271 |
| 17 | 236 | 224 |

The condition as printed falls one factor of 7 short at 343: p(243) = 133978259344888 = 2³ × 7² × 97 × 5783 × 609289. Lanes 13 and 17 carry no such lock.

## Gravity: what the update adds and what is still missing

The update supplies the cone, the wave law, and the potential equation as its winding-independent case. The experiments section adds the exact distance law and a derived source. A cone that responds to a source is still missing.

### Supplied by the update, and tested

| What | Statement | Result |
| --- | --- | --- |
| A cone | Each flank reading is constant along one edge. Phase is the space direction and winding is the time direction | Null steps on 200,000 sources; 1,000 windings |
| A field equation that is not chosen | Every field of the two flanks obeys the wave law by identity. Section 18 of the report had to assume that the energy is local in steps | Identity |
| The potential equation | A field of the primary reading alone does not change with the winding. On it the wave law is the phase operator alone, which is the potential equation | 200,000 of 200,000 |
| The speed of the pull | A source switched on at winding 0 is felt d steps away after d windings. From then on the pull there equals the static pull exactly | Closed form at each of 1,000 windings |
| A condition on direction weights | With several directions the field stays bounded when the weights sum to at most 1 | Three directions at weight 1: 57 digits by winding 60. At weight 1/3: never above 0.333 |
| The slope of the cone | The shell multiple c sets it: c windings for each phase step | c = 8: True on 200,000 |
| A longer three-direction window | With both flanks seated at shells 1, 8 and 27, exactly three directions are open for half-sides 254 to 1519. With upper flanks alone it was 36 to 74 | Counted both ways |

The weight condition is the standard stability condition for this law (Courant, Friedrichs and Lewy). The energy of the previous section is conserved at any weight; it bounds the field only under that condition. Asking for one cone speed in every direction makes the weights equal; that requirement is Claude’s.

### New observables on sister trays: a flank pair for each lane

The step of lane p alone, S\_p = U^(e\_p), obeys the same identity as the full step, with the trays M − e\_p and M + e\_p in place of the flanks. Both trays overlap the Safe Basis, so the contract’s overlapping-sister read applies. Each reads a class of the winding.

| Lane p | Idempotent e\_p | Lower tray M − e\_p | Upper tray M + e\_p | Winding classes read |
| --- | --- | --- | --- | --- |
| 2 | 15015 | 15015 | 45045 | K mod 3 |
| 3 | 20020 | 10010 | 50050 | K mod 5 |
| 5 | 6006 | 24024 | 36036 | K mod 4 and K mod 6 |
| 7 | 25740 | 4290 | 55770 | K mod 13 |
| 11 | 16380 | 13650 | 46410 | K mod 5 and K mod 17 |
| 13 | 6930 | 23100 | 36960 | K mod 10 and K mod 16 |

Every read was exact on 200,000 of 200,000 sources, with the lock holding on all of them. The lower trays of lanes 2, 3 and 7 divide M and read no winding class.

### Not supplied

1. **A source law.** The experiments section derives one source, the carry, for the winding field. Whether the carry acts as mass is open.
2. **Inverse-square fall-off.** Along one direction the static pull does not weaken with distance: the slope is the same at every site inside the cone. A pull that falls as the inverse square needs three open directions. The exact solves in the experiments section give that law for the mean pull.
3. **A cone that responds.** With one phase direction and winding, Einstein’s equations have no content: curvature has one component, and the Einstein tensor is zero for every metric. A potential on a fixed cone attracts but does not bend light, as in Nordström’s scalar theory. Gravity in the full sense needs the cone itself to vary from place to place.

### A candidate for the missing piece

This is a hypothesis of Claude’s, not a result. The shell multiple c is the one quantity in the lift that changes the cone. If c varied with position, the slope of the cone would vary with it, which is how a gravitational potential acts on clocks and on light. The test is the bending of a null path past a source: zero on a fixed cone, not zero if c responds.

### Exact output

```
lane idempotents by extended Euclid: {2: 15015, 3: 20020, 5: 6006, 7: 25740, 11: 16380, 13: 6930} ; their sum 90091 = 1 + 3 x M
  lane | e_p   | lower tray M-e_p | upper tray M+e_p | d = gcd with M | reads K mod | identity | wave law on 200000 | K reads exact (lower, upper)
     2 | 15015 |  15015 = 15015 x  1 |  45045 = 15015 x  3 | 15015 | 1, 3 | True | 200000 | none (a = 1), 200000 (lock True)
     3 | 20020 |  10010 = 10010 x  1 |  50050 = 10010 x  5 | 10010 | 1, 5 | True | 200000 | none (a = 1), 200000 (lock True)
     5 |  6006 |  24024 = 6006 x  4 |  36036 = 6006 x  6 |  6006 | 4, 6 | True | 200000 | 200000 (lock True), 200000 (lock True)
     7 | 25740 |   4290 = 4290 x  1 |  55770 = 4290 x 13 |  4290 | 1, 13 | True | 200000 | none (a = 1), 200000 (lock True)
    11 | 16380 |  13650 = 2730 x  5 |  46410 = 2730 x 17 |  2730 | 5, 17 | True | 200000 | 200000 (lock True), 200000 (lock True)
    13 |  6930 |  23100 = 2310 x 10 |  36960 = 2310 x 16 |  2310 | 10, 16 | True | 200000 | 200000 (lock True), 200000 (lock True)
field of the primary reading alone: unchanged by one winding forward and back on 200000 of 200000 ; so on it the wave law is the phase operator alone
1000 windings: closed form holds at every winding and site: True; zero outside |d| <= K-1: True; inside, two-site slope equals the static slope at every site: True
field at winding 1000: at the source 500 ; 10 steps away 495 ; 998 steps away 1 ; 999 steps away 1 ; 1000 steps away 0
three directions (lanes 7, 11, 13; 1001 sites), weight 1 each: energy 1 at every winding: True; largest |field| at winding 60 has 57 digits; first winding above 10^20: 23
three directions, weight 1/3 each: energy conserved at every winding (whole numbers, scaled by 9^K): True; largest |field| below 10 at all 60 windings: True; largest |field| over the 60 windings, in thousandths: 333
shell 240240: fields on the flanks 240239, 240241: phi(X+1) + phi(X-1) = phi(X+8M) + phi(X-8M) on 200000 of 200000 ; mutant with one winding (M) in place of eight holds on 47
step 8M+1 on all readings: upper flank reading unchanged: True; phase moves by 1: True; winding read moves by 8 where the phase does not wrap: True; by 9 where it wraps: True (8 wraps in the sample)
standard seven + upper flanks at shells 1, 8, 27: 18 components [3, 5, 7, 8, 11, 13, 17, 19, 23, 29, 31, 37, 43, 59, 73, 151, 383, 509]
   exactly three open for half-sides 36..74 (39 sizes); direct count agrees: True; open at half-side 100: 2, at 1000: 0
standard seven + both flanks seated (5 x lower, 13 x upper): 22 components [3, 5, 7, 8, 11, 13, 17, 19, 23, 29, 31, 37, 43, 59, 73, 79, 151, 383, 509, 3041, 30029, 810809]
   exactly three open for half-sides 254..1519 (1266 sizes); direct count agrees: True; open at half-side 100: 5, at 1000: 3
```

## Proof of the closed form, and one formula for every root of unity

The closed form for f on odd orders follows from an identity in Ramanujan’s lost notebook, and one sum then gives f at every root of unity.

**Statement.** Let χ(m) be +1 for m ≡ 1 (mod 6), −1 for m ≡ 5 (mod 6) and 0 otherwise. For every odd h and every primitive h-th root of unity z:

```latex
\tfrac{4}{3}\,W_h(z) \;=\; 2\sum_{m=1}^{6h} \chi(m)\Bigl(\tfrac12 - \tfrac{m}{6h}\Bigr)\, z^{-(m^2-1)/24}
```

The right side is the regularized value at 1/z of the false theta series Σ χ(m) q^((m²−1)/24). For h prime to 3 it equals the window form of the section above.

**Proof, in four steps.**

1. Ramanujan’s identity, page 37 of the lost notebook, proved by Andrews and by Fine ([statement in Warnaar, Partial theta functions I](https://arxiv.org/pdf/math/0105002)). At a = −1 it reads: Σ q^n/((1+q)…(1+q^n))² = 2 Σ χ(m) q^((m²−1)/24) − ((1−q)(1−q³)(1−q⁵)…)² · Σ (−1)^n q^(n(n+1)/2). Checked here as whole-number series to q^2000: 0 mismatches in 2001 coefficients.
2. Let q go to 1/z along the radius. On the circle each lap of h terms of the left side is a quarter of the lap before, so the left side is 4/3 of one lap. One lap equals W\_h(z), because (1+z)(1+z²)…(1+z^(h−1)) = 1.
3. The second term on the right goes to zero: the product (1−q)(1−q³)… vanishes at every root of unity of odd order.
4. The first term goes to the regularized value. Its coefficients χ(m)·z^(−(m²−1)/24) repeat with period 6h and sum to zero over a period, and the limit of such a sum is Σ C(m)(1/2 − m/(6h)) over one period.

**From the regularized value to the window form.** For h prime to 6 and ν in the window, the three odd numbers m = 2ν + h, 2ν + 3h, 2ν + 5h share one power of z. Exactly one is divisible by 3. If 3 divides ν it is the middle one and the weights leave 4σ/3; otherwise they leave −2σ/3. Checked on all 1001 orders prime to 6 up to 3001: 1,503,001 residues, 0 mismatches.

**Standing.** Steps 2 to 4 are limits given with their reasons, not written out in full detail. The statement itself was checked from the definition on 153 odd orders, including the multiples of 3 that the window form did not cover: 304 evaluations, 0 failures.

### Even orders, and the whole Safe Basis ring

At a root of even order h the series has a pole, and the compensated value is −4·W\_h(z). The same sum gives it, with period 12h in place of 6h. This is measured, not proved here: every even order from 2 to 200 and the 32 even orders of the Safe Basis ring, 0 failures.

One sum therefore serves the whole Safe Basis ring, with U the step and U^M = 1:

```latex
\Phi \;=\; 2\sum_{m=1}^{12M} \chi(m)\Bigl(\tfrac12 - \tfrac{m}{12M}\Bigr)\, U^{-(m^2-1)/24}, \qquad M = 30030
```

It has 3024 nonzero coefficients out of 30030. At the 15015 phases that do not move lane 2 it gives f; at the 15015 that do, it gives the compensated value. Lane 2 is the pole lane: the factor 1 + z^j is zero exactly at j = d, 3d, 5d for a phase of order 2d.

### Laps are windings

The n-th term of f, T\_n = z^(n²)/((1+z)…(1+z^n))², repeats from lap to lap with a fixed factor. At a phase of odd order d the factor over the shell M is 4^(−M/d). With g = n mod M and K read by one subtraction on a flank:

```latex
T_n \;=\; T_g \cdot 4^{-(M/d)\,K}
```

So a term 30028 laps out is read without stepping through the laps. The other third-order functions of the 1920 letter have their own factors: φ has 2^(−N/d); χ has 1 when 3 does not divide d and 4^(−N/d) when it does, so lane 3 switches it; ψ has a zero factor at every odd order.

```
coefficients compared: 2001; mismatches: 0; the first sum equals 2 sum chi(m) q^((m^2-1)/24): True; nonzero terms of that sum below q^2001: 73
orders 1001; residues 1503001; coefficient mismatches 0; exponent mismatches 0; orders where the m coprime to 6 in 1..6h are not each used once: 0  (2 s)
S4: 304 evaluations over 153 odd orders; failures 0; of these, orders divisible by 3: 100 evaluations, failures 0
S5 (inside series equals (4/3) W): failures 0 of 304
mutants that fit (of 302 evaluations with h > 1): exponent sign 0; weight 0; period-12 character 0  (0 s)
product over one lap of N equals 4^(-N/d): failures 0 of 32; T_(n+N) = T_n 4^(-N/d) at n = 1 and 17: failures 0 of 32
T_n = T_g 4^(-(M/d) K), K = g - v on the upper flank, against direct stepping: 1198 terms over 4 orders, failures 0; lower-flank read of K differs on 0  (1 s)
-4 W_h(z) = 2 L(1/z) with period 12h, every even h from 2 to 200: failures 0 of 100; mutants that fit: z in place of 1/z 0, period 6h 0
the sum over m = 1..360360, reduced by U^M = 1: 3024 of 30030 coefficients are nonzero; value at each of the 64 orders equals f (odd) or the compensated value (even): failures 0 of 64  (0 s)
phi: lap factor 2^(-N/d): failures 0 of 32; chi: 1 when 3 does not divide d, 4^(-N/d) when it does: failures 0 of 32; psi: a zero factor at every odd order: failures 0 of 32
```

## Gravity experiments: distance law, source, cone response, composition

Four experiments were run on the cone lift. The distance law holds exactly for the mean pull, one source is derived, the cone does not respond, and composition is a symmetry of the wave law.

### Distance law

For the static equation with a unit source in d open directions, the total outward pull across the box of half-side r is exactly 1, whatever the far boundary. The mean pull across that box is therefore exact:

| Open directions | Mean pull across the box of half-side r | At r = 1, 2, 3, 4 |
| --- | --- | --- |
| 1 | 1/2 | 1/2, 1/2, 1/2, 1/2 |
| 2 | 1/(4(2r+1)) | 1/12, 1/20, 1/28, 1/36 |
| 3 | 1/(6(2r+1)²) | 1/54, 1/150, 1/294, 1/486 |

Seven exact solves confirmed it, with the field pinned to zero at half-sides 6, 10 and 12. On the lanes 7, 11 and 13 of the Safe Basis, with the uniform background, the total pull is exactly 1 − (2r+1)³/1001, under the real lane steps on 20,000 of 20,000 sources.

The number of open directions depends on the half-side, so the law does too:

| Half-sides | Open directions | Mean pull falls as |
| --- | --- | --- |
| 254 to 1519 | 3 | the inverse square |
| 1520 to 15013 | 2 | the inverse first power |
| 15014 to 405403 | 1 | no fall-off |

Below half-side 254 more than three directions are open: 21 at half-side 1, 14 at 10, 7 at 36, 5 at 100.

**Point values are not settled.** For a potential C/r the quantity N(r) = r(r+1)(φ(r) − φ(r+1)) along an axis is constant. With the boundary at half-side 12 it runs 0.08635, 0.09207, 0.08714, 0.08402, 0.08282, 0.08296 for r = 1 to 6; the continuum value 1/(4π) is about 0.0796. The prediction that the spread would shrink from boundary 10 to boundary 12 failed: 814 against 925 hundred-thousandths. Fields at equal distance in different directions agree to 0.936, 0.982 and 0.989 at distances 3, 5 and 6. A boundary at 12 is too near; this solver cannot go far enough to settle it.

### The source

The winding field obeys the wave law with a source, and the source is the carry. With W the wave operator of the lift:

```latex
W K \;=\; [\,g = M-1\,] - [\,g = 0\,], \qquad W g = -M\,W K, \qquad W u = W v = 0
```

Exact on 204,000 of 204,000 sources. The readings divide cleanly:

| Reading | Adds on every pair | Multiplies on every pair | Source in the wave law |
| --- | --- | --- | --- |
| Phase g, flank readings u and v | 200,000 of 200,000 | 200,000 of 200,000 | None for u and v |
| Winding K | 100,136 of 200,000 | 4 of 200,000 | The carry |
| g² − K² | 0 of 5,000 | 0 of 5,000 | Not a reading that composes |

The defect of K under addition is the carry: it is 0 or 1, equals \[g\_A + g\_B ≥ M\], and obeys the cocycle rule on 200,000 of 200,000 triples. So the source strength is derived, one unit per wrap, and is not assigned. The carry comes as a pair of opposite signs on the two sides of the wrap. Whether it acts as mass is open.

### Cone response

As the machine stands the cone does not respond: the edge steps are the same for sources with windings below 5 and above 9 × 10¹², 200,000 of 200,000 each.

Under the hypothesis that a region carries shell multiple 2, a beam was sent past a disc of such sites in two open directions. The beam is displaced, the mirrored disc gives exactly the opposite displacement, and the control is exactly zero. The displacement is away from the disc.

| Measure | No disc | Disc radius 7 above the axis | Mirrored |
| --- | --- | --- | --- |
| Sideways position at winding 130, in steps | 0 exactly | −8.984 | +8.984 |
| Summed over 200 windings on screens x = 70, 85, 100 | 0, 0, 0 exactly | −0.090, −0.451, −2.606 | +0.090, +0.451, +2.606 |
| Share arriving after winding 130 at x = 70 | 0.498 | 0.669 | 0.669 |

An abrupt doubling of the multiple delays the beam and casts a shadow; it acts as an obstacle. Gravity bends light toward the source. So this form of the hypothesis has the delay but the wrong direction; a multiple that changes gradually is the next test.

### Composition

Multiplying every source by Y scales the lower flank reading by u(Y) and the upper by v(Y). Sources on one edge of the cone stay on one edge: 200,000 of 200,000 for each edge. A flank field composed with the multiplication still obeys the wave law: 204,000 of 204,000. So multiplication by a source is a symmetry of the wave law. There are 30028 × 29464 = 884,744,992 invertible scalings; in whole numbers the only pair with g² − K² = 1 is (1, 0). The composition law belongs to the cone, not to a source.

```
d = 3, field pinned to zero at half-side 12: static equation at every site: True; total outward pull exactly 1 for r = 0..11: True; bonds = 2d(2r+1)^(d-1): True; field beside the source in millionths: 80261
mutant, boxes that do not hold the source (d = 3, L = 10): total outward pull 0 and 0
N(r) = r(r+1)(phi(r,0,0) - phi(r+1,0,0)) in hundred-thousandths, r = 1..6:  L = 10: [8635, 9209, 8726, 8442, 8395, 8565]   L = 12: [8635, 9207, 8714, 8402, 8282, 8296]
spread of N over r = 2..5:  L = 10: 814   L = 12: 925 ; smaller at L = 12: False
total outward pull across the box of half-side r = 0..3: ['1000/1001', '974/1001', '876/1001', '94/143'] ; equals 1 - (2r+1)^3/1001: True
W K = [g = M-1] - [g = 0] on 204000 of 204000; W g = -M W K on 204000; mutant with winding step M+1 fits on 199981 (all of them away from the wrap)
carry(A,B) = K(A+B) - K(A) - K(B): values [0, 1] ; equal to [g_A + g_B >= M] on 200000 ; cocycle rule holds on 200000 of 200000
mirror: the two radius-7 runs are exactly opposite: True; toward the disc: False  (2 s)
disc above the axis, radius 7: summed sideways position on screens x = 70, 85, 100, in thousandths of a step: [-90, -451, -2606]; exactly zero: [False, False, False]; share arriving after winding 130, in thousandths: [669, 996, 999]
a flank field composed with multiplication by 1234567 (readings 3378, 3296; units: True) still obeys the wave law on 204000 of 204000
```

## The Schrödinger equation on the cone lift

The wave law says that the Schrödinger hop Hamiltonian of the phase equals the same Hamiltonian in the winding. Coupling the two flanks gives a mass, and the exact Schrödinger step differs from both by having no cone.

**Hop in phase equals hop in winding.** On every field of the two flanks, (U + U⁻¹)^k equals (U^M + U^−M)^k for k = 1 to 10: 50,000 of 50,000 sources each. So the hop Hamiltonian 2 − U − U⁻¹ of the phase ring and the hop Hamiltonian of the winding are one operator there. On the lower flank a winding is one phase step forward; on the upper flank it is one step back.

**The two flanks coupled.** Let R live on one flank and L on the other, with the coin 4/5 and 3/5:

```latex
R'(g) = \tfrac45 R(g-1) - \tfrac{3i}{5} L(g-1), \qquad L'(g) = -\tfrac{3i}{5} R(g+1) + \tfrac45 L(g+1)
```

Over 300 windings, in exact arithmetic: total probability is exactly 1 at every winding, nothing leaves the cone, and each component obeys the wave law with the weight 4/5:

```latex
\psi_{K+1}(g) + \psi_{K-1}(g) = \tfrac45\bigl(\psi_K(g+1) + \psi_K(g-1)\bigr)
```

In Hamiltonian form the winding hop equals 2/5 plus 4/5 of the phase hop. The weight sits below the bound 1 of the gravity section, and the shortfall is the rest term: a weight below the bound is a mass. For a slowly varying envelope this law reduces to Schrödinger’s equation with mass 3/4, the tangent of the coin angle. That last step is derived on paper and not yet tested.

**The exact Schrödinger step has no cone.** One Cayley step (1 − (i/2)H)/(1 + (i/2)H) on a ring of 37 sites, started on one site, is nonzero on all 37 sites, with total probability exactly 1. At the antipode the probability is about 1 part in 10¹⁶. After one step the coupled-flank walk is nonzero on 2 sites.

Both evolutions are exact, both conserve probability, and both are functions of the same phase Hamiltonian. The cone lift adds the cone.

```
sources on which (U + U^-1)^k phi = (U^M + U^-M)^k phi, k = 1..10: [50000, 50000, 50000, 50000, 50000, 50000, 50000, 50000, 50000, 50000] of 50000 each
mutant, a field of the phase alone: [7, 5, 3, 0, 0, 0, 0, 0, 0, 0]
300 windings: total probability exactly 1 at every winding: True; each component obeys psi[K+1] + psi[K-1] = (4/5)(psi[K](g+1) + psi[K](g-1)): True; nothing outside the cone: True
at winding 300: probability on the leading edge site = (16/25)^300: True; probability within 30 steps of the start, in millionths: 49494; largest numerator has 419 digits
ring of 37 sites, one Cayley step from site 0: total probability exactly 1: True; sites with nonzero amplitude: 37 of 37; probability at the antipode (site 18) is a nonzero fraction with a 17-digit denominator; its size: 1 part in 10^16
```

## Archimedes: sections of the cone

Counted in whole numbers, the cone of the lift reproduces Archimedes’ ratios: one third for the cone in its cylinder, two thirds for the sphere, and one third for the parabola.

| Object | Exact whole-number form | Limit |
| --- | --- | --- |
| Cone over cylinder, 1 open direction | (T+1)/(2T+1) | 1/2 |
| Cone over cylinder, 2 open directions | (2T²+4T+3)/(3(2T²+2T+1)) | 1/3 |
| Cone over cylinder, 3 open directions | 343501/1353601 at T = 100 | 1/4 |
| Sphere section: cylinder minus double cone at height t | 4(T(T+1) − t(t+1)) | the form R² − z² |
| Sphere over cylinder | 5373200/8120601 at T = 100 | 2/3 |
| Total field of a steady unit source at winding K | K(K+1)/2 in 1, 2 and 3 open directions | a parabola |
| Running total of that field over its rectangle | (T+2)/(3(T+1)) | 1/3 |
| One turn of the spiral: sum of g² over M³ | (M−1)(2M−1)/(6M²) | 1/3 |

The sections of the cone are the sites within t steps: 1, 3, 5, 7 in one direction; 1, 5, 13, 25 in two; 1, 7, 25, 63 in three.

**A steady source.** Its total field is K(K+1)/2 at every winding, whatever the number of directions, and 5 times that at strength 5. This is the distance law seen in the winding: the source strength is the second difference of the total.

**The trays.** On the trays 36 × 37 × 73 the sections equal the open-space sections up to winding 17. At winding 18 the count is 8472 against 8473, one site short, as tray 36 closes on itself. Every site is reached at winding 72. On the lanes 7 × 11 × 13 the sections are open up to winding 3 and full at winding 14.

**The spiral.** A source X is the point at angle g/M of a turn and radius X/M, so the radius grows by one winding per turn. In the one-turn sum, M − 1 and 2M − 1 are the lower flanks of the shells M and 2M.

These are exact identities of the cone’s geometry. They do not by themselves add a gravitational law.

```
sections A_t for t = 0..6:  d = 1: [1, 3, 5, 7, 9, 11, 13]  d = 2: [1, 5, 13, 25, 41, 61, 85]  d = 3: [1, 7, 25, 63, 129, 231, 377]
   d = 2: cone over cylinder at T = 10, 100: ['81/221', '6801/20201'] ; millionths at T = 100: 336666 (limit 1/3)
section identity for every T up to 399 and every t: True; at T = 100: double cone / cylinder = 2747401/8120601 (338324 millionths), sphere / cylinder = 5373200/8120601 (661675 millionths)
d = 3, weights 1/3 each, 22 windings: total field = K(K+1)/2 at every winding: True; strength 5 gives 5 times that: True
trays (36, 37, 73) (97236 sites): sections equal the open-space sections up to winding 17; first difference at 18: 8472 against 8473; every site reached at winding 72; sum of the sections up to the last open winding over the cylinder: 1956/7175
sum of g^2 over one turn / M^3 = (M-1)(2M-1)/(6 M^2): True; value 1803511711/5410805400 = 333316683 billionths; M-1 = 30029 and 2M-1 = 60059 are the lower flanks of the shells M and 2M
```

## Coefficient steps in Ramanujan’s squares table, and the lane-37 tower

The step from the first to the second coefficient in each line of Ramanujan’s table of sums of squares is the fifth operator’s lane step. The table’s one misprint is inherited through a correct step, and the lane-37 tower is read from two adjacent observations at every lift.

The table is Table VI of [On certain arithmetical functions](https://ramanujan.sirinudi.org/Volumes/published/ram18.html), read from the web copy of the Collected Papers. Each two-term line has coefficients k₁ and k₂ and a multiplier m, the exponent of f(−q) in its first product; for 2s squares m = 4s − 24. The reading at the second address is V(2) = k₂ + m·k₁. The step is defined as in `SquaresStep.lean`.

The judge is independent and exact: the true error term e(n) = r(n) − δ(n), from the power of the theta series and the divisor sums. It gives 0 for 4, 6 and 8 squares and 16, 8, 728, 256 for the one-term lines, as printed.

| Squares | m | Printed k₁, k₂ | Judge k₁, k₂ | V(2) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 18 | 12 | 24416, −256 | 24416, −256 | 292736 | Agrees |
| 20 | 16 | 616, −128 | 616, −128 | 9728 | Agrees |
| 22 | 20 | 1103272, −821888 | 1109416, −944768 | 21243552 | First coefficient off by 6144; second inherited |
| 24 | 24 | 16576, −32768 | 16576, −32768 | 365056 | Agrees |

**The misprint is inherited.** On the 22-squares line the differences are −6144 and +122880 = −20 × (−6144). The printed pair obeys the step with the right V(2), so the transition is right. The printed first coefficient is 22 × 50521 − (2¹³ − 2) where the judge has 22 × 50521 − (2¹¹ − 2); 13 is the only power that fits. The printed second coefficient reads right exactly on the trays where b/gcd(20, b) divides 6144: lanes 2, 3 and 5, and no sister tray.

**The step on every tray.** For the lines from 18 to 40 squares, on the six lanes, the standard seven sisters and the two cone-lift trays, V(2) mod b comes out right from k₂ and a supplied first coefficient exactly when that coefficient agrees with k₁ modulo b/gcd(m, b): 180 of 180 cases, and none of 5,900,666 wrong classes.

**Both flanks of the multiplier read the first coefficient.** k₁ = k₂ − V(2) modulo m + 1, and k₁ = V(2) − k₂ modulo m − 1, on 12 of 12 lines. For 18 squares the flanks of the multiplier are lanes 11 and 13 of the Safe Basis. For 30 squares they are 35 = 5 × 7 and 37, the flanks of shell 36.

**The lane-37 tower.** The lock is 37^t dividing B\_w/w, and it starts at weight 32 because 37 divides the numerator 7709321041217 of B₃₂. At lift t, two observations one shell apart differ by 21, and the digit is the winding that brings the reading to 0.

| Lift | Shell | Two readings | Digit | Weight that holds the deeper lock |
| --- | --- | --- | --- | --- |
| 1 | 36 | 1, 22 | 7 | 284 |
| 2 | 1332 | 4, 25 | 28 | 37580 |
| 3 | 49284 | 3, 24 | 21 | 1072544 |
| 4 | 1823508 | 36, 20 | 30 | 55777784 |
| 5 | 67469796 | 27, 11 | 4 | 325656968 |
| 6 | 2496382452 | 13, 34 | 17 | 42764158652 |
| 7 | 92366150724 | 9, 30 | 26 | 2444284077476 |

**One operation.** The coefficient step is the lane step r + m·q. The flank read is the adjacent-anchor read, with the inverse of the multiplier read by inspection. The tower digit is the unit case of the same read, K = (s − r)·M⁻¹ mod A with s = 0, M = 21 and A = 37; one inverse, 30, serves every lift and nothing is carried between lifts.

**Where the slip sits.** The text of the 1927 Collected Papers in the Theory-of-the-One repo (`source/by_paper/P18.txt`, line 1657) carries the same pair as the web copy, 1103272 and 821888. The repo’s catalog note calls that pair possibly garbled. It is not a scan error: the two numbers are tied to each other by the step, with the same V(2), and two copies agree. The first coefficient has 2¹³ where 2¹¹ belongs, and the second was derived from it by a correct step. The judge’s pair is half of the exact identity already in the repo’s own checks of this paper (2218832, −1889536).

**The tower digit from one reading.** Since the step per lap is 21 at every lift and 21 × 30 = 630 = 17 × 37 + 1, each digit is −30 × (first reading) = 7 × (first reading) modulo 37: readings 1, 4, 3, 36, 27, 13, 9 give 7, 28, 21, 30, 4, 17, 26.

**Open.** The 1916 first printing of the 22-squares line was not checked. Other tables were not searched for the same inherited pattern. For 26 squares and more the error term has more than two terms, so the step is tested here at the first two addresses only. The step 21 is measured at lifts 1 to 7 and not yet proved for every lift.

```
e = 0 for 4, 6, 8 squares at n = 1..6: True ; one-term lines, D e(1)/2 for 10, 12, 14, 16 squares: ['16', '8', '728', '256']
22 squares: left factor 50521 (printed 50521); multiplier 20; judge (1109416, -944768), V(2) = 21243552; printed (1103272, -821888); difference (-6144, 122880); printed pair obeys the step with the same V(2): True; inherited (dk2 = -m dk1): True
22 squares: judge k1 = 22 x 50521 - (2^11 - 2): True; printed k1 = 22 x 50521 - (2^j - 2) for j = [13]
printed second coefficient reads right on trays [2, 3, 5]; trays where b/gcd(20,b) divides 6144: [2, 3, 5]; same list: True; printed first coefficient reads right on [2, 3]
lines for 18 to 40 squares x 15 trays = 180 cases: right with q = k1 mod b/gcd(m,b): 180; wrong q classes tried 5900666, of which give the right reading: 0  (1 s)
k1 = k2 - V(2) mod m+1 on 12 of 12 lines; k1 = V(2) - k2 mod m-1 on 12 of 12
30 squares: judge (5980796664, -42401497344), V(2) = 172907182560; equal to the Lean file (5980796664, -42401497344, 172907182560): True; reads: k1 mod 37 = 3 from the upper flank 3; k1 mod 35 = 24 from the lower flank 24
digits [7, 28, 21, 30, 4, 17, 26] ; equal to 7, 28, 21, 30, 4, 17, 26: True ; step 21 at every lift: True
```

The run is `run_wp9rkssdgv1xw8zkcx5ty96wnp`; its log is section 27 of the report. One comparison row in that log, for 24 squares, carried a scale slip of 64 and is corrected at the log’s end.

## Every squares line as a chain of steps

Carried to all of its coefficients, each line of the squares table is a chain of fifth-operator steps. The first addresses fix the coefficients, and every later address then confirms the line: 0 mismatches at 192 addresses, for 18 to 64 squares.

The line for 2s squares has ⌊(s − 1)/4⌋ coefficients, and product j has exponents 4s − 24j and 24j − 2s. That is the rule in the repo’s algorithm file for Table VI. Ramanujan’s section 25 says the form “can be shewn by the theory of elliptic functions”, and his table stops at 24 squares. Carrying the rule further is licensed here by the test, not by a proof.

**The 30-squares line.** It has three coefficients and three steps.

| Step | Multiplier | Flanks | Coefficient read | Readings on the flanks |
| --- | --- | --- | --- | --- |
| 1 | 36 | 35, 37 | K₁ = 5980796664 | 24, 3 |
| 2 | 12 | 11, 13 | K₂ = −42401497344 | 3, 2 |
| 3 | −12 | 11, 13 | K₃ = 1224439808 | 9, 7 |

Address 4 fixed no coefficient. There V(4) − 6096·K₁ − 36·K₂ = −14693277696 = −12·K₃ exactly.

**The transport in the form that can fail.** With the true first coefficient, the transport holds on every tray as soon as the integer relation holds, so no single tray can fail it. With a supplied first coefficient q, the reading is right exactly when q = K₁ modulo b/gcd(36, b). On trays 2, 3, 5, 7, 11, 13, 17, 36, 37, 73, 30030, 30031 and 2701 that rule is exact on every class: 62,910 wrong classes, none reads right. Trays 2, 3 and 36 read right for every q. Tray 36 is the multiplier itself; it sees nothing of the first coefficient, and both of its flanks read it.

**Planted errors.** For 40 planted errors on 13 trays, the inherited second coefficient reads wrong exactly when the period b/gcd(36, b) does not divide the error: 520 of 520 cases.

**Every line.** For the 24 lines from 18 to 64 squares, 108 of 108 lines with one coefficient moved by 1 are caught. The last coefficient is read on both flanks of the last multiplier from an address the fit never used: 46 of 46 reads right.

**The printed 22-squares pair.** It reproduces the judge at address 2 only, of addresses 1 to 10.

**The 37 in the left factors, by a second route.** Exact Bernoulli numbers from tangent numbers give, for weights 32 + 36j, the readings 1, 22, 6, 27, 11, 32, 16, 0, 21 = 1 + 21j modulo 37 on nine consecutive laps. The left factor of the line for 64, 136, …, 496 and 640 squares carries 37 once, and that of the 568-squares line twice. The lift-2 readings at weights 284 and 1616 are 4 and 25, as in the tower run.

**Open.** The form beyond 24 squares is tested at 8 addresses per line and not proved here. Lines above 64 squares were not run. Seen and not tested: the last coefficient is a pure power of 2 on the lines for 18, 20, 24, 26, 28 and 32 squares, and not on 22 and 30.

```
equal to the pasted (5980796664, -42401497344, 172907182560): True
star read, upper flank 37: (K2 - V(2)) mod 37 = 3, K1 mod 37 = 3: True
star read, lower flank 35: (V(2) - K2) mod 35 = 24, K1 mod 35 = 24: True
rule q = K1 mod b/gcd(36,b) exact on every class of every tray: True; wrong classes tried 62910, of which read right: 0; trays where every q reads right: [2, 3, 36]; equal to [2, 3, 36]: True
520 cases (40 planted errors x 13 trays): inherited second coefficient reads wrong exactly when the period does not divide the error: 520 of 520; first coefficient reads wrong exactly when b does not divide the error: 520 of 520
three coefficients: K1 = 5980796664, K2 = -42401497344, K3 = 1224439808; multipliers 4s - 24j = [36, 12, -12]
address 4 (never used by the fit): U = V(4) - 6096 K1 - 36 K2 = -14693277696; equal to -12 K3 = -14693277696: True
lines 24; later addresses checked 192, mismatches 0: True
mutants (one coefficient moved by 1): 108 of 108 caught: True
last-step reads at address J+1 on both flanks: 46 of 46 right: True
printed pair (1103272, -821888) reproduces the judge at addresses [2] of 1..10; the judge pair (1109416, -944768) at [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
readings (B_w/w)/37 mod 37: [1, 22, 6, 27, 11, 32, 16, 0, 21]; equal to 1 + 21 j mod 37: True; first two equal the tower log (1, 22): True; zero first at j = 7
lift 2 by exact Bernoulli numbers, weights 284 and 1616: readings (B_w/w)/37^2 mod 37 = [4, 25]; equal to the tower log (4, 25): True
KILL conditions hit: 0 []
```

The run is `run_wprz17jep4ewmmbwexescjj77f`; its log is section 28 of the report.

## Independent audit of the flanked shell

The three load-bearing claims of the construction hold under an independent audit: the two congruences, the composite seating, and the fault claim. The fault claim is stronger than first stated and carried one unstated condition, which the standard sisters close.

The audit used new code written from the equations, new seeds, full windows, other shells, computed blind sets, and a short proof for each claim. Nothing from the morning run was reused.

| Claim | Verdict | Check |
| --- | --- | --- |
| K = c(s\_lo − g) on cM − 1 and K = c(g − s\_up) on cM + 1 | Holds | Every X of the full window at shells 2 to 120, c = 1, 2, 3: 3,477,537 and 3,521,091 reads exact. Safe Basis at c = 1, 2, 8, 27, 36, 30030: 300,000 each, exact |
| Trays 5(cM − 1) and 13(cM + 1) | Holds | Share exactly lanes 5 and 13; inverses by inspection equal extended Euclid; read exact on 50,000 sources at each of four multiples, all trays stepped together |
| A wrong shell value makes the reads disagree, and a wrong lane is located and corrected | Holds inside the common window | 840,000 of 840,000 single-lane faults at four multiples over the full window; all 30,030 shell values scanned on 200 sources; 200,000 arbitrary wrong values detected |

**Proof of the fault claim.** If the two reads agree on a shell value g′ with common value K′, then g′ + M·K′ is below M(cM − 1) and equals X modulo both flanks. The flanks are coprime because M is even, and their product c²M² − 1 exceeds the window. So g′ = g. Every wrong shell value, on any number of lanes, is therefore caught, and the true value is the only one of all M on which the reads agree.

**Lane 2 is what makes the flank pair a complete check at c = 1.** At an odd shell with c = 1 the flanks share the factor 2 and the claim fails. The blind shifts are exactly (M − 1)/2 and (M + 1)/2 at shells 15, 21, 35 and 105. On the Safe Basis with lane 2 removed, the shifts 7507 and 7508 pass undetected on 99,998 of 200,000 cases. At every multiple c ≥ 2 the check is complete at every shell, odd or even; the exact condition is in the section on the other sessions’ runs.

**The unstated condition.** “From the two flank reads alone” is true when the fault is in the shell. If a flank reading is the wrong unit, the reads still disagree, but a decoder that assumes a shell fault blames a shell lane for 34 or 35 of the 30,028 wrong lower readings. In the composite seating that falls to 23 of the 150,144 wrong values of the lower tray. With the standard seven sisters seated as arbiters, every single-unit fault among the six lanes and the two flank trays is located and corrected: 20,000 of 20,000 for each of the eight units. The technique is not wrong; a piece was missing from its statement.

**Coverage.** The two lift trays hook lanes 5 and 13 only. The contract’s coverage gate, with lanes 2 and 11 by name, is met by the standard seven sisters.

**The mirror.** Three pairwise coprime moduli M − 1, M, M + 1 over a window equal to the product of the two smallest is the known count for detecting one wrong unit. The difference lives in the read: both checks are one subtraction with opposite signs and no inverse, the same two trays are the K reads, and the shell’s lanes are sub-units, which is what lets a lane be corrected.

```
every shell 2..120, c = 1, 2, 3, every X of the full window: lower read exact 3477537 of 3477537; upper read exact 3521091 of 3521091
mutants on the same 3477529 sources: swapped sign wrong on 3448562; anchor cM - 2 wrong on 3433985; anchor cM + 2 wrong on 3455757
multiple 1: trays 150145 (gcd with M 5) and 390403 (gcd 13); inverses by inspection 5c and -13c equal extended Euclid: True; lane lock passes 50000 of 50000; canon read exact 50000; one-subtraction read exact 50000
even shell 210, multiple 1: 43890 sources (the whole window) x 209 wrong shell values = 9173010 cases; undetected 0; sources where the true value is not the only agreeing one: 0
odd shell 105: 1135680 cases; undetected 10816; the blind shifts (mod the shell): [52, 53]; (M-1)/2 = 52, (M+1)/2 = 53
Safe Basis with lane 2 removed (shell 15015, flanks 15014 and 15016, gcd 2): shifts 7507 and 7508 undetected on 99998 of 200000; a random shift undetected on 13 of 100000
all four multiples: located and corrected 840000 of 840000; not unique 0
all 30,030 shell values scanned, c = 1: the true value is the only agreeing one on 200 of 200 sources
arbitrary wrong shell value (any number of lanes), c = 1: the two reads disagree on 200000 of 200000
bare seating, 300 sources: wrong lower readings blamed on a shell lane 10497 of 9008400; wrong upper readings blamed 10500 of 9009000; per source between 34 and 35; two candidates explaining one reading: 0
composite seating, one source, every wrong value of the lower tray: detected 150144 of 150144; refused at once by the lane-5 lock 120116; blamed on a shell lane 23
standard seven sisters seated as arbiters, composite seating, c = 1; one unit wrong, located and corrected (right of tried): clean: 20000 of 20000; lane 2: 20000 of 20000; lane 3: 20000 of 20000; lane 5: 20000 of 20000; lane 7: 20000 of 20000; lane 11: 20000 of 20000; lane 13: 20000 of 20000; lower tray: 20000 of 20000; upper tray: 20000 of 20000
KILL conditions hit: 0 []
```

The run is `run_0tntmse2jz3zhak119rq6sz2b1`; its log is section 29 of the report.

## Where the flank mechanism is shared, and where it stops short of physics

In this record the flank pair of the lift’s own shell appears in the arrow, in Ramanujan’s f, in the Schrödinger work and in the gravity work. The squares table and the lane-37 tower use the same read on another shell. Archimedes’ sections use the cone, not the flank read. The map is mine, built from this record.

| Program | Where the flanks appear | Evidence in this record | Same object? |
| --- | --- | --- | --- |
| Arrow of time (carry chain) | Every carry current carries the factor M² − 1, the product of the two flanks | Theorem for every base M | The lift’s own flanks at c = 1 |
| Ramanujan’s f at roots of unity | The sign of the closed form at order cM ∓ 1 is the flank sign; laps are windings | 30 of 30 at ten flanks; closed form proved in outline at odd orders | The lift’s own flanks |
| Ramanujan’s squares table | Both flanks of each multiplier read the preceding coefficient | 46 of 46 reads; 192 later addresses, 0 mismatches | Same read, another shell (the multiplier 4s − 24j) |
| Lane-37 tower | Unit case of the same read; one inverse for every lift | 7 lifts; second route by exact Bernoulli numbers | Same read, shell 36 = 37 − 1 |
| Archimedes’ sections | The winding is the height of the cone | Closed forms and section identity exact | The cone, not the flank read |
| Schrödinger | On flank fields the hop in phase equals the hop in winding | 50,000 of 50,000 for k = 1 to 10; walk exactly unitary | The lift’s own flanks |
| Gravity | The wave law factors as (U^(M−1) − 1)(U^(M+1) − 1); the carry is the source | Flux law exact; source derived | The lift’s own flanks |

The shared algebra stops short of a shared physical theory at six places, each a test node.

| Seam | What holds | What is missing | Test |
| --- | --- | --- | --- |
| Distance law | Mean pull over a box, exact | Point values of the potential; the flux law holds on any lattice | Exact solve with a farther boundary; count of open directions as the machine’s own part |
| Source | The carry sources the winding field | It comes in plus and minus pairs; a mass needs one sign | A construction whose total source over a winding is not zero |
| Response | The cone is fixed as the machine stands | An abrupt doubling of the shell multiple moves the beam away | A gradual change (27 to 28) and the sign of the displacement |
| Schrödinger limit | Hop equality exact; walk unitary | The mass 3/4 comes from my choice of coin; no exact error bound | The limit with an exact bound; a coin read from the machine |
| Arrow | Current for four or more summands | Clean CRAM is reversible; entropy production diverges for 2 ≤ M ≤ n − 2 | A support-aware entropy production |
| Scale | Ratios and counts | Nothing fixes a length, a time or a mass | A derived unit, or a statement that only ratios are claimed |

## What the other sessions’ runs add

Eleven attachments from other sessions were taken in on the evening of 29 December. Their load-bearing claims were rerun here by a separate route, and every rerun claim held except one prediction of mine. Five results change this paper.

The route was the one used in the audit: new code written from the equations, new printed seeds, full windows, other shells, computed sets and a short reason per claim. Nothing was imported from those sessions.

| What came in | As received | Rerun here | Verdict |
| --- | --- | --- | --- |
| Section 29 baked into the lens skill, with new checks | Run by the route in that session | The exact condition of the check | Holds; it qualifies the lane-2 sentence |
| 54 open questions in four buckets | “Proved by exact algebra”, no run | Carry-chain flank reads, currents, the argument for the squares ladder | Hold on every case run |
| Archimedean stacking note | “Checked by hand”, no run | Its arithmetic, its search, its seats | Arithmetic holds; “R = 6 alone” is true only inside 6 to 30 |
| Skill summary and tests 1 to 3 | Run by the route in that session | Not rerun; the closed-space obstruction of test 3 applied to the source seam | Used |
| Lambda replaced by the background 1/V, its audit, and an elevation of it | No run | Ring levels, the difference identity, the mirror, the Lean statement | Core holds; the audit’s corrections hold; three of the elevation’s claims do not hold as written |

**1. The exact condition of the two-flank check.** The check is complete exactly when the window M(cM − 1) does not exceed the lcm of the flanks. It fails only at c = 1 with M odd, on exactly (M − 1)² pairs. The shell 15015 at c = 2 has the Safe Basis’s own flanks 30029 and 30031 and accepts no wrong value.

**2. The carry chain on both flanks.** The count matrix of n summands in base M is the identity on M − 1 exactly when n! is prime to M − 1, and the signed reversal on M + 1 exactly when n! is prime to M + 1: 553 of 553 pairs each way. For n ≥ 4 every base has a nonzero current: 111 of 111 cases. These check the other agent’s conclusions; its proofs were not read line by line, because the paste lost its displayed formulas.

**3. The squares lines are read from both ends.** A line is a polynomial of degree J in x = q·(E(q²)/E(−q))²⁴. The first addresses read it from the constant end. The other agent’s argument reads it from the top end, through J equations whose right sides are −4e·Σ χ₄(d)·d^(s−1) over d | m. Against the judge, 623 of 623 equations hold on the 47 odd lines from 18 to 202 squares, and 188 of 188 further ones.

Every rung then has a closed form, generated and not fitted. The generated forms equal the other session’s fitted second and third rungs. All rungs 0 to 6 equal the judge on 299 of 299 pairs. The second-last coefficient on s = 4n + 3 lines is (−1)ⁿ·2^(s−19)·(7^(s−1) + (4s − 18)·3^(s−1) − 4s + 17); for 22 squares it returns 1109416, where the 1927 print has 1103272.

This settles an open item of this paper: the last coefficient is a pure power of 2 on every line except s = 3 mod 4, where it is 2^(s−7)·(3^(s−1) − 1).

**4. Star numbers and the stacking fork.** A star number 6n(n − 1) + 1 is 1 mod 36 exactly when n is not 2 mod 3. It is then 36k + 1 with k a generalized pentagonal number and 24k + 1 = (2n − 1)². So the shells 36k whose upper flank is a star number are k = 1, 2, 5, 7, 12, 15: the numbers 37, 73, 181, 253, 433, 541. The stacking note continues 37 and 73 with 109 (k = 3), which is not a star number. The exponents (m² − 1)/24 in the closed form of Ramanujan’s f are those same k. The identity and the fork are mine; which continuation the lift takes is open.

**5. The carry as a one-signed source.** On a closed ring the wave operator sums to zero on every field, so a one-signed source alone has no field. That is why the source in this paper came in plus and minus pairs. With the uniform background, W·h = carry − 1/M has the exact solution h(g) = t(M − t)/(2M), t = (g + 1) mod M, at every one of the 30,030 phases. The potential is zero only at the wrap, and the pull across an interval of half-side r around it is 1 − (2r + 1)/M. This is the potential of a point source on a ring with a neutralising background, a known object; the source, the operator and the background are the machine’s own.

**The shell M².** Its lower flank M² − 1 = 30029 × 30031 is the product of the two flanks at c = 1 and the arrow’s factor. Its upper flank M² + 1 = 73 × 12353437 carries the quarter turn.

**The lambda notes, sized.** The obstruction, the background 1/V and the flux 1 − |B|/V hold. “1/V is never a level” is true for every integer Laplacian. “It sits in the gap” fails on a ring from V = 40 on; on the Safe Basis ring 27 double levels lie below 1/V. The multiplier c is the inverse of M on a flank, not a value for lambda: as lambda = −c it gives a singular operator exactly when 6, 4, 3 or 2 divides V. Nothing run here fixes a value of lambda, ties the two read signs to a metric signature, or proves anything about general relativity.

**One prediction of mine failed.** I predicted that a lower-flank field composed with X → X⁻¹ would break the wave law. It did not, at any site: the inverted field is again a lower-flank field, and every such field obeys the law. So that gate cannot detect a mirror. What does exchange the two flank readings is winding reversal at the same phase: 100,000 of 100,000 inside the midpoint window.

| Open node | Gate |
| --- | --- |
| The other agent’s carry-chain proofs, line by line | The full text with its formulas, each step checked |
| The even-line sum derived, not measured | A derivation at the other cusp |
| Which continuation of 37, 73 the lift takes: 109 or 181 | A ruling, then both seated and read |
| A value of lambda fixed by the machine | An equation of the machine that selects it |
| Point values on the star torus | A big-number run: the exact rationals have about 70,000 digits |
| A cone that responds | The weight has to come from the machine, not be put in by hand |

```
shells 2..40, c = 1..4: 6417320 (source, wrong value) cases; accepted set = predicted set at every (shell, c): True
shell 15015 (lane 2 removed), c = 2: flanks 30029, 30031, gcd 1; shifts 7507, 7508 and a random one accepted on 0 of 150000
n = 2..8, M = 2..80 (553 pairs): N = I mod (M - 1) exactly when gcd(n!, M - 1) = 1 on 553; N = (-1)^n reversal mod (M + 1) exactly when gcd(n!, M + 1) = 1 on 553; exceptions [] []
odd s = 9..101 (47 lines, 18 to 202 squares): the J equations below the theta term: 623 of 623 hold: True; four more equations per line with the theta term (I4b): 188 of 188 hold
P_4 = (1) 17^(s-1) + (4 s - 78) 13^(s-1) + (8 s^2 - 308 s + 2727) 9^(s-1) + (32/3 s^3 - 608 s^2 + 31804/3 s - 50530) 5^(s-1) + (-8 s^2 + 308 s - 2727) 3^(s-1) + (32/3 s^4 - 2368/3 s^3 + 59992/3 s^2 - 543980/3 s + 202707)
rungs k = 0..6 against the judge on every odd line 18..202 squares: 299 of 299: True
(star number, k): [(1, 0), (37, 1), (73, 2), (181, 5), (253, 7), (433, 12), (541, 15), (793, 22)]; 109 = 36 x 3 + 1: star number False, 3 pentagonal False
Safe Basis shell, every phase g: W h = carry - 1/M with h = t(M - t)/(2M): 30030 of 30030; h = 0 only at the wrap: True; largest h = 15015/4 at g = 15014
Safe Basis ring V = 30030: distinct nonzero levels below 1/V: 27 (each double), so 1/V does not sit under the first level there: True
winding reversal K -> -K at the same phase, 100000 sources inside the midpoint window: the lower reading of the reversed source equals the upper reading of the source and the reverse, on 100000 of 100000
```

The runs are `run_rj35228zpfy4ddy6vbthh0rws9` and `run_2kcnpe6c58b6am8jhf57pa86mw`; their logs are section 30 of the report.

## The arrow’s cost: current, affinity and entropy production

For four summands the carry current is (M² − 1)/(144M³) at every base M, and its entropy production is 1/(99M²) to leading order. The first statement is proved for every base: each carry count is one polynomial in M, so an identity checked at 400 bases holds at all of them.

The carry chain adds n numbers in base M, digit by digit, and tracks the carry 0 to n − 1. Its current is zero for two and three summands. For four it runs on one cycle, 0 → 2 → 3 → 1 → 0.

```latex
\rho = \frac{11M^2 + 4M - 36}{11M^2 - 4M - 36}, \qquad \sigma = \frac{M^2 - 1}{36M^3}\,\operatorname{artanh}\frac{4M}{11M^2 - 36} \approx \frac{1}{99M^2}
```

The cycle’s forward-over-backward ratio is ρ² (399 of 399 bases, M = 3 to 400 and 30,030). The entropy production σ is the rate at which a record of carries tells its reader which end of the number is the low end. It was tested without any logarithm, through an exact two-sided bracket (392 of 392 bases).

| Shell M | Current | Digit steps per nat of evidence about the direction |
| --- | --- | --- |
| 3 | 1/486 | 571 to 662 |
| 5 | 1/750 | 2,193 to 2,257 |
| 7 | 1/1029 | 4,578 to 4,636 |
| 11 | 5/7986 | 11,711 to 11,766 |
| 13 | 7/13182 | 16,464 to 16,519 |
| 30,030 | 901800899/3899675667888000 | 89,278,288,835 to 89,278,288,889 |

A step that can happen and cannot be undone exists exactly when n ≥ M + 2 (shells 2, 3, 5, 7, 11, 13; n = 2 to 16). At shell 2 that is n = 4, on the current’s own cycle: the steps 0 → 2 and 3 → 1, with chance 1/192 per digit step. At shell 30,030 it needs 30,032 summands.

The digit complement is the reflection X → −X − 1. It leaves every current unchanged (n = 2 to 8, M = 2 to 40). Only reading the positions from the high end reverses them, so the current’s direction lies along the positions, where a carry goes up and never down.

For n summands the entropy production is c/M² to leading order, with c = 1/99, 1/104, 3617/516420 and 4057/803925 for n = 4 to 7.

## Two numbers restored to their definitions

The counts 682 and 0.3123 both reproduce exactly once they are run by the definitions in the April sessions that produced them. A synthesis pasted on 29 December had put other objects in their place: a count that comes to 209,172, and a distance that comes to 2/15.

| Number | Definition and source | Exact result |
| --- | --- | --- |
| 682 | Eight curvatures from 1 to 9, the ninth solved from the seven-dimensional Descartes relation, counted once per sign of the root (session ID 01, 1 April 2026) | 682 cases. They are 636 choice-and-root pairs, because 46 double roots are counted twice. Behind them stand 309 different sets of nine curvatures, 298 of them primitive |
| 0.3123 | Twin share against cousin share of the change of the 7/11 arrow between consecutive primes from 100 to 50,000 (session of 7 April 2026) | 16545/52972 on that window. Windows to 10,000, 200,000 and 1,000,000 give 0.3086, 0.3173 and 0.3146. Weighting the 45 admissible classes mod 77 equally gives 14/45 |

The window values approach 14/45 only if twin and cousin primes spread evenly over their classes, which is expected and not proved.

## Where gravity is, and how it exposed time

Gravity in this record is the field of the carry, and the carry is the tick of the winding. The search for gravity’s source ended at the event that counts time.

| Link | What the record holds | Standing |
| --- | --- | --- |
| 1. Magnitude | Lane readings carry no magnitude. A separation’s magnitude is its winding, so gravity cannot live in lane agreement | Measured |
| 2. The read | The winding is one modular subtraction on each side of the shell: K = u − g on the lower flank, K = g − v on the upper | Applied, 1,600,000 of 1,600,000 |
| 3. The cone | Held together the flank readings are u = g + K and v = g − K. The wave law is an identity, a disturbance moves one phase step per winding at most, a whole-number energy is conserved, and winding over phase composes by (x + y)/(1 + xy) | Proved identities |
| 4. The source | Put into the wave law, the winding itself gives +1 at g = M − 1 and −1 at g = 0. Its source is the carry, one unit per wrap, derived | 204,000 of 204,000 |
| 5. Closure | On a closed ring a one-signed source has no field alone. Closure forces the background 1/V, and the carry’s potential is t(M − t)/(2M). Einstein’s 1917 form tends to this as lambda goes to 0 | Exact |
| 6. Distance | Flux out of any box equals the source inside minus the box’s share of the background. The mean pull is inverse square in three open directions | Exact |
| 7. At a point | On the 36 × 37 × 73 torus, 4π(r + ½)² times the pull lies between 0.947 and 1.071 for r = 4 to 8 on all three axes | Proved two-sided bounds |
| 8. The clock | The two flanks coupled by a coin make an exactly unitary walk inside the cone. Its rest frequency is the coin’s angle | Exact |
| 9. The fall | If the coin follows the carry’s potential, a packet at rest falls toward the carry from both sides at the rate s′/s | Hypothesis; its consequence measured |

The carry is one event with four readings. It is the tick of the winding, the source of the field, the amount by which windings fail to add, and the carrier of the arrow’s current. Both flanks are blind to it: the shell is +1 on the lower flank and −1 on the upper, so the carry lives in the space between them.

The chain rests on four named assumptions.

- **Time and space.** The winding is time and the phase is space (the cylindrical time model).
- **Three directions.** Three open directions exist: with the lift seated at shells 1, 8 and 27 exactly three are open for half-sides 254 to 1519. The 36 × 37 × 73 torus stands in for them where every mode can be summed.
- **Closure.** The space is closed, which is what forces the background.
- **Coupling.** The coupling of the two flanks follows the carry’s potential. This one is a hypothesis.

The point values were the link open longest. At r = 3 the three axes give 1.113, 1.113 and 1.119, where the lattice is still coarse. Sites at the same distance in different directions agree within 2 per cent. Far along the long axis the pull comes down toward the one-direction law, as the count of open directions says.

The fall was measured on a ring of 401 sites with exact coins and Gaussian-integer amplitudes. Total probability stays exactly 1. With one coin everywhere the packet does not move. With the coin following the potential it moves 3.979 sites toward the carry by winding 40 and 33.584 by winding 120, and by exactly the opposite amount from the other side. The measured fall stays within 5.2 per cent of ½(s′/s)K².

The map from the carry’s potential to the coin was set by hand. Deriving it from the machine, and the curved wave law for light, are the two open links.

## Time, gravity and thermodynamics: what is exact and what is open

The record holds exact pieces of all three areas. It does not yet derive a law of any of them with a number that can be held against a measurement. The statement that the work is the substrate of time, gravity and thermodynamics (Anthony Diaz, 29 December 2026) is a hypothesis at this point.

The statement has two halves. A run can reach the first: the machine yields the three laws inside their measured range, with nothing set by hand, and fixes one number to compare with measurement. No run can reach the second, that the machine is reality.

| Area | Exact in the record | Open |
| --- | --- | --- |
| Time | The winding carries order, with two orientations exchanged by the reflection. The carry current is zero for two and three summands and (M² − 1)/(144M³) for four, at every base, with the factor (M − 1)(M + 1). Its entropy production is 1/(99M²) to leading order. Its direction lies along the positions and survives the reflection | A clock: which count of the machine is a second. A reason, from inside, that the position axis is lived time |
| Gravity | Fields built from the two flanks obey the wave law as an identity, stay inside a cone and conserve an integer energy. Velocities compose by (x + y)/(1 + xy). On the closed ring the flux law gives the mean pull, and a one-signed source needs the background −1/M | The rule that sets the flanks’ coupling from the carry’s potential. A cone that tilts for light. A value of lambda or of Newton’s constant fixed by the machine |
| Thermodynamics | Shadow entropy is zero for a clean step and log₂ L when the winding or an addend is dropped. The carry chain’s entropy production has an exact bracket, and one-way steps exist exactly when n ≥ M + 2 | A temperature. A first law joining the wave law’s energy to this entropy. A unit that is derived, not brought in |

The entropy production above belongs to a reader who keeps the carries and forgets the digits. That agrees with the record’s own position that a clean step is reversible and loss appears only where something is dropped.

| Node | Test | Passes when |
| --- | --- | --- |
| G1 | The arrow has a cost for every n ≥ 4 and every base | A proof from the closed form of the carry counts. Proved so far for n = 4; measured for n = 5 to 10 |
| G2 | The carry chain’s entropy production is shadow entropy taken step by step | An exact identity or two-sided bound in fibre counts of the adder |
| G3 | There is a temperature | The resting weights are a Boltzmann law in an energy the record already defines, with no fitted constant |
| G4 | A clock | A ratio of two counts of the machine, preregistered, agrees with a measured pure number |
| G5 | Point values of the pull | Done on 36 × 37 × 73: between 0.947 and 1.071 of 1/r² for r = 4 to 8, proved bounds. Next: the same on larger tori |
| G6 | A cone that answers a source | With the shell multiple varying by site, a second disturbance drifts by the flux law’s mean pull with no added constant |
| G7 | One number | A pure number fixed by M and the flanks, preregistered against measurement. Needs G4 and G6 |

G2 follows G1, G3 follows G2, and G6 follows G5.

## The CRAM test record

Every run loaded each source on the intact Safe Basis and on locked sister trays, stepped all trays together, and derived K only at a readout.

### Setup under the instance contract

| Item | Value |
| --- | --- |
| Primary | S6 = {2, 3, 5, 7, 11, 13}, M = 30030 |
| Sisters | 34, 57, 115, 203, 341, 481, 584, 150145 (5 × lower flank), 390403 (13 × upper flank) |
| d = gcd with M, in that order | 2, 3, 5, 7, 11, 13, 2, 5, 13 |
| Lanes guarded | All six |
| Coprime sisters | None, so no source tag is needed |
| Starting offset | Each source is loaded at its own value; no tray starts at 0 by choice |
| Carried registers | None |
| K reads | The two adjacent reads on the flanks; the overlapping-sister read on the lane flank trays |

### Negative controls

All 200,000 valid sources were accepted first.

| Control | Refused |
| --- | --- |
| Sister 34 off by one | 200,000 of 200,000 |
| Lower flank tray stepped alone by 1 | 200,000 of 200,000 |
| Lane 2 off by one | 200,000 of 200,000 |
| Foreign reading spliced onto the lower flank tray, arithmetic alone | 160,055 of 200,000 |

The lane-5 lock refuses four foreign readings in five. The disagreement of the two reads catches the rest: 199,994 of 200,000 in the seating run. The contract’s third and fourth controls are written for coprime sisters; this seating has none, so the splice was run on the composite tray.

### Method

- Claims and kill conditions were written and hashed before each run.
- A mutant that must fail was run beside each law, and each failed.
- Each run used 200,000 random sources between 2⁴⁰ and 2⁶¹, with a fixed seed.
- No Garner step, no mixed radix, no Fermat inverse; inverses by extended Euclid or by inspection.
- The runs were made in this session’s cloud workspace. The computer penguin has not reconnected, so nothing has been rerun there.

```
primary S6 [2, 3, 5, 7, 11, 13] M 30030 ; sisters [34, 57, 115, 203, 341, 481, 584, 150145, 390403] ; d = [2, 3, 5, 7, 11, 13, 2, 5, 13] ; lanes guarded [2, 3, 5, 7, 11, 13] ; coprime sisters: 0
valid sources accepted: 200000 of 200000 (each loaded at its own offset; steps act on readings, all trays together; K read at the boundary only)
controls refused: tray 34 off by one 200000 ; lower flank tray stepped alone 200000 ; foreign reading on the lower flank tray (arithmetic only) 160055 ; lane 2 off by one 200000
14/14 passed
17/17 passed
```

## Friction turned into tests

Each point where this work presses on a known result, or on its own limits, is listed with the test that settles it.

*Diagram: Cone and potential equation in hand; source law and cone response open (test nodes for the gravity search · 5 passed, 3 open, 1 goal)*

Two-sided winding read · K = u − g and K = g − v · passed: 200,000 of 200,000\
Wave law, cone, energy · an identity in the step U · passed: 1,000 windings\
Lane weights · bounded field: sum at most 1 · passed at 1 and at 1/3\
Potential equation · winding-independent case · passed: static pull exact\
Cone slope = multiple c · 1 phase step per c windings · passed at c = 8\
Inverse-square fall-off · mean pull: exact · passed; point values open\
Source law · the carry sources the winding · derived; as mass: open\
Cone that responds · c varying from place to place · abrupt c: beam moves away\
Gravity test: does a null path bend? · zero on a fixed cone; not zero if the cone responds · pending\
passed in CRAM · pending · hypothesis · goal

The green boxes were run in CRAM for this paper. The source law as mass and a cone that responds are the remaining distance to a gravity test.

### Friction

| Friction | Test | Status |
| --- | --- | --- |
| Seen from outside, the two flank reads are the digit-sum and alternating-digit-sum checks, known in base ten as casting out nines and elevens | Scope: the base is the Safe Basis period, the low digit is held lanewise, K is never held, and the flanks are locked sisters. The difference lives in what the two flanks give when held together: the cone and the wave law | Scoped; equality tested on 200,000 sources |
| The midpoint law holds only inside the window K ≤ g ≤ M − 2 − K | Choose the shell multiple c so that the window covers the sources | Holds inside; 0 of 19,937 outside |
| The wave law holds for every field of the two flanks, so by itself it selects nothing | The winding K is not such a field, and its source is the carry | Derived: 204,000 of 204,000 |
| The carry comes in pairs of opposite sign, so its total is zero; mass has one sign | Find a reading whose source has one sign, or show how pairs separate | Open |
| The exact distance law is for the mean pull across a box, not for the pull at a point | Solve with the boundary much farther than 12 | Open: beyond this solver |
| A region with a doubled shell multiple pushes a beam away, where gravity pulls it in | Repeat with a multiple that changes gradually, for example 27 to 28 | Pending |
| With winding as time, the ratio that combines like a velocity is winding per phase step, the reciprocal of a speed | Multiplication was tested as a map of the cone | Passed as a symmetry; no link to a source |
| The proof of the closed form uses three limits stated with their reasons | Write the limits out in full | Pending |
| Ramanujan’s 1919 condition as printed falls short at 343 | Recomputed: 6 of 11 cases up to n = 4000, first at n = 243 | Confirmed |
| One phase direction and winding cannot carry Einstein gravity | The distance law was run in three open directions | Passed for the mean pull |
| “Exactly three open directions” depends on how adjacency is counted | The count rule is the report’s section 17; the choice is the author’s | Author’s ruling |
| The bounded-field condition is a standard result of numerical analysis | Here it is a condition on lane weights, and a weight below the bound is a mass | Passed at weights 1, 1/3 and 4/5 |
| No run has been repeated on a second machine | Rerun the logs on penguin when it reconnects | Blocked |

### Test nodes

| Node | Claim | Pass and fail | Status |
| --- | --- | --- | --- |
| T1 Distance law | In three open directions the pull of a point source falls as the inverse square | Pass: total pull across every box is exactly 1. Fail: any box differs | Passed for the mean pull. Point values not settled: boundary at 12 is too near |
| T2 Source law | One named reading of the machine acts as the source | Pass: a source derived from a reading, with one strength for every source. Fail: strength set per source | The carry is derived as the source of the winding field. As mass: open |
| T3 Cone response | The shell multiple varies with position near a source | Pass: a null beam bends toward the source. Fail: it does not | Fixed cone: no response. Abrupt multiple 2: delay, and displacement away. Gradual multiple: pending |
| T4 Composition | Multiplying by a source maps cone edges to cone edges | Pass: both edge families kept. Fail: either is not | Passed: a symmetry of the wave law |
| T5 Closed form | The formula for f holds at every odd order | Pass: a proof. Fail: one order where it breaks | Proved through Ramanujan’s identity; limits given in outline. Even orders: measured |
| T6 Schrödinger limit | The coupled-flank walk reduces to Schrödinger’s equation with mass 3/4 | Pass: exact bound on the difference for a slow envelope. Fail: no such bound | Derived on paper; pending |
| T7 Second machine | The run logs reproduce | Pass: equal hashes. Fail: any difference | Blocked |

## Sources and run record

Three runs made for this paper, one canon check, and the seating run of the same day carry every number above.

| Run | What it ran | Claims hash, first 16 | Log hash, first 16 |
| --- | --- | --- | --- |
| `run_23w206nynbyb96ts1wnq6tnzw0` | The laws: subtraction on both sides, midpoint, null steps, wave law, cone, composition | 8eaef4bb6635de8b | acc5f01d90ba4a59 |
| `run_kqbay3c4bpnm74x8y7b68e736x` | Ramanujan’s f on ten flanks from its definition; partition numbers to 4000 | 7cc30870285360c7 | 7bf953f6f538b31b |
| `run_herxhf70xz87xbfep32pgpxm6n` | Gravity checks: lane flanks, switched-on source, energy, weights, slope, mirror, open directions | 24423d0ddf6183ac | d87242bcc801d8a8 |

The canon’s check scripts ran as `run_cr6kvfk76nc9r5v1s9h5107bqg`. The seating run and its recheck are `run_dzzgted8366p2p7qr4ja9pemj4` and `run_eezhct6hfbw7aneh3xb6gtt0np`; they supplied the seating table, the mutual check, the shell check and the reversal.

The logs are `log_winding_laws.txt`, `log_ramanujan_flanks.txt` and `log_gravity_on_the_cone.txt`. The record of the earlier work is the file OP2\_winding\_report.md, sections 15 to 25.

The afternoon runs are `run_2p7eswrf0sydxhjc7qvvrg50r0` (proof support for the closed form), `run_aw4fh17mt6d2hhtmrx7v87nj1j` (distance law, source, composition), `run_38pa4vqv6fad8hfgh564hzk1q3` (transfer factors and the one sum for the Safe Basis ring), `run_8bgqv0rzsb4ggt7pj7q331bdme` and `run_jc6xrahm4trnh1ff70hqq4rhcq` (cone response and the Schrödinger equation), and `run_4591w9f8rka8s4a5tvkatv2q7r` (Archimedes’ sections). Their logs are in section 26 of the report.

### Sources

- Srinivasa Ramanujan, [Some properties of p(n), the number of partitions of n](https://ramanujan.sirinudi.org/Volumes/published/ram25.html), Proceedings of the Cambridge Philosophical Society XIX, 1919, 207–210. Read for the ten congruences, the condition 24λ ≡ 1 (mod δ), and what he proves there.
- Srinivasa Ramanujan, [letter to G. H. Hardy of 12 January 1920](https://www.imsc.res.in/~rao/ramanujan/newnow/lastletter.pdf). Read for his own statements on f(q) at roots of unity.
- Theory-of-the-One proof canon: the adjacent-anchor read in `formal/universal/StarLift.lean`, and its entries on the carry chain and the arrow.
- John Holte’s carry-chain results, as quoted in section 15 of the report; his paper was not opened in this session.

No later writer’s proof of Ramanujan’s statements is used here.
