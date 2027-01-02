# Profinite arithmetic spacetime
## Extended verification of prime roles, transduction, mock theta winding, and finite-state mechanics

**Research note — December 31, 2026**  
**Project:** Theory of the One / CRAM  
**Input:** Anthony Diaz, “Profinite Arithmetic Spacetime: The Transductive Engine, Ramanujan Cascades, and the Finite-State Genesis of Physical Law” (supplied manuscript dated January 1, 2027).  
**Baseline:** PR #40, head `d0728ea6a7be29fa1f33eeef61dc8208abd3352a`, and transduction pin `f762edc439c8fe11db8978a4e932be2795ef94cd`.  
**Scope:** New mathematical investigations; no PR or contract change; no restarts of the collector or completed cylinder battery.

## Executive conclusion

The manuscript is a productive synthesis of established algebraic identities, proposed interpretations, and new hypotheses. The extended tests supply several genuinely new results: an exact radial evaluation at every odd root for the direct third-order f series; a winding law for pole depth in the seventh-order series; an exact large-depth lane-blindness rule in the triangular cascade; a proof of the irreversible positional-carry threshold in every base; and a sharp orbit population match to 36×37 on the odd shell.

These results strengthen the mathematical program. None establishes the proposed physical identification of the substrate with spacetime. The manuscript should remain a research synthesis with individual theorem status, not a closed physical theory.

### New receipts

| Investigation | Exact scope | Outcome |
|---|---|---|
| Mock theta root-order classification | 17 letter series × 64 divisor orders; two exact finite fields | 1,967,552 period/zero checks; all specified classifications consistent |
| Seventh-order pole-depth transduction | 66 orders including 37,73; target precisions including 36,1332; 100-digit source indices | 17,340 residue checks, 23 distinct auxiliary moduli |
| Laurent packet coefficient | 66 orders × 6 depths × 3 functions | 1,188 checks |
| Realized carries | n=11…40, bases 2…n−2 | 30 exact rank certificates, all rank n−3 |
| Ramanujan cascade inverse | mod 2 through 8193, mod 4 through 1025, two algorithms | Agreement; 486 odd indices and 160 nonzero mod-four entries |
| Cascade auxiliary precision | lifted composite targets 4096,8192 | 2,056 checks |
| Gravity/graph controls | 3 exact rational Laplacians on same order-30 group, 3 boxes each | Gauss identity in all 9 cases; different potentials |
| Binomial winding | 7 mixed odd/even cycle sizes, selected powers through 200 | 1,946 matrix-entry checks; 3 rational Cayley unitary controls |
| ×4 / prime-role and signed-anchor controls | 15,015 residues; 128 coprime anchor cases; three nonprincipal real characters | Exact orbit distribution, inverse scope and analytic enclosures |
| Post-observation 36/37 orbit-tray control | 1,332 period-six points | Direct map occupies 1,300 slots; no bijection by ordinary residue |

The first design was written before the main runs. Follow-up tests were selected after examining the manuscript's companion records and preliminary results; they are exploratory, not externally preregistered. All computations use integers, modular arithmetic and exact rational arithmetic. Polynomial and analytic arguments are presented in ordinary mathematical form, not claimed as newly Lean-checked. The tests use offline genuine-residue simulation and separate mathematical oracles, not production CRAM execution or measured runtime complexity.

## 1. Prior evidence and what was not repeated

CY8b.1's 133 joint events against local-factor 113.846 and naïve 149.379 are compatible with both models at the registered threshold. Neither model wins on that criterion. CY8b.2 completed all 24 reachable hexagram phases; unobserved cells were either excluded by the 37 filter or sampling gaps. CY8b.3 gave Fisher p=0.616 at equal height; no detected difference is not equality. CY2.2 and CY3.7 remain recorded failures even though amended tests passed. The corpus collector remains partial according to the supplied handoff. No reported CY0–CY10b run is erased or repeated here.

The immutable primary modulus is M=30030=2·3·5·7·11·13. The 36/37 analogue and its sisters 73 and 1332 are not substituted for it. Whether to name this star in the contract is an owner decision. The following controls distinguish arithmetic forced by a chosen basis from uniqueness of that basis in nature.

## 2. Exact observation, floor drop and inverse scope (A-series)

If X=r+MK with 0≤r<M and b>0, then X mod b=(r+M(K mod h)) mod b where h=b/gcd(M,b). Conversely, the projection using q is correct exactly when h divides q−K. A decoder on arbitrary observations exists exactly when the requested target is constant on each admitted fiber. These statements do not guarantee that a given lane set supplies the needed q.

