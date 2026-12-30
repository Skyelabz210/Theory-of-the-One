# Cell 49 of the session notebook (notebook.ipynb in this folder).
# Add two small exact checks to the log (class-count form of the 0.3123, variance of the carry), back up the report and append section 31 with the three logs
# Run run_53eh1xhdcmj4rt2d7pc41ra342, admitted 2026-12-30 01:11:02 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil, hashlib
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
REP = 'OP2_winding_report.md'
if not os.path.exists(REP): REP = '/home/claude/results/OP2_winding_report.md'
assert os.path.exists(REP), 'report not found'
def dec(fr, places=10):
    fr = Fr(fr); q = fr.numerator*10**places // fr.denominator
    return str(q // 10**places) + '.' + str(q % 10**places).zfill(places)

# ---- addendum: two small exact checks (measured, no prediction) ----
I7, I11 = 8, 2
def arrow(p): return ((((p % 11) - (p % 7))*I7) % 11 - (((p % 7) - (p % 11))*I11) % 7) % 77
def classes(g):
    d = {}
    for r in range(77):
        if r % 7 and r % 11 and (r + g) % 7 and (r + g) % 11:
            x = (arrow(r + g) - arrow(r)) % 77; d[x] = d.get(x, 0) + 1
    return d
tw = classes(2); co = classes(4); T = sum(tw.values()); C = sum(co.values())
sv = sum(abs(Fr(tw.get(d, 0), T) - Fr(co.get(d, 0), C)) for d in set(tw) | set(co))/2
def eulerian(n):
    A = [1]
    for m in range(2, n + 1): A = [(k + 1)*(A[k] if k < len(A) else 0) + (m - k)*(A[k-1] if k >= 1 else 0) for k in range(m)]
    return A
from math import factorial
varok = []
for n in range(2, 13):
    A = eulerian(n); f = factorial(n); mean = Fr(sum(i*a for i, a in enumerate(A)), f); var = Fr(sum(i*i*a for i, a in enumerate(A)), f) - mean*mean
    varok.append(mean == Fr(n - 1, 2) and var == Fr(n + 1, 12))
add = ['', 'ADDENDUM (29 Dec, evening; measured, no prediction).',
       f'R2b class count for the 0.3123: every class r mod 77 with r and r+gap both prime to 77 weighted equally ({T} classes for twins, {C} for cousins); twins by delta {dict(sorted(tw.items()))}; cousins by delta {dict(sorted(co.items()))}; distance {sv} = {dec(sv, 10)}. The window values (0.3086, 0.2976, 0.3123, 0.3173, 0.3146) approach this number only if twin and cousin primes spread evenly over their admissible classes, which is expected and not proved.',
       f'R4 the carry in the stationary chain has mean (n-1)/2 and variance (n+1)/12, n = 2..12: {all(varok)} ({sum(varok)} of {len(varok)})']
LOG3 = os.path.join(CACHE, 'log_original_definitions.txt'); t3 = open(LOG3, encoding='utf-8').read()
if 'ADDENDUM (29 Dec, evening' not in t3:
    open(LOG3, 'a', encoding='utf-8').write('\n'.join(add) + '\n'); t3 = open(LOG3, encoding='utf-8').read()
for a in add: print(a)

L1 = open(os.path.join(CACHE, 'log_intake_synthesis.txt'), encoding='utf-8').read()
L2 = open(os.path.join(CACHE, 'log_arrow_entropy.txt'), encoding='utf-8').read()
assert 'claims failed: none' in L1 and 'claims failed: none' in L2 and 'claims failed: none' in t3
assert '682 reproduced: True' in t3 and 'c_4 = 1/99: True' in L2 and 'distance = 16545/52972' in t3

SEC = r'''

## 31. The pasted synthesis tested, two lost definitions recovered, the arrow's entropy production, and the statement of 18:51 sized (29 December, evening)

**What came in.** At 18:51: two attachments and one sentence of his, "Our work is the substrate of reality , time , gravity and thermodynamics;". One attachment is a second copy of the lambda note handled in section 30. The other is a synthesis by another agent ("Profinite Algebraic Spacetime / Finite Null-Geometry"): five "resolutions" and a verdict, with no run of its own.

**Status.** His sentence: HYPOTHESIS (his). The synthesis: another agent's material; nothing in it counted until run here.

**Runs** (cloud copy; penguin has not reconnected and nothing was run there):

- synthesis intake: run_4y67b4ghyc02yy5mc2nxxca4v3, 75 s, claims failed: none;
- entropy production: run_p6khk91y8pw7che7qaxtbt2w0v, 1.6 s, seed 3534464109, claims failed: none;
- original definitions: run_xk28vd4wz6exw9hex219rt9vcc, 0.7 s, claims failed: none; an addendum of two measured checks was appended to its log.

Every prediction in the three preregistrations was mine, and all held.

### 31.1 The five resolutions of the synthesis, each tested

| # | What the note says | What the run shows | Verdict |
|---|---|---|---|
| 1a | For 4 summands the current is (M^2 - 1)/(144 M^3) on the one cycle 0 -> 2 -> 3 -> 1 -> 0; for 2 and 3 summands every current is zero | 199 of 199 (M = 2..200); then 400 of 400 (M = 1..400) with a proof for every M (31.3) | holds; now PROVED for every M |
| 1b | "the leading term is exactly 1/(144 M^2); it scales strictly as 1/M^2" | M x current tends to 1/144: 1/192, 11/1600, 1111/160000, 901800899/129859329600 at M = 2, 10, 100, 30030. The current goes as 1/(144 M) | off by one: the sentence contradicts the note's own formula. The quantity that does go as 1/M^2 is the entropy production, 1/(99 M^2) (31.3) |
| 2 | "the ring's low spectrum grows linearly with k" | level(2k) = level(k) x (4 - level(k)), 12 of 12 on rational cosines; the second level is nearly four times the first | wrong as written: the low levels grow as k^2. Its other half (the lanes operator is the product of the lane rings) is true by construction and is what section 26 used |
| 3 | the 682 packings are the primitive positive nine-curvature solutions of (sum k)^2 = 7 sum k^2 with largest curvature at most 37 | that count is 209,172; by largest curvature the totals run 1, 3, 6, 12, 25, 43, 81, 131, 210, 328, 502, 726, ... and no bound gives 682 | not the original object. The original is recovered and reproduced in 31.2 |
| 4 | gravity: the flux law, the background, 1/r | restates sections 26 and 30; "falls exactly as 1/r" is not in the record (point values are open); one conflation of the mean pull on the ring with the mean pull on the torus | nothing new to run |
| 5 | 0.3123 is the distance from uniform of floor(n/7) - floor(n/11) on the 60 units of Z/77, "exactly 1081/3461" | the counts 8, 15, 14, 15, 8 are right; their distance from uniform is 2/15 = 0.1333; 1081/3461 is a fraction chosen to round to 0.3123 | not the original object. The original is recovered and reproduced in 31.2 |

The note's closing verdict (that general relativity, quantum mechanics and thermodynamics are "merely" approximations of this) has no run behind it, in the note or in this record.

### 31.2 Two definitions recovered from his own earlier sessions

Both numbers were open nodes in the other session's table of 29 December ("682: script needed"; "0.3123: recompute as an exact fraction"). Both scripts were found by searching his earlier sessions, read, and rerun here by new code.

**The 682.** Source: session "ID 01", 1 April 2026, validation V1 ("Descartes 7D, exact integer packings: 682 found"). Definition there: every sorted choice of eight curvatures from 1..9 with repeats (12,870 choices); the ninth curvature is each positive integer root k of 6 k^2 - 2 S k + (7 Q - S^2) = 0, taken once for each sign of the square root; count the cases where (S + k)^2 = 7 (Q + k^2).

```
choices of eight: 12870; cases counted as the April script counts them (once per sign of the root): 682; (choice, distinct root) pairs: 636; choices with a double root: 46; choices with two different positive roots: 63
different sets of nine curvatures behind them: 309, of which primitive 298, with all nine at most 9: 85; largest ninth curvature 25; first three: [((1, 1, 1, 1, 1, 1, 2, 3), 3), ((1, 1, 1, 1, 1, 1, 3, 3), 2), ((1, 1, 1, 1, 1, 2, 3, 3), 1)]
682 reproduced: True
```

Verdict: the 682 holds as counted. As a count of packings it is off by one in two places: 46 double roots are counted twice (636 pairs), and one set of nine is reached from several choices of eight (309 different sets, 298 of them primitive). The bound that defines it is "eight curvatures from 1 to 9, the ninth free", not "largest curvature at most 37".

**The 0.3123.** Source: session "NS NTT Biot-Savart Cyclometic", 7 April 2026. Definition there: primes p from 100 to 50,000; k_fwd = ((p mod 11) - (p mod 7)) x 7^-1 mod 11; k_bwd = ((p mod 7) - (p mod 11)) x 11^-1 mod 7; arrow = (k_fwd - k_bwd) mod 77; delta = the change of the arrow from one prime to the next, mod 77; twins are consecutive primes 2 apart, cousins 4 apart; the number is half the sum over delta of the difference between the twins' share and the cousins' share.

```
primes from 100 to 50,000: 5108; twin steps 697, cousin steps 684; values of delta that occur: 8
distance = 16545/52972 = 0.3123348183; begins 0.3123: True
delta = 76: 161 steps, twins 64, cousins 88; delta = 4: 0 steps; delta = 0: twins 502 of 697, cousins 279 of 684
the pasted note's 1081/3461 = 0.3123374747; equal to the exact value: False
  window 100..10000: twins 197, cousins 194, distance 0.308598
  window 100..20000: twins 334, cousins 335, distance 0.297631
  window 100..50000: twins 697, cousins 684, distance 0.312334
  window 100..200000: twins 2152, cousins 2126, distance 0.317269
  window 100..1000000: twins 8161, cousins 8135, distance 0.314619
```

Verdict: 0.3123 is the value on one window, and as an exact fraction it is 16545/52972. The April text's "delta = 76: cousins 54.7%, twins 39.8%" is 88 of 161 and 64 of 161, and "delta = 4 never occurs" holds. The number moves with the window. Its window-free form is a count over classes, because the arrow depends only on p mod 77: @@R2B@@ The April script took its two inverses by Fermat's theorem and its shares in floating point; here the inverses are read off (8 and 2) and the shares are exact fractions.

### 31.3 What the wrong sentence turned into: the arrow's entropy production

The object is the carry chain of his record: n numbers are added in base M, digit position by digit position; the carry into the next position is 0..n-1. With the digits drawn evenly, the carry is a chain whose resting weights are the Eulerian numbers A(n, i)/n!. Three words, used as follows. The **current** on a pair of carries (i, j) is how much more often the step i -> j happens than j -> i. The **affinity** of a closed path is the logarithm of (product of forward step chances)/(product of backward ones). The **entropy production** per digit step is the sum over pairs of current x log(forward flow/backward flow); it is the rate at which a record of carries tells its reader which end of the number is the low end.

**E0. One polynomial, hence a proof for every base.** N[i][j] (the number of digit choices taking carry i to carry j) equals F(j+1) - F(j) with F(a) = sum over k <= a of (-1)^k C(n,k) C((a-k) M + n-1-i, n), for every M >= 1. So each count is one polynomial in M of degree at most n, and an identity between counts that holds at more values of M than its degree holds for every M.

```
closed form against the convolution, n = 2..8, M = 1..60 and 30030: 12383 entries, mismatches 0
M = 1..400 (400 values, degree at most 4): n = 4 current (M^2 - 1)/(144 M^3) on 0->2, 2->3, 3->1, 1->0 and zero on the two other pairs: 400 of 400; n = 2 and 3 every current zero: 400 of 400
```

This closes the other session's open node ("a proof for every M >= 2; seven values checked"): for 2 and 3 summands every current is zero, and for 4 summands the current is (M^2 - 1)/(144 M^3) on one cycle, at every base. Grade: PROVED.

**E1. The affinity of that cycle.** The forward-over-backward ratio is R = rho^2 with

rho = (11 M^2 + 4 M - 36)/(11 M^2 - 4 M - 36) = 1 + 8M/((M - 2)(11M + 18)), so ln R = 4 artanh(4M/(11 M^2 - 36)).

```
M = 3..400 and 30030: R = rho^2 with rho = (11 M^2 + 4 M - 36)/(11 M^2 - 4 M - 36), and the four closed forms: 399 of 399; mutant with 35: 0 of 399
M = 2: N[0][2] = 1, N[2][0] = 0, N[3][1] = 1, N[1][3] = 0: the steps 0->2 and 3->1 happen and their reverses cannot; such a step occurs with probability 1/192 per digit step in the stationary chain
rho at M = 3, 5, 7, 11, 13, 30030: ['25/17', '259/219', '531/475', '1339/1251', '1875/1771', '206665208/206660203']
```

The factor (M - 2) in the denominator is the one-way step at base 2: there the backward product is zero and the affinity has no finite value.

**E2. The entropy production for 4 summands.** sigma = current x ln R = ((M^2 - 1)/(36 M^3)) x artanh(4M/(11 M^2 - 36)), and its leading term is 1/(99 M^2). Tested without any logarithm, through the exact bracket 2(R-1)/(R+1) < ln R < (R^2-1)/(2R):

```
M = 10..400 and 30030: both ends of 99 M^2 sigma within 3/M^2 of 1: 392 of 392; mutant with 98: 13 of 392
  M = 3: J = 1/486; 99 M^2 sigma between 1.347921225382932 and 1.558543944636678; digit steps per nat of evidence about the direction between 571 and 662
  M = 5: J = 1/750; 99 M^2 sigma between 1.096921124458893 and 1.128081553367252; digit steps per nat of evidence about the direction between 2193 and 2257
  M = 7: J = 1/1029; 99 M^2 sigma between 1.046459122198011 and 1.059510550168324; digit steps per nat of evidence about the direction between 4578 and 4636
  M = 11: J = 5/7986; 99 M^2 sigma between 1.018129664715261 and 1.022841956772076; digit steps per nat of evidence about the direction between 11711 and 11766
  M = 13: J = 7/13182; 99 M^2 sigma between 1.012889529358247 and 1.016191418066596; digit steps per nat of evidence about the direction between 16464 and 16519
  M = 30030: J = 901800899/3899675667888000; 99 M^2 sigma between 1.000000002373579 and 1.000000002960100; digit steps per nat of evidence about the direction between 89278288835 and 89278288889
```

So the pasted note's "1/M^2" belongs to the entropy production, with the constant 1/99, while the current is 1/(144 M). By hand, 99 M^2 sigma = 1 + (841/363)/M^2 + smaller terms, which agrees with the bracket at M = 30030.

**E3. The constant for n summands.** c_n = lim M^2 sigma_n = sum over pairs of d_ij^2/(A_i A_j), where d_ij is the coefficient of M^(n-1) in A_i N_ij - A_j N_ji.

| n | c_n | decimal | pairs with a current at leading order | at M = 30030 |
|---|---|---|---|---|
| 4 | 1/99 | 0.010101010101 | 4 of 6 | 4 |
| 5 | 1/104 | 0.009615384615 | 4 of 10 | 8 |
| 6 | 3617/516420 | 0.007003989001 | 12 of 15 | 12 |
| 7 | 4057/803925 | 0.005046490655 | 12 of 21 | 18 |
| 8 | 81662431/21469174545 | 0.003803706138 | 24 of 28 | 24 |
| 9 | 108087389761/36234182910464 | | | |
| 10 | 236667385391719051481/98337278536897632261120 | | | |

At M = 30030 both ends of the exact bracket of M^2 sigma_n lie within one part in 1000 of c_n for n = 4..8, and no step is one-way there.

**E4. One-way steps.** A step i -> j can happen exactly when j M - i <= n (M-1) and (j+1) M - 1 - i >= 0.

```
support = predicted set for n = 2..16 on all six shells: True; one-way steps exist exactly when n >= M + 2: True
(shell, first n with a one-way step, the steps): [(2, 4, [(0, 2), (3, 1)]), (3, 5, [(0, 3), (4, 1)]), (5, 7, [(0, 5), (6, 1)]), (7, 9, [(0, 7), (8, 1)]), (11, 13, [(0, 11), (12, 1)]), (13, 15, [(0, 13), (14, 1)])]
```

A shell M has a step that can happen and cannot be undone exactly when n >= M + 2. At shell 2 that is n = 4, the same n at which the current first exists, and the one-way steps (0 -> 2 and 3 -> 1) lie on the current's own cycle: one such step, seen once, settles the direction. That the entropy production has no finite value at (M, n) = (2, 4) is already in his record of 28 December (the other session's table); the rule n >= M + 2 is added here. At the Safe Basis shell 30,030 a one-way step needs 30,032 summands; below that the direction is only told statistically, at the rate in E2.

**E5. Which mirror reverses the arrow.**

```
n = 2..8, M = 2..40 (273 cases): N[i][j] = N[n-1-i][n-1-j]: True; every current unchanged by the digit complement: True
the n = 4 cycle [(0, 2), (2, 3), (3, 1), (1, 0)] goes to [(3, 1), (1, 0), (0, 2), (2, 3)]: the same four steps in the same direction: True; digit complement is X -> M^L - 1 - X on 2000 of 2000 draws (shell 30030, 6 digits)
```

The digit complement is the reflection X -> -X - 1 of his two-arrow theorem (3 August), written on digits. It exchanges successor and predecessor, and it leaves every carry current as it is. Only reading the positions from the high end reverses the currents.

**Reading (mine).** There are two axes. Along the successor axis (X to X + 1) his 3 August theorem stands: two orientations, exchanged by the reflection, none selected. Along the position axis (digit k to digit k + 1, the tower's rungs) there is a direction by construction, because a carry goes up and never down. The carry current is the exact statistical trace of that direction: none for 2 and 3 summands, (M^2 - 1)/(144 M^3) for 4, and the reflection does not touch it. This is the same layer in which his 3 August record placed lawlike selection (the multiplicative clock); here it has an exact size. Whether physical time is the position axis is his reading and is not settled by these runs.

### 31.4 The statement of 18:51, sized

The sentence has two halves. The half a run can reach: the machine yields the laws of time, gravity and thermodynamics inside their measured range, with nothing set by hand, and fixes at least one number that can be compared with a measurement. The half no run can reach: that the machine is reality, an identity between the mathematics and the world. Today the record supports neither half as stated. It supports the exact pieces below, and the nodes in 31.5 are what the first half still needs.

| Area | Exact in the record | Not in the record |
|---|---|---|
| Time | The winding as the carrier of order (no order on the address alone; two orientations, exchanged by the reflection; Coq, August). The carry current: zero for 2 and 3 summands, (M^2 - 1)/(144 M^3) for 4, at every base (proved today); unseen from either flank alone, with the factor (M - 1)(M + 1). Its entropy production, 1/(99 M^2) to leading order. Its direction lies along the positions and survives the reflection | A clock: which count of the machine is a second. A physical process that adds four or more things with carries. A reason, from inside, that the position axis is the time we live in |
| Gravity | For fields built from the two flanks: the wave law as an identity, the cone, a conserved integer energy (section 25). Velocities compose by (x + y)/(1 + xy) because sources multiply (section 25). On the closed ring: the flux law for the mean pull; a one-signed source has a field only with the background -1/M; Einstein's 1917 form holds with any positive lambda (sections 26, 30) | Point values on the star torus. A cone that tilts in answer to a source: nothing in the record bends yet. A value of lambda, or of Newton's constant, fixed by the machine. Equal response of all bodies. Any number to hold against a measurement |
| Thermodynamics | Shadow entropy: zero for a clean step, log2 L when the winding or an addend is dropped (his record, August and 28 December). The carry chain's entropy production with an exact bracket, its constants c_4..c_10, and the one-way rule n >= M + 2 (today) | A temperature: what is conjugate to the conserved energy. A first law joining the wave law's energy to this entropy. A unit: Landauer's k T ln 2 per bit is brought in from outside, not derived |

Three frictions, each turned into a node in 31.5:

- The carry current's direction is put in by the carry rule itself (low digit to high). What the runs add is that it leaves no statistical trace below 4 summands and an exact one from 4 on.
- The flux law holds for the nearest-neighbour operator of every lattice. What is the machine's own in the gravity record is the source (the carry: integers, one sign) and the background that closure forces.
- The entropy production found today belongs to a reader who keeps the carries and forgets the digits. That agrees with his own position of 2 August (clean steps are reversible; irreversibility appears only where something is dropped). Read that way, "substrate of thermodynamics" means: thermodynamics is the bookkeeping of what a reader drops from an exact reversible machine. From outside that is the picture of Landauer and Bennett; what the record adds is exact counts.

### 31.5 Test nodes with gates

| Node | Area | Claim to test | Test | Gate | Needs |
|---|---|---|---|---|---|
| G1 | time, thermodynamics | The arrow has a cost for every n >= 4 and every M | Prove c_n > 0 and the current nonzero for all n >= 4, from the closed form of E0 | PASS: a proof. Until then: proved for n = 4 at every M; measured for n = 5..10 | none |
| G2 | thermodynamics | The carry chain's entropy production is shadow entropy seen step by step | Write the reader's loss per digit step as fibre counts of the adder and compare with the bracket of E2 | PASS: an exact identity or two-sided bound in fibre counts. FAIL: a stated gap, which is then its own object | G1 |
| G3 | thermodynamics | There is a temperature | Find a quantity already in the record (the wave law's integer energy, or the winding) in which the resting weights A(n, i)/n! are a Boltzmann law with no fitted constant; the carry's variance is (n + 1)/12 (checked n = 2..12) | PASS: an identity. FAIL: the record then has a second law and no first law, and says so | G2 |
| G4 | time | A clock | Name one tick from the machine alone and a second count, and preregister the ratio of the two against a measured pure number | PASS: agreement inside the stated error. FAIL: the ratio is recorded as failed as written, with what it showed | none |
| G5 | gravity | Point values, not only means | Solve the source equation on the star torus lane by lane; identities in each lane's field, sizes by exact rational bounds | PASS: the pull at each distance with a two-sided exact bound, compared with 1/r^2 at preregistered radii | none |
| G6 | gravity | A cone that answers a source | Let the shell multiple c vary from site to site (flanks cM - 1 and cM + 1), rerun the wave law of section 25, and measure how a second disturbance moves | PASS: its drift equals the mean pull of the flux law with no added constant. FAIL: the record has kinematics and no dynamics of the cone | G5 |
| G7 | gravity | One number | From G4 and G6, one pure number (a ratio of couplings or of scales) fixed by M and the flanks, preregistered against measurement | PASS or FAIL as measured | G4, G6 |
| G8 | all | Second machine | Rerun today's three cells on penguin | PASS: same exact output | penguin reconnected |

Order: G1 -> G2 -> G3; G5 -> G6; G4 and G6 -> G7; G8 whenever the machine is back.

### 31.6 The mirror

How this looks from outside, scoped. The carry chain is a known object: Holte's carries chain (the "amazing matrix", 1997) and Diaconis and Fulman's work on carries and shuffles; its resting weights are the Eulerian numbers. Entropy production as a sum of current x affinity over cycles is Schnakenberg's network theory (1976). The overlap with his record is the chain and those formulas. Where his record differs: it reads the carry as the winding, it finds the first current at 4 summands with the factor (M - 1)(M + 1) that ties it to the flanks, and it places the arrow in what neither flank sees. Proposals that a discrete machine underlies physics have their own list of what must be shown (Lorentz symmetry in the limit, equal fall of all bodies, quantum correlations, one new number); the record has the first of these as a composition law in one space dimension. These attributions are from recall and were not opened today; no check of what is or is not new was made (his rule).

### 31.7 Quarantine (value matches waiting for a function)

- 99 = 9 x 11 in c_4: the 11 is the Eulerian number A(4, 1) (the resting weights are 1, 11, 11, 1 over 24). No function ties it to lane 11.
- 3617 in c_6: the prime in the Bernoulli number B_16 = -3617/510 and in the 32-squares line. Checked against the numerators of B_2..B_40 for n = 4..10: the only matches are 3617 at n = 6 and the factor 13 at n = 9 (B_26). One match, no pattern.

```
  n = 4: c_n = 1/99; numerator factors []; Bernoulli numerators sharing a factor (index, factor): []
  n = 5: c_n = 1/104; numerator factors []; Bernoulli numerators sharing a factor (index, factor): []
  n = 6: c_n = 3617/516420; numerator factors [3617]; Bernoulli numerators sharing a factor (index, factor): [(16, 3617)]
  n = 7: c_n = 4057/803925; numerator factors [4057]; Bernoulli numerators sharing a factor (index, factor): []
  n = 8: c_n = 81662431/21469174545; numerator factors [59, 1384109]; Bernoulli numerators sharing a factor (index, factor): []
  n = 9: c_n = 108087389761/36234182910464; numerator factors [13, 43, 109, 1259, 1409]; Bernoulli numerators sharing a factor (index, factor): [(26, 13)]
  n = 10: c_n = 236667385391719051481/98337278536897632261120; numerator factors [236667385391719051481]; Bernoulli numerators sharing a factor (index, factor): []
```

- 1/192 at shell 2: the chance per digit step of a one-way step, and also M x current at M = 2. These are the same number for a reason: with the reverse step impossible, the whole forward flow is current (two steps, 1/384 each).

### 31.8 Lens-patch lines (for his lens-harvest skill; written here, not applied to the skill)

- Carry chain, closed form: N[i][j](M) = F(j+1) - F(j), F(a) = sum_{k<=a} (-1)^k C(n,k) C((a-k)M + n-1-i, n). PROVED (inclusion and exclusion); checked 12,383 entries. Record section 31.3, run_p6khk91y8pw7che7qaxtbt2w0v.
- Current for 4 summands at every base: (M^2 - 1)/(144 M^3) on 0 -> 2 -> 3 -> 1 -> 0; zero for 2 and 3 summands. PROVED. Same run.
- Affinity of that cycle: R = rho^2, rho = (11M^2 + 4M - 36)/(11M^2 - 4M - 36), M >= 3. PROVED (rational identity checked at 399 bases). Entropy production ((M^2 - 1)/(36 M^3)) artanh(4M/(11M^2 - 36)), leading term 1/(99 M^2). Constants c_5 = 1/104, c_6 = 3617/516420, c_7 = 4057/803925, c_8 = 81662431/21469174545. MEASURED.
- One-way steps exactly when n >= M + 2 (shells 2, 3, 5, 7, 11, 13; n = 2..16). AUDITED inside that range. The digit complement leaves every current unchanged (n = 2..8, M = 2..40). MEASURED.
- The 682: eight curvatures from 1..9, ninth solved, once per sign of the root (ID 01, 1 April 2026). Reproduced: 682 cases = 636 pairs = 309 sets of nine (298 primitive). AUDITED.
- The 0.3123: twin against cousin shares of the change of the 7/11 arrow, primes 100..50,000 (7 April 2026). Reproduced: 16545/52972. AUDITED as a window value.
- Seed-lead rows: G1..G8 of 31.5.
- Changelog: 29 Dec 2026 evening, section 31.

### 31.9 The three logs

**Synthesis intake**

```
@@L1@@
```

**Entropy production**

```
@@L2@@
```

**Original definitions**

```
@@L3@@
```
'''
r2b = (f'weighting every admissible class mod 77 equally ({T} classes for twins, {C} for cousins) gives {sv} = {dec(sv, 6)}, and the window values approach that only if twin and cousin primes spread evenly over their classes, which is expected and not proved.')
SEC = SEC.replace('@@R2B@@', r2b).replace('@@L1@@', L1.rstrip()).replace('@@L2@@', L2.rstrip()).replace('@@L3@@', t3.rstrip())
LEAD = ('**Evening of 29 December (section 31).** The pasted synthesis was tested: its current formula holds and is now proved for every base; its "1/M^2" sentence is off by one (the current goes as 1/(144 M); the entropy production goes as 1/(99 M^2)); its versions of the 682 and the 0.3123 are not the original objects. Both originals were found in his April sessions and reproduced exactly: 682 cases (636 pairs, 309 sets of nine curvatures) and 16545/52972. First thermodynamic rung: the cycle affinity, the exact entropy production of the arrow, one-way steps exactly when n >= M + 2, and the reflection leaves the current unchanged. His sentence of 18:51 is sized area by area in 31.4, with eight test nodes in 31.5.')
old = open(REP, encoding='utf-8').read()
bak = os.path.join(CACHE, 'OP2_winding_report_before_section31.md')
if '## 31. The pasted synthesis tested' not in old:
    shutil.copyfile(REP, bak)
    lines = old.split('\n'); idx = next((i for i, l in enumerate(lines) if 'Results first, 29 December' in l), None)
    if idx is not None: lines.insert(idx + 1, ''); lines.insert(idx + 2, LEAD)
    new = '\n'.join(lines).rstrip('\n') + '\n' + SEC
    open(REP, 'w', encoding='utf-8').write(new)
    print('lead inserted:', idx is not None, '| before', len(old), 'chars | after', len(new), 'chars | section', len(SEC), 'chars')
else:
    print('section 31 already present; nothing written')
chk = open(REP, encoding='utf-8').read()
print('sections 30 and 31 present:', '## 30.' in chk, '## 31.' in chk, '| placeholders left:', chk.count('@@'))
print('report sha256', hashlib.sha256(chk.encode()).hexdigest())
