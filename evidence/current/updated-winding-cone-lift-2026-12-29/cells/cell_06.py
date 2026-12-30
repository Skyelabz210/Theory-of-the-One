# Cell 6 of the session notebook (notebook.ipynb in this folder).
# Write the OP-2 report with the 36/37/73 star lift, gravity, Ramanujan and proof-set sections
# Run run_rr0gw9cbx96vhj0yp5dwv754gk, admitted 2026-12-28 17:55:45 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os
cache = os.path.join(os.environ.get("CS_WORKDIR", os.getcwd()), ".cache")
rd = lambda n: open(os.path.join(cache, n)).read()
star = rd("log_star.txt"); grav = rd("log_gravity.txt"); ram = rd("log_ramanujan.txt") + "\n\n" + rd("log_ramanujan2.txt") + "\n\n" + rd("log_ramanujan3.txt")
def part(txt, a, b=None):
    i = txt.index(a); j = txt.index(b) if b else len(txt)
    return txt[i:j].strip()
secA = part(star, "== A.", "== B."); secB = part(star, "== B.", "== C."); secC = part(star, "== C.", "== D."); secD = part(star, "== D.", "== E."); secE = part(star, "== E.")

head = r'''# OP-2 on the S7 winding step, and the 36/37/73 star lift dropped onto it: exact results

Everything here is integers, exact rationals or exact polynomial arithmetic. Decimals are printed from integer arithmetic, never from floating point. No Garner, no mixed radix, no carried K (every K is a derived read), inverses by extended Euclid, no Fermat step.

Where it ran. Sections 1 to 7 are the 27 December runs on penguin (run ids in each heading); their output blocks are copied from those runs' recorded output. Sections 8 to 13 ran on 28 December in this chat's cloud copy of Claude Science, because penguin was not connected: run_8cmxzfh9xk6z9mxfb1c5x24nmj (section 10), run_ea8npxf3gp3bq6f0hz39xkt9xc (sections 8, 9, 12), run_a8f3dx7kh0qscpac328es9xzma, run_9te0rn509hgcvj9ear3zypdzth and run_wcc53jm38f52x7w3423q1sndvj (section 11).

Readings I used (mine, say so if wrong):
- S6 is the Safe Basis {2,3,5,7,11,13}, M = 30030. S7 = S6 plus lane 17. The winding operator is the engine step X -> X+1 on every lane at once.
- "Drop the 36/37/73 star lift": three sister trays of modulus 36, 37 and 73, each holding X mod its modulus for the same source X as the Safe Basis, beside lane 17.
- "Ramanujan's parametric family transferred to the continuum": the mock theta route of the attached Volume 2 audit, run here on the third-order f(q).
- "Where is gravity": test where a distance law can and cannot live in the lanes.

## 0. Results first, 28 December

- More observables: yes, by an exact factor. The Safe Basis alone sees no winding (K mod 1); lane 17 sees K mod 17; trays 36, 37, 73 see K mod 16206; all four see K mod 275502, a number-line window of 8,273,325,060. Tray 36 needs no inverse at all: K mod 6 = (s - r)/6 mod 6.
- The other shell is read back the same way: K36 = floor(X/36) modulo 229,814,585 from the Safe Basis lanes 5, 7, 11, 13 and the anchors 37, 73, 17.
- K-read and eigenvectors: the shell step moves every sister clock by exactly one (2,000,000 of 2,000,000 on each of five trays), so the K-read is the position that is conjugate to the winding momentum. The ring spectrum is the union over winding momenta of shell spectra with a phase on one edge (star pair (6,7), exact mod 43 and mod 127); which edge carries the phase is a free choice.
- Where a distance law lives: not in lane agreement (no magnitude there), and not in the Safe Basis lanes 3, 5, 7 (lane 3 closes at the first box). For the potential of the lanewise step operator the force law is set by the number of open lanes: one winding direction gives a constant force, three open lanes give inverse-square. The Safe Basis torus has exactly three open lanes at one box size (side 5); the star trays 36 x 37 x 73 have three open lanes for 17 box sizes. Flux checks are exact in every case.
- Ramanujan's f on the three star points: one lap sum W_h serves every order. At order 36 the series has no value and the compensated radial value is -4 W_36; at the anchors 37 and 73 the series converges on the circle itself and f = (4/3) W_h, with W_37 and W_73 having all coefficients in {0, 1, 2, 3}. Half of the Safe Basis ring's eigenvectors (15015 of 30030) are on the convergent side.
- A test of mine failed and is reported as failed: the coefficients of W_p are not constant on sixth-power classes of 24i - 1 (1 prime of 12). What the same run shows: the coefficient at 1/24 is 2 at all twelve primes, and one square class carries only 1s.
- The attached proof set, six-lane 3-SAT gate algebra and Atlas table: every check passes, every mutant is caught.

'''