For d,b>0, write X=dbj+v with 0≤v<db. Then floor(X/d)=bj+floor(v/d), proving

    floor(X/d) mod b = floor((X mod db)/d).

This includes shared prime factors and extends to negative X by Euclidean convention. To supply an authentic db reading without reconstructing X, use h=db/gcd(M,db), g=gcd(M,h), B=gh, and a genuine B reading s. Since the contract M is squarefree, gcd(M/g,h)=1; and s−r is divisible by g. Compute
    q = ((s−r)/g)*(M/g)^(-1) mod h,
    v = (r+Mq) mod db.
This reduces the requisite information to a single auxiliary reading; optional auxiliary moduli can be composite, and are not new primary lanes. The implementation uses integer Euclidean division and an extended-GCD-equivalent modular inverse, never Fermat inversion. The auxiliary-modulus recipe here is for squarefree M; the floor-drop and universal projection identities themselves do not require squarefreeness.

Signed anchor A=cM+e: the proposed shortcut M^(-1)≡−ec (mod A) holds for e=±1; generally M(−ec)≡e² (mod A), so it holds exactly when e²≡1 (mod A), assuming M is a unit. For e a unit, the general expression is −c e^(-1); e need not be a unit even if M is. For M=35,c=1,e=2,A=37, −2M≡4, not 1. The 128 coprime anchor controls separate these cases. An initial control's overly broad e-invertibility assumption was corrected and is documented. The actual repo StarLift theorem has the necessary ±1 hypothesis.

For every dropped primary prime p, 0 and M/p agree on the other five lanes but differ on p. This proves irredundancy for injectivity on [0,M), not uniqueness of the Safe Basis among possible codes.

Fixed finite observations cannot yield an arbitrary unbounded winding. If all observed positive moduli divide R, then X and X+R have identical observations. The query is recoverable on a specified window or with additional authentic precision. The specific self-lifting tower P_0=36, A_j=P_j+1, P_(j+1)=P_j A_j has A_(j+1)=A_j²−A_j+1. Every prime p>3 dividing a later anchor is 1 mod 6 because the prior anchor has multiplicative order six mod p. Hence 17 cannot enter, including via the fixed 30030 primary product. Seven separate finite collisions show the missing mod-17 reading. Even indefinitely, that tower alone is not cofinal among all positive moduli. A profinite inverse limit with arbitrary precision requires appropriate compatible observations and a cofinal family if the intended object is the full profinite integers. A fixed-width modular subtraction is constant in the number of lane operations, not constant bit complexity for grown precision.

## 3. Prime roles and a new 36×37 orbit identity

### 3.1 Independently interpretable roles

* 2 is parity and the root-of-unity denominator boundary of f; multiplication by 4 is noninvertible on lane 2.
* 3 is the smallest odd prime and splits the chi3 block behavior (see Section 4); it also divides the gap 6.
* 5,7,11 are distinguished by the classical simple partition congruences. CRT combines them: 369 is 4,5,6 mod 5,7,11 respectively, so p(385n+369)=0 mod 385.
* 7 has order-three ×4 orbits, and a meaningful relation to the seventh-order functions must be tested at the level of the denominator range. The reported 74% information and 4.2% recall are not reproducible from the accessible definitions. Their U04:0017 record lacks an information measure, search window, script and denominator. In the distinct local observable “fraction of nonzero starts x such that x+6 is also nonzero mod p”, the values are 1,1,3/4,5/6,9/10,11/12 for 2,3,5,7,11,13 respectively. This does not establish the reported information percentage.
* 11 is excluded from denom(B_12)=2·3·5·7·13=2730 by von Staudt–Clausen: 10 does not divide 12. It introduces a new order-five cycle in multiplication by 4.
* 13 is the first prime ℓ≥5 with nonzero level-one cusp space S_(ℓ−1) at weight 12. The zero-cusp statement is scoped to ℓ≥5 (2 and 3 have weights 1 and 2, also zero). No causal physical role follows solely from these modular-form facts.

The claim that only 2,3,5,7 sieve every composite below 17² is false: 121,143,169,187,209,221,247,253 escape. All six Safe Basis primes together suffice because every composite below 17² has a prime factor <17. The gap 13→17 does not by itself uniquely force this basis. The eight-prime extension through 19 has product 9699690 and minimum Hamming distance 3 on the restricted original interval [0,30030): agreement on six lanes would require a difference at least 30030, and two points separated by 2310 agree on five. On the full extended CRT interval, distance is 1 (vary only lane 19). Thus the code distance depends on the admitted domain.

### 3.2 New orbit count: the shadow-prime selection rule

Let P=M/2=15015. Multiplication by four acts as a permutation on Z/P. The local nonzero orders are:

| Prime | 3 | 5 | 7 | 11 | 13 |
|---|---:|---:|---:|---:|---:|
| ord_p(4) | 1 | 2 | 3 | 5 | 6 |

For each point, its orbit length is the lcm of nonzero-coordinate orders; a zero coordinate imposes no period constraint. All 15015 direct orbit lengths matched this formula.

| Orbit period | Number of points |
|---:|---:|
| 1 | 3 |
| 2 | 12 |
| 3 | 18 |
| 5 | 30 |
| 6 | **1332** |
| 10 | 120 |
| 15 | 180 |
| 30 | **13320** |

At lane 11=0, the product of remaining moduli is 3·5·7·13=1365. A period-six point requires both a factor 2 and a factor 3 in its period. Lack of factor 2 requires lanes 5,13 zero (21 points); lack of factor 3 requires lanes 7,13 zero (15 points). Both missing gives 3 points. Inclusion-exclusion proves

    1365 − 21 − 15 + 3 = 1332 = 36·37.

Each such point becomes a period-30 point under any of the ten nonzero choices for lane 11, giving 10·1332=13320. The ×4 action splits the ten units mod 11 into the two stated cycles of five. This is a precise shadow-prime role, independent of a diffusion equation. If a physical coefficient actually satisfies c(2N)=4c(N) mod p, the orbit classification applies, but the coefficient definition and its physical validation are still required (U04:0049).

The 1332 match with the star-tray product 36·37 is a new arithmetic observation. A post-observation test attempted the direct map of canonical period-six representatives x∈[0,15015) to x mod 1332 and to (x/11) mod 1332. Each occupied 1300 residues, with 32 double hits and 32 missing slots. The cardinality is exact but the obvious residue map is not bijective. A genuine conjugacy or fiber-respecting decoder would be an additional discovery. By cardinality alone one could label the 222 six-cycles arbitrarily; that is not a natural transduction.

### 3.3 Double chimera analytic control

U04:0051 reports the weight ratio (5/2)(434/237)=1085/237, about 4.58. An unweighted real nonprincipal character on the units of Q=7²11²=5929 has 2310 positive and 2310 negative values. The three real nonprincipal characters have primitive conductors 7,11,77: real characters factor through the unit groups modulo 7,11 because the prime-power kernel has odd order. Exact rational summation through 100 full primitive periods, followed by the imprimitive Euler factors, produced the following outward rational enclosures:

| Primitive conductor | L(1, induced character modulo 5929) |
|---:|---:|
| 7 | [1075/1000,1081/1000] |
| 11 | [1078/1000,1085/1000] |
| 77 | [497/1000,499/1000] |

The tail bound is rigorous: if N ends a full period and the magnitude of the character partial sums is bounded by B, partial summation gives a remaining tail of magnitude at most B/N. The respective B values are 2,3,6. Euler factors at excluded primes are 10/11,8/7,1. All three intervals have positive lower endpoints and lie below 1085/237. This refutes interpreting that numerical weight ratio as a lower bound on these L(1) values. It does not refute an as-yet unspecified weighted bound or evaluate the locations of real zeros. Positivity of L(1) alone cannot exclude an exceptional zero near 1. The original weighted statistic and analytic bridge require a precise theorem, rather than a finite residue bias assertion.

## 4. Mock theta functions: exact root-order classifications

The 17 direct letter-series formulas are those implemented in the pinned repository mock.py. For each divisor d of 30030, the mathematical predictions follow from product cosets in the group of d-th roots. Independently checked primitive d-th roots in F_120121 (generator 29) and F_150151 (generator 6) verify block ratios and zero structure. These are exact algebraic witnesses, not complex radial calculations. In particular the table concerns the defining terms at a root, not the presence of a pole of the analytically continued or compensated sum.

| Function | Odd order d | Even squarefree order d |
|---|---|---|
| f3 | lap 1/4 | denominator zero |
| phi3 | lap 1/2 | lap 1/4 |
| psi3 | denominator zero | lap 1/4 |
| chi3 | lap 1/4 if 3 divides d; otherwise 1 | lap 1/3 if 3 does not divide d; otherwise denominator zero |
| f0, f1 | lap 1/2 | denominator zero |
| phi0, psi0, phi1, psi1 | lap 2 (growth) | literal termination |
| F0,F1 | denominator zero | lap 1/4 |
| chi0,chi1 | denominator zero | denominator zero |
| F7_0,F7_1,F7_2 | denominator zero | denominator zero |