old = r'''## 1. Results first, 27 December (OP-2)

- OP-2A PASS. U (every lane +1) is one cycle of length 510510 on the S7 lane space, so its characteristic polynomial is x^510510 - 1 and its spectrum is all 510510-th roots of unity, each once. Exact charpoly check at N=30.
- OP-2B PASS and COUNTEREXAMPLE, both exact. H = J(2I - U - U^T), hopping along the winding, has exactly the cosine band 2J(1 - cos(2 pi k/N)). The lane-separable Hamiltonian (hop on each lane separately) does not: its band equals the cosine band at 8 of 30 momenta (N=30) and 14 of 210 (N=210).
- OP-2C PASS for the discrete steps: U and H are integer matrices; the Cayley step is exactly unitary with entries in Q(i). It reproduces the continuum band only to second order in the step (error ratio 15.81 between steps 1/2 and 1/8; second order predicts 16).
- OP-2D PASS. At N=8 all 64 of 64 entries of exp(-iHt) are non-constant Laurent polynomials in e^{-2it} and e^{-i sqrt2 t}, hence transcendental for every algebraic t != 0 (Lindemann-Weierstrass). Section 5.2 has the representation theorem and proof for every N.
- OP-2E PASS. The dilation is an exact isometry; its dephased channel equals the classical carry chain entry for entry (compatibility, as the review said).
- OP-2F PASS on currents, circulations and detailed balance. FRICTION on entropy production: at the headline witness (M=2, n=4) the chain has one-way edges, so the paper's sigma diverges there. It is finite at M=10.
- OP-2G PASS. The principal-log branch condition at N=8 is 4a < pi (a = J dt / hbar); at a=3/4 H_eff = H exactly (3 nonzero entries per row), at a=1 two eigenvalues shift by 2 pi and H_eff has 8 of 8 nonzero entries. log of the bare shift is non-local (8 of 8).
- K = carry. The Holte carry is the star-lift winding of the digit sum. A lane read with anchor A = cM+1 gives the true carry on every class iff A >= n. Prediction held in 24 of 24 (M, n, c) cases, including mutants.

## 2. Exact output, S7 winding (penguin, run_9j1ky08k2gb2v2fgp6bf55rvp8)

```
lane 17: smallest star anchor cM+1 divisible by it: c= 2, A=60061, factors={17: 1, 3533: 1}
K mod 17 from (S6 reading, lane-17 reading), public inverse -2, window X in [-2N, 3N) incl. negatives
window size 2552550 | exact reads: 2552550
mutant inverse +2   : exact reads 150150
mutant swapped diff : exact reads 150150
mutant lane 13 (inside S6, no new information): reads of K mod 13 right: 180180 of 2552550
every lane advances by exactly +1 under X->X+1: True
K changes in window: 84 (expected 85 ) all at r = M-1: True
distinct 7-lane tuples visited in N7 steps: 510510 | N7 = 510510 | lcm of lanes = 510510
sister     34: d=  2, reads K mod    17: exact 1531530/1531530 | left-behind-by-one mutant exact 0
sister    260: d=130, reads K mod     2: exact 1531530/1531530 | left-behind-by-one mutant exact 0
sister    819: d=273, reads K mod     3: exact 1531530/1531530 | left-behind-by-one mutant exact 0
sister     59: d=  1, reads K mod    59: exact 1531530/1531530 | left-behind-by-one mutant exact 0
sister     17: d=  1, reads K mod    17: exact 1531530/1531530 | left-behind-by-one mutant exact 0
sister  60061: d=  1, reads K mod 60061: exact 1531530/1531530 | left-behind-by-one mutant exact 0
sister  30031: d=  1, reads K mod 30031: exact 1531530/1531530 | left-behind-by-one mutant exact 0
criterion matches brute force in 30 of 30 (a,h) pairs   (K mod h is observable from (X mod M, X mod a) iff h divides a/gcd(M,a))
```

Own slip, corrected: my printed expected count of K changes (85) was the number of shells; 85 shells have 84 internal boundaries. Off by one in my label; the engine was right.

## 3. Exact output, band, spectrum, propagator, branch (penguin, run_ksbf7rrzngv7ebvh1dc677sv67)

Correction (A), N=8, k=1, J = hbar = 1:

```
exact eps(1) = 2 - sqrt(2) | minimal polynomial: x**2 - 4*x + 2
exact                 in [ 0.585786437626 , 0.585786437626 ]
parabolic pi^2/16     in [ 0.616850275068 , 0.616850275068 ]  (slip-corrected)
review's pi^2/32      in [ 0.308425137534 , 0.308425137534 ]  (the draft's value, off by exactly 2)
theta^2 - theta^4/12  in [ 0.585141586580 , 0.585141586580 ]  (next order)
ratio parabolic/exact in [ 1.053029287545 , 1.053029287545 ]
```

Ring versus lane Hamiltonian:

```
-- lanes [2, 3, 5], N=30
   U U^T = I (integer): True | U^N = I: True | no t<N with U^t = I: True
   charpoly(U) == x^30 - 1: True
   charpoly(H_ring) == prod_k (x - (2-2cos(2 pi k/N))) [Chebyshev closed form]: True
   charpoly(H_lane) == same closed form: False
   H_ring factorisation: x*(x - 4)*(x - 3)**2*(x - 1)**2*(x**2 - 5*x + 5)**2*(x**2 - 3*x + 1)**2*(x**4 - 9*x**3 + 26*x**2 - 24*x + 1)**2*(x**4 - 7*x**3 + 14*x**2 - 8*x + 1)**2
   H_lane factorisation: x*(x - 7)**2*(x - 4)*(x - 3)**2*(x**2 - 19*x + 89)**4*(x**2 - 13*x + 41)**2*(x**2 - 11*x + 29)**4*(x**2 - 5*x + 5)**2
   lane momenta from ring momentum: k_p = k*u_p mod p with u_p=(N/p)^-1 mod p = {2: 1, 3: 1, 5: 1}; character identity on all (k,X): True
   eigenvalue of ring H equals eigenvalue of lane H (exactly, in Q(zeta_30), degree 8) for 8 of 30 momenta k; differ at 22
-- lanes [2, 3, 5, 7], N=210
   mod p=2147483647: charpoly(H_ring) == closed form: True | charpoly(H_lane) == closed form: False
   mod p=2147483629: charpoly(H_ring) == closed form: True | charpoly(H_lane) == closed form: False
   mod p=2147483587: charpoly(H_ring) == closed form: True | charpoly(H_lane) == closed form: False
   lane momenta: u_p = {2: 1, 3: 1, 5: 3, 7: 4}; character identity on all (k,X): True
   eigenvalue of ring H equals eigenvalue of lane H (exactly, in Q(zeta_210), degree 48) for 14 of 210 momenta k; differ at 196
N7 = 510510 | phi(N7) = 92160 | lane-momentum multipliers u_p: {2: 1, 3: 1, 5: 3, 7: 2, 11: 1, 13: 4, 17: 15}
```

Propagator at N=8 (x1 = e^{-2it}, x2 = e^{-i sqrt2 t}), row 0 of exp(-iHt):

```
band projectors G_j: idempotent True | mutually orthogonal True | sum = I True | H G_j = eps_j G_j True
band values eps_j: [0, 2 - sqrt(2), 2, sqrt(2) + 2, 4]
exponent vectors (m1,m2) in basis {2, sqrt2}: [(0, 0), (1, -1), (1, 0), (1, 1), (2, 0)]
   d=0: x1**2/8 + x1*x2/4 + x1/4 + x1/(4*x2) + 1/8
   d=1: -x1**2/8 - sqrt(2)*x1*x2/8 + sqrt(2)*x1/(8*x2) + 1/8
   d=2: x1**2/8 - x1/4 + 1/8
   d=3: -x1**2/8 + sqrt(2)*x1*x2/8 - sqrt(2)*x1/(8*x2) + 1/8
   d=4: x1**2/8 - x1*x2/4 + x1/4 - x1/(4*x2) + 1/8
   d=5: -x1**2/8 + sqrt(2)*x1*x2/8 - sqrt(2)*x1/(8*x2) + 1/8
   d=6: x1**2/8 - x1/4 + 1/8
   d=7: -x1**2/8 - sqrt(2)*x1*x2/8 + sqrt(2)*x1/(8*x2) + 1/8
entries with a non-constant monomial: 64 of 64
formal unitarity, row 0 of W*W^dagger: [1, 0, 0, 0, 0, 0, 0, 0] (must be e_0)
minimal polynomial of eps(1)/eps(2) = 2*x**2 - 4*x + 1 (degree 2, irrational ratio: no t > 0 with W(t) = I)
rank of the band-value group: N=8: 2, N=12: 2, N=30: 4, N=210: 24 (each equals phi(N)/2); N=2310: 240 (run_7sv4zzgf8xpzjtpvxfatp8me89)
```

Branch and locality at N=8:

```
a = Delta t J/hbar = 3/4 : max a*eps = 3 < pi : True  -> H_eff = H exactly; row 0 of H: [2, -1, 0, 0, 0, 0, 0, -1]
a = 1 : eps = 2+sqrt2 exceeds pi: True ; eps = 4 exceeds pi: True -> eigenvalues j=3,4 shift by 2 pi
H_eff row 0 at a=1: d=0: 2 - 3*pi/4 | d=1: -1 + pi*(1 + sqrt(2))/4 | d=2: -pi/4 | d=3: pi*(1 - sqrt(2))/4
                    d=4: pi/4 | d=5: pi*(1 - sqrt(2))/4 | d=6: -pi/4 | d=7: -1 + pi*(1 + sqrt(2))/4
nonzero entries in that row: 8 of 8 (H itself: 3 of 8)
log of the bare shift (eigenphases 2 pi k/8, k=-3..4): K(r) = (1/8) sum_k k zeta^{kr}, log entry = i (2 pi/8) K(r)
   r=0: 1/2 | r=1: -1/2 + I/2 + sqrt(2)*I/2 | r=2: 1/2 - I/2 | r=3: -1/2 - I/2 + sqrt(2)*I/2
   r=4: 1/2 | r=5: -1/2 - sqrt(2)*I/2 + I/2 | r=6: 1/2 + I/2 | r=7: -1/2 - sqrt(2)*I/2 - I/2
```

## 4. Exact output, carry chain, dilation, K = carry, Cayley (penguin, run_205wtn34qmwtfaxewbr5ppfq9j, run_7sv4zzgf8xpzjtpvxfatp8me89, run_awtsxnst59ppbtb9m4a8dm93y0)

Digits run 0..M-1, carry c' = floor((c + digit sum)/M). Stationary law is Eulerian/n!, spectrum is {1, M^-1, ..., M^-(n-1)} (charpoly check True at all six cases).

```
(M=2, n=4): nonzero J_ij (i<j): {(0, 1): '-1/384', (0, 2): '1/384', (1, 3): '-1/384', (2, 3): '1/384'}
(M=10, n=4): nonzero J_ij (i<j): {(0, 1): '-11/16000', (0, 2): '11/16000', (1, 3): '-11/16000', (2, 3): '11/16000'}
(M=10, n=5): nonzero J_ij (i<j): {(0, 1): '-99/400000', (0, 2): '33/400000', (0, 3): '33/200000', (1, 2): '-33/400000', (1, 4): '-33/200000', (2, 3): '33/400000', (2, 4): '-33/400000', (3, 4): '99/400000'}
(2,4) P rows: [['5/16', '5/8', '1/16', '0'], ['1/16', '5/8', '5/16', '0'], ['0', '5/16', '5/8', '1/16'], ['0', '1/16', '5/8', '5/16']]
independent route (every digit tuple enumerated, pi from the nullspace of P^T - I): same pi and same fluxes at all three
n=2: M=2..10 -> Y Y Y Y Y Y Y Y Y   (Y = detailed balance holds)
n=3: M=2..10 -> Y Y Y Y Y Y Y Y Y
n=4: M=2..10 -> n n n n n n n n n
n=5..7: n for every M=2..10
circulation = sum over i<j of |J_ij| at M=10: n=2: 0, n=3: 0, n=4: 11/4000, n=5: 231/200000, n=6: 119251/60000000, each equal to the value in docs/reviews/2026-12-22-compendium-audit.md
```

Entropy production, sigma = 1/2 sum J ln(pi_i P_ij / (pi_j P_ji)) (Arrow paper, Definition 2.6):

```
(M=2, n=4): one-way edges i->j with pi_i P_ij > 0 and P_ji = 0: [(0, 2), (3, 1)] => the log ratio diverges, sigma = +infinity as the definition is written
   finite part (edges with both directions positive) in [0.000496407186, 0.000496407186]
(M=10, n=4): sigma in [0.00010343220420, 0.00010343220420]
(M=10, n=5): sigma in [0.00009957008398, 0.00009957008398]
(M=10, n=6): sigma in [0.00007265767704, 0.00007265767704]
```

Scan for one-way edges (support asymmetry):

```
n=4: M in 2..10 with at least one one-way edge (P_ij > 0 and P_ji = 0): [2]
n=5: M in 2..10 with at least one one-way edge (P_ij > 0 and P_ji = 0): [2, 3]
n=6: M in 2..10 with at least one one-way edge (P_ij > 0 and P_ji = 0): [2, 3, 4]
n=7: M in 2..10 with at least one one-way edge (P_ij > 0 and P_ji = 0): [2, 3, 4, 5]
```

Dilation at (M=2, n=4):

```
V^T V == I (isometry, exact): True
channel on |i><i| equals the classical row P_i. (diagonal) exactly: True | on every coherence |i><i'| (i != i') equals 0: True
channel fixes diag(pi) exactly: True
```

K = carry (anchor A = cM+1, public inverse -c, no division by M, no Fermat, no Garner). Selected rows; all 24 (M, n, c) rows had prediction True:

```
(M= 2, n= 4) anchor c=1 A= 3: predicted exact iff A >= n: False | K-read == true carry on 17/20 classes | P rebuilt from K-reads == Holte P: False | prediction holds: True
(M= 2, n= 4) anchor c=2 A= 5: predicted exact iff A >= n: True  | K-read == true carry on 20/20 classes | P rebuilt from K-reads == Holte P: True | prediction holds: True
(M= 2, n= 6) anchor c=2 A= 5: predicted exact iff A >= n: False | K-read == true carry on 39/42 classes | P rebuilt from K-reads == Holte P: False | prediction holds: True
(M= 2, n= 6) anchor c=3 A= 7: predicted exact iff A >= n: True  | K-read == true carry on 42/42 classes | P rebuilt from K-reads == Holte P: True | prediction holds: True
(M=10, n= 4) anchor c=1 A=11: predicted exact iff A >= n: True  | K-read == true carry on 148/148 classes | P rebuilt from K-reads == Holte P: True | prediction holds: True
(M=10, n=12) anchor c=1 A=11: predicted exact iff A >= n: False | K-read == true carry on 1253/1308 classes | P rebuilt from K-reads == Holte P: False | prediction holds: True
(M=10, n=12) anchor c=2 A=21: predicted exact iff A >= n: True  | K-read == true carry on 1308/1308 classes | P rebuilt from K-reads == Holte P: True | prediction holds: True
```

Cayley step over Q(i), N=8:

```
Delta=1/2: U^dagger U = I: True | every entry in Q(i): True | row 0: ['2503/4520 - 2909*I/4520', '241/904 + 225*I/904', '-1/40 + 3*I/40', '-15/904 + I/904', '-17/4520 - 29*I/4520', '-15/904 + I/904', '-1/40 + 3*I/40', '241/904 + 225*I/904']
   U_D G_j (1 + i u_j) == (1 - i u_j) G_j exactly for all 5 band projectors (u_j = D eps_j/2): True
Delta=1/2: eps_eff - eps in [-0.00413463562119, -0.00413463562119]
Delta=1/8: eps_eff - eps in [-0.00026152163988, -0.00026152163988]
ratio of errors (Delta 1/2 vs 1/8) in [15.809917, 15.809917]; second order in Delta predicts 16
lane 3, 7, 11: -1 is not a square, so Z[i]/p is F_p^2 there. lanes 2, 5, 13, 17: -1 is a square (2 is ramified).
```

## 5. What the OP-2 results mean, sized

**5.1 The winding operator and the band (OP-2B).** The step X -> X+1 on all S7 lanes is the cyclic shift on Z_510510, because the lanes are phase-locked and the joint tuple is a single cycle. So the winding operator is the hopping term of the cycle Hamiltonian, and the match to the cosine band is exact. This is a verification of the identification, not a new spectrum. The content is in what does not match: hopping on each lane separately has a different band (counterexamples above). Section 10 shows what that second operator is for: it is the one that carries a distance law. Level choice is free: the band at S6 sits inside the band at S7 at momenta divisible by 17 (an identity; not run).

**5.2 Representation theorem for OP-2D (mine, proved here, checked at N=8).**
Let N >= 2, H = J(2I - U - U^T), eps_k = 2J - 2J cos(2 pi k/N), and Lambda the additive group generated by the eps_k.
(i) Lambda is a free abelian group of rank phi(N)/2 for N >= 3. Proof: all eps_k lie in the real cyclotomic field Q(zeta_N)^+, of degree phi(N)/2, so rank <= phi(N)/2. The Q-span of the eps_k contains 1 (N even: eps_{N/2} = 4J; N odd: the sum over k of eps_k is 2NJ), hence every cos(2 pi k/N), hence all of Q(zeta_N)^+. Checked: ranks 2, 2, 4, 24, 240 at N = 8, 12, 30, 210, 2310.
(ii) exp(-itH) = sum over distinct band values eps of x^eps G_eps, where the G_eps are orthogonal idempotents in M_N(Q(zeta_N)^+) with denominators dividing N only. No sqrt(N) appears.
(iii) For algebraic t != 0, choose a Z-basis lambda_1..lambda_r of Lambda. The numbers -i t lambda_j are algebraic and linearly independent over Q, so by Lindemann-Weierstrass the e^{-i t lambda_j} are algebraically independent over the algebraic numbers. Hence the evaluation map from the Laurent ring is injective, and unitarity is a Laurent-polynomial identity.
(iv) Every entry of exp(-itH) is transcendental for algebraic t != 0 and every N >= 2. Proof: an entry is algebraic iff its Laurent polynomial is constant, i.e. iff G_eps[a,b] = 0 for all eps != 0. Then the value at t = 0 gives delta_ab = G_0[a,b] = 1/N, impossible for N > 1.
So the review's "new representation theorem" exists: exp(-itH) lives in M_N(Q(zeta_N)^+[Lambda]), a Laurent group algebra with phi(N)/2 variables (46080 at S7), not in M_N(Z[zeta_N]).

**5.3 Dilation and the carry (OP-2E/F).** The dilation proves compatibility only. The link that carries content is the K = carry reading: the carry out of a digit-sum step is floor(X/M), the star-lift winding of X over shell M. Sized plainly: the identity is by definition; what the run adds is the threshold. The lanes (X mod M, X mod A) with A = cM+1 read it by one subtraction and the public inverse -c, with no division by M, exactly iff A >= n. Predicted and observed agree in 24 of 24 cases.

**5.4 Entropy production (OP-2F).** At (M=2, n=4) the 1/384 current is exactly reproduced, but sigma as written diverges because of the one-way edges. The scan shows one-way edges exactly for M <= n - 2 in the scanned range (n=4: M=2; n=5: M=2,3; n=6: M=2..4; n=7: M=2..5). The finite statement is sigma > 0 for M=10, n=4..6.

## 6. OP-2 friction points as test nodes

- F1 one-way edges: Definition 2.6 diverges where P_ji = 0 and P_ij > 0 (M <= n - 2). Next: a support-aware entropy production (sum over edges with both directions positive, plus a count of one-way edges), compared at M=2 and M=3.
- F2 which Hamiltonian is the winding Hamiltonian: ring (cosine band) versus lane-separable (counterexample). Resolved in section 10 as two different jobs: the ring operator is the winding (one direction), the lanewise one is the operator whose potential has a distance law.
- F3 no discrete step equals the continuum band exactly. Cayley is exact in Q(i) with error of second order (ratio 15.81). Test: a step family exact on the band (the exact step lives in the Laurent ring of 5.2).
- F4 amplitude lanes: the spectral projectors have denominators N, and every Safe Basis prime divides N; the complex phase needs i, absent in lanes 3, 7, 11. Positions are fine (U and H are integer). Test: carry the amplitudes in a sister tray whose modulus is coprime to N; for the Fourier form one with an N-th root of unity. Witnesses (smallest prime q = 1 mod N; composite sister moduli are allowed and may be smaller, to test):

```
N=8: smallest prime q = 1 mod N is q = 17 (k=2)
N=30: smallest prime q = 1 mod N is q = 31 (k=1)
N=210: smallest prime q = 1 mod N is q = 211 (k=1)
N=2310: smallest prime q = 1 mod N is q = 2311 (k=1)
N=30030: smallest prime q = 1 mod N is q = 120121 (k=4)
N=510510: smallest prime q = 1 mod N is q = 4084081 (k=8)
```

- F5 almost-periodicity: the Hamiltonian dynamics has irrational eigenvalue ratios (2x^2 - 4x + 1 at N=8), so no exact revival; the Cayley and shift steps have U^N = I exactly.
- F6 branch: the principal log needs 4a < pi at N=8 and gives a non-local kernel at the cut.

## 7. OP-2 items not done

- The ring-versus-lane band comparison at N7 = 510510 itself (done at N=30 exact, N=210 mod three primes).
- The exact step as a lane-native operation (F3, F4).

'''