Among 1088 function-order classes, 288 admit geometric block summation, 128 have literal terminating terms, 528 have a zero denominator at some term, 128 grow in magnitude by a factor of 2 per block, and 16 are nondecaying. A denominator-zero term might be handled by a separate analytic identity or compensation. The counts do not classify analytic boundary limits of entire functions.

The chi3 results isolate prime 3. Its denominator factors are Φ6(z)=1−z+z². At odd order d their product is 2^(gcd(3,d)−1), since Φ6(z)(1+z)=1+z³. At even squarefree d not divisible by 3 the map z→z³ permutes the roots other than −1 and contributes Φ6(−1)=3; at d divisible by 6 a denominator factor vanishes. Therefore 7 or 11 in d is not itself what chooses the geometric contraction of chi3. For the odd-order f series the contraction is independent of whether d contains 7, 11 or any other odd prime.

### 4.1 An exact all-odd-order radial theorem for f

Let ζ be a primitive root of odd order d and define

    T_n(q) = q^(n²) / (∏_(j=1)^n (1+q^j))².

The polynomial identity ∏_(j=1)^d (1+ζ^j)=2 gives

    T_(n+d)(ζ) = T_n(ζ)/4,
    f(ζ) = (4/3) Σ_(g=0)^(d−1) T_g(ζ).

This is exact geometric summation, not bare truncation. For d dividing 15015, a full N=15015 block has ratio 4^(−N/d), and a full M=30030 block has ratio 4^(−M/d). Writing n=MK+g yields T_n=T_g 4^(−(M/d)K). At ζ=1, the exact tail after N terms is 4/(3·4^N), strictly positive. The manuscript's uncorrected exact truncation is therefore false even at order 1.

We can also justify that the radial limit equals the root expression for EVERY odd d, independently of the finite field samples. Put q=tζ, 0≤t≤1, and δ=min(1, min_{0≤u≤1, 1≤j≤d}|1+uζ^j|)>0. The logarithm of the modulus log|1+uζ^j| is Lipschitz in u with constant 1/δ.

Group the denominator into full d-blocks indexed b=0,…,floor(n/d)−1. Freeze t^(bd+j) at t^(bd). The sum of absolute log-errors over all full blocks is at most

    (d²/δ)(1−t) Σ_b t^(bd) ≤ d²/δ

for t<1; at t=1 the error is zero. The frozen product in block b equals 1+t^(bd²). Incomplete factors have norm at least δ. Thus a constant C_d=δ^(d−1) exp(−d²/δ)>0 independent of n,t satisfies

    |∏_(j=1)^n(1+t^jζ^j)|
       ≥ C_d ∏_(b=0)^(floor(n/d)−1)(1+t^(bd²)).

If t^n≤1/2, then |T_n(tζ)|≤C_d^(−2)·2^(−n). If t^n≥1/2, each full-block factor is at least 1+2^(−d), and |T_n(tζ)|≤C_d^(−2)(1+2^(−d))^(−2 floor(n/d)). These are summable uniform majorants for fixed d. Dominated convergence proves radial convergence to the exact one-block geometric sum, with no finite degree truncation or numerical extrapolation. This argument covers arbitrary odd d, beyond the tested divisor set. It is a mathematical proof supplied here and has not been checked in Lean.

At even order 2d, zeros of 1+ζ^j occur exactly for j≡d (mod 2d), i.e. d,3d,5d,… . Of the 30030 phases, 15015 have even order and 15015 odd order. The even-order statement is a denominator obstruction, not a proof of uncancelled singularity of the analytic sum. Repo FOROrder34Rate.lean and FORPhiRate.lean supply a narrower compensated analytic statement. They do not prove that all 17 raw direct-series values can be obtained by dropping their tails. The branch's rate bounds the compensated radial F+B packet.

### 4.2 Seventh-order pole depth is winding plus a local correction

Let ζ have order d, n=dk+r, 0≤r<d. The direct denominators of the three seventh-order functions contain ranges [n+1,2n], [n,2n−1], and [n+1,2n+1], respectively. Each j divisible by d produces a simple zero of 1−(tζ)^j as t tends to 1; the monomial numerator is nonzero. Counting these multiples gives their term pole depths:

    F7_0: v0 = k + floor(2r/d)
    F7_1: v1 = k + floor((2r−1)/d) − floor((r−1)/d) (n≥1)
    F7_2: v2 = k + floor((2r+1)/d).

THIS is an exact mechanism linking the mock theta terms to the CRAM read. The winding k modulo b is obtained by floor drop from n mod db. The local correction uses r=n mod d. Both are then sufficient to compute each pole depth modulo b. The 17,340 tests span 66 orders, ten target moduli, including authentic auxiliary readings for indices over 100 digits in magnitude, without storing a scalar k on the read path.

The depth is unbounded as k increases. No fixed compensating power (1−t)^C makes every direct term regular. This does not assert that a properly transformed full sum cannot have a radial value; it pinpoints what a termwise compensation needs to address.

At the exact winding boundary n=kd the normalized leading Laurent coefficients are

    F7_0: k! / [d^(2k)(2k)!]
    F7_1: (k−1)! / [d^(2k)(2k−1)!]
    F7_2: k! / [d^(2k)(2k)!(1−ζ)]   (d>1).

For d=1 the third term has an extra zero of the denominator and coefficient k!/(2k+1)!. These derive by ∏_(j=1)^(d−1)(1−ζ^j)=d and by the limiting factor (1−t^j)/(1−t)=j. All 1188 normalized factors matched in exact finite fields. This law also applies at d=37 and d=73. Thus the star anchors can carry mock theta winding-dependent singularity data even when they do not remove singularities.

What remains is to find compensated identities for each denominator-obstructed defining series, prove their uniform analytic limits and connect them to authentic residue reads. The profinite topology is not the real topology; for cofinal L_j→∞, the integers L_j approach zero profinitely if divisible by every fixed modulus eventually, but diverge in R. Density alone does not identify an analytic continuum.

## 5. Ramanujan cascade: exact support and deep lane blindness

The triangular basis impulse e_i at source position i propagates exactly as e_n=(L_s^(-1))_(ni)e_i. A prime p is blind precisely when p divides the product. It is equivalent to p dividing the inverse coefficient if the source error is a unit mod p; otherwise the lane can already be blind to the input itself. The identity alone does not show that an historical transcription/arithmetic discrepancy was intentional or not an error.

Use the repo's inverse coordinate t(q)=q∏_(odd j≥1)(1+q^j)^(-24), A(q)=θ3(q)^2, and define u_n(s)=[t^n]q(t)A(q(t))^(−s). Because θ3=1+2Σ_(m≥1)q^(m²), A≡1 mod 4. Hence u_n(s)≡[t^n]q(t) mod 4 for every integer s.

Modulo two, Frobenius and the identity ∏_(odd j)(1+q^j)=1/∏_(j≥1)(1+q^j) give
    t(q) ≡ q∏_(j≥1)(1−q^(8j))³ ≡ Σ_(m≥0)q^((2m+1)²).
The final identity follows from Jacobi's cubic product identity reduced modulo two. It implies t(q)/q is a power series in q^8, and its compositional inverse q(t)/t has only powers of t^8, by recursive inversion. Thus

    u_n(s) odd ⇒ n≡1 mod 8.

The residue condition is necessary, not sufficient (u_25 is even). Similarly (1+x)^8≡(1+x⁴)² mod 4 implies t(q)/q belongs to the formal ring (Z/4)[[q⁴]], so u_n(s) not divisible by 4 requires n≡1 mod 4.

Independent direct formal composition and Lagrange coefficient calculations agreed at mod two through n=8193 (486 odd coefficients) and mod four through n=1025 (160 nonzero; 65 odd). At indices 9,17,25,33,41,49,57,65,73,81,89,97 the parities are 1,1,0,1,0,1,1,0,0,0,1,0. This extends the recorded N9b.3e correction considerably without repeating its original limited experiment.

For the input impulse 6144=2^11·3, lanes 2 and 3 are necessarily blind at every propagated coefficient. Auxiliary mod 4096 first reads the input's 2-adic defect and sees it at positions where u_n is odd. Auxiliary mod 8192 sees it where u_n is nonzero mod 4. At 3 the first detectable input precision is 9, with visibility depending on the subsequent coefficient. All 2056 tested projected mod-4096/8192 readings matched the derived formula. These are auxiliary observation moduli, not forbidden prime-power primary lanes.

## 6. The arrow of time: a stronger carry theorem