new = r'''## 8. The 36/37/73 star lift as sister trays of the Safe Basis

Each tray reads its own class of the winding K = floor(X/30030) by one subtraction. Nothing is read level by level and nothing is combined by Garner.

```
@@A@@
```

What it says:
- Tray 36 shares the factor 6 with the Safe Basis and reads K mod 6. Because 30030/6 = 5005 is 1 modulo 6, the read is (s - r)/6 mod 6 with no inverse at all. A reading that is not of the same source is refused whenever 6 does not divide s - r.
- Tray 37 reads K mod 37 with inverse -8, because 37 divides the star anchor 8 x 30030 + 1 = 240241 = 37 x 6493. Tray 73 reads K mod 73 with inverse -27, because 27 x 30030 + 1 = 810811 = 73 x 11107. Lane 17 keeps inverse -2 (60061 = 17 x 3533).
- Together the three trays show K mod 16206; with lane 17, K mod 275502. The Safe Basis alone shows K mod 1 and S7 shows K mod 17, so the star lift multiplies the visible winding classes by 16206. On the number line that is X exact modulo 8,273,325,060.
- The single composite tray 97236 = 36 x 37 x 73 reads the same K mod 16206 in one subtraction.
- The other point in time reads back: shell 36 has its own winding K36 = floor(X/36). The Safe Basis lanes 5, 7, 11, 13 read it modulo 5005 (inverse of 6 is -834, since 6 x 834 + 1 = 5005), anchor 37 with inverse -1, anchor 73 with inverse -2, lane 17 with inverse -8 (8 x 36 + 1 = 289 = 17 x 17). Jointly K36 modulo 229,814,585, the same window.
- What these three trays alone do not show: X0 and X0 + 30030 x 16206 have the same readings. Each further anchor multiplies the count again.
- Fault check: of 70000 corruptions of tray 36, 60000 are refused by the shared factor 6; 10000 pass with a wrong K mod 6, and all 10000 are caught by trays 260 (K mod 2) and 819 (K mod 3).

## 9. K-read and eigenvectors

```
@@B@@
```

The eigenvectors of the engine step are the characters z^(kX). With X = r + 30030 K the character is z^(kr) times w^(kK), w = z^30030: the winding carries its own phase. Two operators act on the winding: the shell step (X -> X + 30030, K -> K + 1) and a sister clock (multiply by w_a^(K mod a), K read through tray a). The run shows the shell step moves every sister clock by exactly one, so (shell step)(clock) = w_a (clock)(shell step). In plain words: the K-read is the position that is conjugate to the winding momentum, and each sister tray is one such position observable. The engine step moves a clock only on the carry edge r = 30029.

Bloch form (star pair (6, 7), ring Z_42): the spectrum of the ring Hamiltonian is the union, over the 7 winding momenta, of the spectra of the 6-ring with a phase on one edge. Both sides are monic of degree 42 and agree at every x modulo 43 and modulo 127. Moving the phase to another edge changes none of the 7 x 43 determinants: where K increments is a choice of cut, and only the total phase around the shell (the winding momentum) is fixed.

## 10. Where a distance law can live ("where is gravity")

Set-up (mine). One unit source on a lane torus. Its potential phi solves L phi = delta - 1/V, where L is the sum over lanes of (2 - step - step back): the lane-separable operator of section 3. The test is Gauss's law: the flux of phi out of a box must equal the source inside minus the box's share of the background, exactly.

```
@@G@@
```

What it says:
- Lane agreement cannot hold a distance law: lane readings carry no magnitude. The magnitude of a separation is its winding, and section 8 shows the Safe Basis alone sees none (K mod 1). That matches the attached Emergent gravity note, where an alignment rule gave collapse and no distance law.
- One winding direction (the ring): the force between two unit sources is F(d) = (N - 2d - 1)/(2N), a constant 1/2 with a ring correction: 30029/60060 at d = 0, 9343/20020 at d = 1000.
- For the lanewise operator the law is set by how many lanes are still open at the box size. Mean field per boundary edge = (1 - box/V)/(boundary edges), exact in every row above. Three open lanes give edges = 6 (2r+1)^2, the inverse-square form.
- The 3 x 5 x 7 lattice never has three open lanes: lane 3 closes at the first box (2 open, 13/630), then lane 5 (1 open, 1/105). There was no room in 3, 5, 7 for an inverse-square law to show.
- The Safe Basis torus has 4, 3, 2, 2, 1 open lanes at box half-sides 1 to 5. It has exactly three open lanes (7, 11, 13) at one size, half-side 2: mean field 73/375375.
- The star trays 36 x 37 x 73 keep three open lanes for half-sides 1 to 17: mean field (1 - (2r+1)^3/97236)/(6 (2r+1)^2), from 10801/583416 down to 54361/714684600. At half-side 18 lanes 36 and 37 close together and one direction is left (1/5402).
- On 3 x 5 x 7 the exact potential is 0.2173 at the source, 0.0600, 0.0496, 0.0472 one step away in lane 3, 5, 7, and falls from there: a graded landscape with its strict maximum at coincidence, where the alignment rule had only a jump.

Size of the claim. Proved and checked: the flux law and the open-lane count. Assumed, not derived: that sources feel the potential of the lanewise step operator (the field equation), and that the three star trays act as three independent hop directions. Those two are test nodes N4 and N5.

## 11. Ramanujan's third-order f on the three star points

Inputs taken from the attached Volume 2 audit: the series f(q) = sum q^(n^2)/((1+q)...(1+q^n))^2 and the compensated radial theorem at even order 2k that it quotes. I did not re-derive that theorem or read its source paper.

```
@@R@@
```

What it says:
- One lap sum serves every order: W_h = sum over m = 0..h-1 of z^(m+1) ((1+z)(1+z^2)...(1+z^m))^2. At even order the terms vanish after the half lap, so the quoted compensated value is -4 W_h. At odd order the series itself converges on the circle, lap after lap divided by 4, and f(z) = (4/3) W_h. The odd-order statement and the reflection that turns the inverse form into the product form are mine; they are checked with inverses against products at 13 orders, and in the integers mod 149 and mod 293 at all 36 and all 72 primitive roots.
- The three star points: at 36 the series has no value (its denominator is 0 from n = 18 on) and the compensated value is -4 W_36, W_36 = [0, 1, -1, 1, -1, 2, 0, 1, 1, -2, 1, 0], whose product over its 12 conjugates is the prime 1358821. At the anchors 37 and 73 the series converges and W_37, W_73 have every coefficient in {0, 1, 2, 3}. The shell is the singular point; its anchors are regular points.
- On the eigenvectors of the engine step: f converges on the eigenvalues of odd order. On the Safe Basis ring that is 15015 of 30030 (the momenta that are even, i.e. lane-2 momentum 0), on the star trays' ring 24309 of 97236.
- Carrying over to the continuum, checked at the order-1 point: exact enclosures of f(t) for t = 1/2, 3/4, 9/10, 99/100, 999/1000 close on 4/3 = (4/3) W_1; the gap falls from 0.00148645 to 0.00014819 when 1 - t falls tenfold.
- As an operator: the first column of the circulant f_N(tU) is the list of weighted packets, and the packets reproduce f_N(t z^k) on every eigenvector (ring Z_4, exact).
- Test R6 failed as written: the coefficients of W_p are constant on sixth-power classes of 24i - 1 at 1 prime of 12 (p = 7). What the run shows instead at all twelve primes p = 1 mod 6, star primes 13, 37, 73, 181 included: the coefficient at i0 = 1/24 mod p is 2; one square class of 24i - 1 carries only 1s (the squares when p = 3 mod 4, the non-squares when p = 1 mod 4 in this list); the other carries only 0s and 3s. The rule that splits 0 from 3 is open (node N7).

## 12. The attached proof set and tables

Generalized modular inverse proof set:

```
@@C@@
```

Six-lane 3-SAT paper (21 December), gates rebuilt from its section 3 in plain integers:

```
@@D@@
```

Operator Atlas paper, table of ten named schemas:

```
@@E@@
```

All of it holds. Two additions from the runs: the paper's windows are wider than stated for the reads themselves ((r_2 - r_3) mod 3 = floor(X/2) mod 3 and the odd-lane quotient hold for every X tested, negative included; the window is needed only where K mod 3 is turned into a bit for lane 2). And the sister rule of the proof set is the same rule as section 2's fibre criterion, now checked for several sisters at once ([36, 37] fixes K mod 222, [34, 819] fixes K mod 51).

## 13. Friction as test nodes, 28 December

- N1 The three trays show K mod 16206 and no more (same readings at X0 and X0 + 30030 x 16206). Test: add the next star anchors and confirm each multiplies the count; pass if the visible class equals the lcm of the reduced periods every time.
- N2 Tray 36 lets 1 fault in 7 through its own check (10000 of 70000). Test done: trays 260 and 819 catch all of them. Design consequence: tray 36 should not be the only reader of K mod 2 and K mod 3.
- N3 The phase edge is a choice of cut (section 9). Any statement of the form "the flux enters at the carry edge" needs the cut-free form (total phase = winding momentum).
- N4 Field equation assumed (section 10). Test: put two walkers on the exact ring with the potential as their energy and compute the spectrum of the relative coordinate; pass if levels appear below the band and follow the well, fail if none do for any coupling.
- N5 Three star trays as three directions is my construction. Test: realise the three lane steps through the Safe Basis by transduction in your contract and check they commute and generate all 97236 states.
- N6 Radial limit equals the on-circle value at 37 and 73: proved here only at order 1. Test: exact enclosures of f(t z) along the radius at order 37 with a tail bound valid off the real axis.
- N7 The 0/3 rule in W_p. Test: count representations of 24i - 1 by the binary forms of discriminant tied to 24 and compare with the coefficient; pass if one form reproduces all twelve primes.
- N8 The even-order compensated theorem is used as quoted. Test: exact enclosure of f(t z) - (-1)^k b(t z) at order 4 along t -> 1 against 4i.
- N9 The Atlas paper's protocol step 4 names Garner for the boundary read and works on five lanes without lane 2. Under A2 and the 21 December six-lane paper that step becomes the K-read on the full Safe Basis; the ten integers of its table do not change (section 12 finds them from the readings alone).
- N10 "Ramanujan's parametric family" was read as the mock theta route of the Volume 2 audit. If another family was meant, the same three points take it.

## 14. Not done

- The square-law, divisor-sum, crank and tower tables (six CSV files) were read and not recomputed; the functions that made them are not attached.
- The history question in the pasted note (first appearance of 36/37/73 in the Wasan and CQM manuscripts) was not traced. Its arithmetic identities are the first line of section 8.
- Sections 8 to 13 have not been rerun on penguin.
'''
body = head + old + new
for k, v in (("@@A@@", secA), ("@@B@@", secB), ("@@C@@", secC), ("@@D@@", secD), ("@@E@@", secE), ("@@G@@", grav.strip()), ("@@R@@", ram.strip())):
    assert k in body; body = body.replace(k, v)
assert "@@" not in body
open("OP2_winding_report.md", "w").write(body)
print("written", len(body), "chars |", body.count("\n## "), "sections |", os.path.abspath("OP2_winding_report.md"))