For n independent uniform base-M digits, write P_(ij)=T_(ij)/M^n for its stationary carry Markov transition matrix, and π_i=E_i/n! with E_i Eulerian numbers. Define W_(ij)=E_i T_(ij)−E_j T_(ji), so the stationary probability flux is J_(ij)=W_(ij)/(n!M^n). Reflection C maps i to n−1−i. The skew flux matrix has zero row sums and is invariant under complement.

### 6.1 Dimension of allowed currents

On the zero-sum subspace, C has even eigenspace dimension e=ceil(n/2)−1 and odd eigenspace dimension o=floor(n/2). The C-invariant skew forms correspond to wedge² of each separately. Thus the dimension is choose(e,2)+choose(o,2)=floor((n−2)²/4) for n≥2 (n=1 is separately zero). This is a linear-algebraic allowance, not automatically the rank of the currents generated by varying M.

### 6.2 New all-base upper bound on realized current rank

Inclusion-exclusion gives, for M≥1,

    T_ij(M)=Σ_(l=0)^(j+1)(−1)^l C(n+1,l) C((j+1−l)M+n−i−1,n),

where the binomial is its polynomial extension for the included terms. Its degree is ≤n and the leading coefficient E_j/n! is independent of i. Therefore the degree-n contribution to W vanishes. At M=0 the polynomial T is zero; at M=1 T is identity. Binomial inversion gives T_ij(−M)=(−1)^n T_(n−1−i,j)(M), so symmetry of E implies W(−1)=0. Hence every W entry is divisible by M(M²−1) and has quotient degree at most n−4. For n≥4, the vector space spanned by realized currents as M varies has dimension at most n−3. For n=2,3 all currents are zero.

New modular row-elimination certificates, using the prime 1000003, prove rank at least n−3 for every n from 11 to 40 (bases 2 through n−2). With the upper bound this establishes equality in that range. The previous experiments through n=10 are baseline. Universal equality for n>40 still needs a lower-bound argument. At n=40 the space allowed by symmetry has dimension 361 while generated currents span only 37. This distinguishes the actual mechanics from the much larger space compatible with symmetry.

### 6.3 New universal nonreversibility threshold

The (0,1)-entry is

    W01 = C(2M+n−1,n) − (n+1)C(M+n−1,n) − (2^n−n−1)C(M+n−2,n).

Divide by C(M+n−1,n)>0. The result is A_n−B_n with
    A_n=∏_(j=0)^(n−1)(2M+j)/(M+j),
    B_n=((n+1)n+2^n(M−1))/(M+n−1).
For n=3, A_n=B_n. Direct algebra yields
    B_(n+1)−B_n (2M+n)/(M+n)
     = (n−2)(M−1)(2^n−(n+1))/[(M+n−1)(M+n)] >0
for n≥3,M≥2. Because A_(n+1)=A_n(2M+n)/(M+n), induction proves W01<0 for every n≥4 and M≥2. Together with the symmetry dimension zero for n≤3 this is a universal detailed-balance threshold for this model. For n=4, polynomial factorization and evaluation at one base give the four nonzero edge currents J01=J13=−(M²−1)/(144M³), J02=J23 positive with the same magnitude (opposites by skew symmetry; other unordered edges zero).

The theorem is about the chosen uniform-digit stationary ensemble, not proof that physical time emerges from four addends. The Shannon conditional entropy of a dropped fiber is log2(size) only for uniform conditional distribution; it is at most that value generally. For a 3-element fiber with probabilities 1/2,1/4,1/4 the entropy is 3/2 bits, not log2(3). Deterministic bijections preserve Shannon entropy. The term “entropy production” must distinguish this loss-of-information quantity from thermodynamic entropy.

## 7. Geometry, gravity and quantum control results

### 7.1 Gauss and Fredholm

For a connected finite undirected weighted graph with Laplacian L defined as outgoing neighbor difference, the kernel is the constant vectors and the image is zero-sum vectors. With source δ0−1/V, the Poisson equation has a solution unique up to a constant. Summing it over B cancels internal directed edges; the outward flux is 1_(0∈B)−|B|/V. The manuscript's 1−|B|/V assumes the box contains the source. More generally the compensating uniform term is total source charge divided by V.

Three exact rational graphs on the same additive group of 30 points give the same source-containing box flux (9 checks), yet distinct potential differences:

| Adjacency generators | Weights | φ(1)−φ(0) |
|---|---|---|
| 1 | 1 | 29/60 |
| 15,10,6 | 1,1,1 | 9667963/44444820 |
| 15,10,6 | 1,2,3 | 4365931/40692300 |

This isolates the need for the adjacency rule and conductances. CRT factor count is insufficient to force a spatial Laplacian. For a nonwrapping d-dimensional regular cube side L with the source inside, mean flux per boundary oriented edge is (1−L^d/V)/(2d L^(d−1)); d=3 has an inverse-square leading law with exact finite-volume correction, not a universal exact inverse-square law at all scales.

The tray weight gcd(M,A)/A is precisely the probability of a particular compatible tray reading under uniform sampling of a complete joint period. For A=36,37,73,1332 and other tested trays, the count of compatible readings is A/gcd(M,A). The statistics do not force the dynamical coupling in a chosen Laplacian. Even coprime lanes need a distributional assumption for statistical independence. A deterministic observation or reconstruction does not by itself determine mutual information.

### 7.2 Signature and winding

The flanks satisfy M≡1 mod (M−1) and M≡−1 mod (M+1) when moduli are positive. The split-complex norm N(a+bj)=a²−b², j²=1, is multiplicative. It is a valid algebraic candidate for an indefinite metric, but the congruences by themselves do not force the physical Lorentzian metric. Descartes Q_n(k)=(Σk)²−nΣk² on n+2 variables has matrix 11^T−nI, eigenvalues 2 once and −n with multiplicity n+1 for n>0, yielding the stated signature.

With S the cyclic shift and H=2I−S−S^(-1), the identity (2−z−z^(-1))^k=(−1)^k z^(−k)(z−1)^(2k) proves the signed image sum of binomial coefficients for H^k at any cycle size. All 1946 new tested entries matched (N=7,11,13,36,37,73,101). H^k is not a unitary quantum time evolution: at k=1 the row squared norm is 6 on these cycles. A constructive next step uses U=(I−iH)(I+iH)^(-1), the rational Cayley transform of self-adjoint H; exact unitarity was verified at N=7,11,13. This supplies an exact arithmetic unitary model candidate. Identifying it with a specified physical Hamiltonian or continuum evolution still requires a scale and convergence statement.

## 8. Status of the manuscript ledger

| ID | Revised status and scope |
|---|---|
| A1 | Mathematical identity proved; precision and authentic observation conditions required. Repository WindingEngine.lean exists. |
| A2 | Universal Euclidean floor-drop proved. New seventh-order application tested. Named Rust file not located in reviewed trees. |
| A3 | Proved for e=±1 and the stated hypotheses; unrestricted version false. StarLift.lean exists. |
| A4 | Linear propagation proved; blindness criterion needs the input factor. New parity and mod-four support laws. Historical-intent claim unsupported. |
| A5 | Six lanes irredundant for the original full window. Four lanes do not give the stated coverage. Extended d_min requires a window. |
| T1 | Allowed dimension and actual nonreversibility threshold proved; new rank bound/rank receipts; physical interpretation open. |
| T2 | Conditional uniform-fiber entropy formula, not universal entropy production. |
| T3 | ×4 orbit law proved and every odd-shell point tested; physical c(N) definition and scaling derivation not available in examined record. |
| T4 | Existing stirling_transport.py source located; no new rerun or global claim made. Uniformity claims require their sampling and admissibility hypotheses. |
| G1 | Exact graph theorem for zero-sum source; source-containing box condition and connectedness. |
| G2 | Conditional uniform compatibility weight proved; physical conductance not forced. |
| G3 | Arithmetic flanks and split-complex norm proved; Lorentzian physical emergence open. |
| G4 | Signature proved for n+2 variables and positive n. |
| Q1 | Binomial winding theorem for H=2I−S−S^(-1); distinct from unitary propagation. New exact Cayley alternative. |
| Q2 | Repository compensated order-34 radial rate statement located; no local Lean build. Separate new analytic proof of raw f odd-order limit in Section 4. |
| Q3 | Denominator zero progression proved; entire-function radial singularities require analysis. |
| Q4 | Odd-order f lap proved; exact geometric tail correction is necessary. No blanket all-17 truncation. |

The reviewed trees contained formal/universal/WindingEngine.lean, formal/universal/StarLift.lean, formal/universal/QuantumRadialSmoke.lean, adapters/MockThetaAnalytic/FORPhiRate.lean and FOROrder34Rate.lean. Some names in the supplied ledger (ProfiniteMechanics.lean, ShadowEntropy.lean, paper_checks.py, gravity_checks.py, transfer_lead.py, mock_theta_shadow.py, fluid_alignment.py, lifted_transduction.rs) were not located in the PR40 tree or checked branch trees. This is a source-location limitation rather than proof they do not exist on any other ref or in local work. Source inspection does not certify compilation.

## 9. Highest-value next investigations

1. **Mechanism at 36·37.** Seek an exact, authentic, fiber-respecting map or conjugacy between the ×4 period-six sector and the 1332 sister tray. Cardinality equality is a target; direct residue maps already fail. Try phase-cycle labels that do not discard information, validate against other allowed prime sets, and use an explicit negative control. If no canonical relation exists, keep the equality as arithmetic only.
2. **Seventh-order analytic bridge.** Derive compensated root-of-unity packets from the exact Laurent depth and coefficients. Test multiple depths including 37/73, written analytic cancellation criteria, and limit uniformity. This is a targeted next step instead of another wide prime census.
3. **Cascade blind-lane lifting.** Use the exact mod-four support theorem at higher precision; derive the mod-eight support and measure first visible depth of the fixed slip in lifted auxiliary reads. Cross-check with independent compositional inversion.
4. **Realized currents and physics.** Seek a universal lower-bound proof for rank n−3, derive admissible scale and graph-generator rules, and test a unitary propagator against known physics under explicit assumptions and observables.
5. **Missing empirical definitions.** Retrieve the original prime-hunt rules, windows, baseline, SQ-BRIDGE configurations, true diffusion coefficient and weight statistic. Continue PR40's existing collector and CONNECT work only with owner authorization and without overwriting recorded failures. CY5c also remains a separate preregistered missing test.
6. **Model discrimination.** Preserve the CY8b conclusion; strengthen the design to separate local-factor versus naïve models before claiming superiority. Establish fresh out-of-sample gates.

## Sources and reproducibility

Repository (pinned links):
- PR #40: https://github.com/Skyelabz210/Theory-of-the-One/pull/40
- Direct mock definitions: https://github.com/Skyelabz210/Theory-of-the-One/blob/d0728ea6a7be29fa1f33eeef61dc8208abd3352a/evidence/current/ramanujan-mock-theta-2026-12-13/mock.py
- Winding engine: https://github.com/Skyelabz210/Theory-of-the-One/blob/d0728ea6a7be29fa1f33eeef61dc8208abd3352a/formal/universal/WindingEngine.lean
- Star lift: https://github.com/Skyelabz210/Theory-of-the-One/blob/d0728ea6a7be29fa1f33eeef61dc8208abd3352a/formal/universal/StarLift.lean
- Compensated radial rate: https://github.com/Skyelabz210/Theory-of-the-One/blob/d0728ea6a7be29fa1f33eeef61dc8208abd3352a/adapters/MockThetaAnalytic/FOROrder34Rate.lean
- Laws collection U04 records (especially :0017, :0049, :0051): https://github.com/Skyelabz210/Theory-of-the-One/blob/d0728ea6a7be29fa1f33eeef61dc8208abd3352a/evidence/current/laws-collection-2026-12-30/collect/U04-prime-family.records.jsonl
- Stirling transport: https://github.com/Skyelabz210/Theory-of-the-One/blob/d0728ea6a7be29fa1f33eeef61dc8208abd3352a/evidence/current/december-studies-2026-12-28/stirling/stirling_transport.py

Classical references:
- NIST DLMF §17.8, Jacobi's triple product (and its derivative yielding the cubic identity): https://dlmf.nist.gov/17.8
- NIST DLMF §25.15, Dirichlet L-functions: https://dlmf.nist.gov/25.15
- Aaron Slipper, *Modular Magic*, level-one modular forms and Δ: https://people.math.harvard.edu/theses/senior/slipper/slipper.pdf

The companion ZIP contains exact Python programs, JSON result receipts, logs, the local design, post-observation controls, and a SHA-256 manifest. Run individual programs with Python 3 in a fresh directory containing the extracted files. No external Python dependencies. Scripts write their corresponding JSON; stdout is captured in logs. Distinct tests count different kinds of checks; the counts should not be added and described as one statistical sample. This is a standalone research audit, not a commit or an alteration of the repository's ledger. No full production CRAM harness, formal proof compilation, experimental physics validation or external independent replication was performed.

**Recommended disposition:** retain the manuscript's strongest exact identities, update the scopes, and advance the concrete mechanisms above. The new winding-to-pole-depth result and 1332 orbit match are high-value bridges for further exploration.
