# CRAM — Mock-theta insight mining and ring-aware extension

**Date:** 2027-01-01  
**Input:** supplied four-ring mock-theta report and exact-integer harness, from the working archive.  
**Scope:** independent replay, exact algebraic compilation, coefficient transport, observability and fault correction. This is a standalone extension of our prior CRAM model; no upstream repository or manuscript transcription was changed.

## Executive finding

The supplied harness passed every assertion without modification. It provided a productive bridge from the previous four-ring address engine to the cyclotomic coefficient layer. The largest new finding is stronger than the second-precision recovery in our preceding f3 work:

**The unscaled third-order f and fifth-order f0 lap observations jointly generate the entire primitive 37th-root cyclotomic integer ring.**

An explicit integer polynomial of total degree eight, with 44 monomials, recovers the underlying root from the two observations. This is an exact polynomial identity over the integers, so it survives reduction into any commutative coefficient ring, including composite and nonreduced rings. It explains how the same state can be observed through distinct mock-theta operations and then disambiguated without adding a new address modulus. It also gives a second recovery mechanism for all previously certified f3 collision characteristics.

Three additional mechanical results were developed:

- The odd inert primes in the supplied torus, including shadow 11, act on the stripped seventh-order functions through a commuting six-state signed permutation group. Their address strides are exact affine transformations of the normalized norm coordinate. We obtained the signs, verified the large-stride operators, and proved an additional finite-address obstruction.
- A minimal redundant readout of period 299 makes the four-ring torus plus its existing sister correct any one independently corrupted register. The full Safe Basis configuration obtains the same guarantee with check periods 231 and 5313.
- The remaining original third-order functions exhibit distinct root-order switches. In particular chi has a six-class period law; the 3 boundary changes the exact block multiplier, while the 2 boundary changes which normalization is invertible.

These are distinct mathematical mechanisms. Exact ring computation does not by itself establish a representation of every real or complex number, nor historical attribution of these operations.

## 1. Supplied harness replay and receipt

The attached Python was extracted verbatim, compiled and executed. All five suites passed, with the two portions of Suite 1 reported separately. The source harness's declared claim-block SHA-256 is

`2e4b69154df8e612f760ab24dad9cb31379825760637bf5a91a048757d879aa1`.

This records the input we executed; it is not an independently registered prospective protocol. The unmodified output is in `supplied_harness.log (regenerate locally)`.

| Supplied suite | Result |
|---|---|
| Odd third-order f, ten root orders, five lanes, three routes | PASS |
| Even compensated f, nine root orders, five lanes, two routes | PASS |
| Fifth-order f0/f1, even psi0, mod-2 comparison, nilpotent jet and split scalar check | PASS |
| Seventh order, p=5 and p=13, giant-index pole depth | PASS: 24 + 4 stride checks |
| Three injected ring fault signatures | PASS |
| Four particular negative controls + prime-class witness | PASS |

The actual fourth suite injects the 4160 shift into ring 365 only and detects the (365,584) mod-73 lock. This is not the effect of a coherent shift of the entire source address. A coherent shift remains a lawful state and therefore cannot be detected simply by pairwise compatibility. Likewise the exact implemented mutants are the odd-f sign, lap truncation, p=13 sign and composite Fermat inverse; no separate shifted-offset mutant was executed by the attachment.

The new class witness is independently verified: p=97 and p'=671599328497 are both prime and equal modulo 22,386,644,280, the joint period of the listed four rings, Safe Basis and 36|37 cylinder. They differ by 30 of these periods. Their Gaussian representations are (9,4) and (638671,513516); their quartic values are -1 and +1. This independently reproduces the report's prime-class collision.

## 2. Exact reversible mock-theta coordinate at root order 37

### 2.1 Integral lap observables

For an odd primitive root z of order d, define

\[
\alpha_d=\sum_{m=0}^{d-1}z^{m+1}\prod_{j=1}^{m}(1+z^j)^2,
\qquad
\beta_d=\sum_{m=0}^{d-1}z^{(m+1)(m+2)/2}\prod_{j=1}^{m}(1+z^j).
\]

Both are finite, integral, inversion-free polynomials in the primitive root. The third-order f and fifth-order f0 direct pointwise series have respective complete-block ratios 1/4 and 1/2. Reversing each finite block using the product of (1+z^j) for j=1..d-1 equal to one gives

\[
f(z)=\frac43\alpha_d,\qquad f_0(z)=2\beta_d.
\]

The f3 vector at d=37 was independently reproduced from the previous direct inverse-product construction. We keep alpha and beta unscaled: dividing 3f by 4 or f0 by 2 in characteristic two is not a valid live ring operation.

The third integral companion gamma for fifth-order f1 is also compiled. Each of alpha, beta and gamma has precisely 36 distinct algebraic conjugates at d=37.

### 2.2 Global joint collision test

For every inverse-pair representative j in the 35 nonidentity conjugations, compute the 18 independent resultants of differences for each function:

\[
N_{F,j}=\left|\operatorname{Res}_x(\Phi_{37}(x),F(x)-F(x^j))\right|.
\]

A collision of both observables must reduce two corresponding differences to zero in the *same* residue-field embedding. Thus the characteristic must divide both corresponding resultants. This is necessary but not sufficient: the two norm divisibilities can correspond to different embeddings.

The exact GCDs between the alpha and beta norms are only 37, 37*149 and 37*223. Apart from 37, the only candidate joint collision characteristics are 149 and 223. They occur for j=5 and j=12 respectively (including inverse conjugations).

Direct evaluation confirms that these candidates have no simultaneous collision. The individual collisions do not coincide in their root pairs.

| Characteristic | alpha alone | beta alone | gamma alone | alpha + beta |
|---:|---:|---:|---:|---:|
| 149 | 31 | 32 | 33 | **36** |
| 223 | 34 | 33 | 32 | **36** |
| 135049 (quadratic extension) | 35 | 36 | 36 | **36** |

The previous f3 exception locus comprises 43 split primes and one nonsplit characteristic 135049. Across all 44 fields the joint alpha-beta observation separates all 36 roots. Alpha-gamma fails to fully separate one pair at 149, so beta is the useful companion here.

This is not merely the result of a bounded prime scan. The norm GCD restriction covers all prime characteristics; only the listed candidates require a direct root-pair check. For normalized f and f0 the scalings must be units (characteristics other than 2 and 3). For the unscaled integral lap values, these characteristics are valid observations too.

### 2.3 Stronger certificate: recover the root itself

Separation is not the endpoint. We formed the power-basis columns of all monomials alpha^i beta^j of total degree at most eight. There are 45 candidate columns in a 36-dimensional integer lattice. Exact 36-row determinants were computed from selected groups of columns. Eight minor trials found four determinant witnesses with cumulative GCD one. The resulting Bézout combination, solved by exact linear algebra offline, supplies an explicit integer polynomial P satisfying

\[
\boxed{P(\alpha_{37},\beta_{37})=z}
\]

identically in Z[z]/Phi37(z).

The polynomial has 44 nonzero monomials, total degree eight, and integer coefficients whose largest magnitude requires 592 decimal digits. The coefficients are stored in `integral_basis.json`. Their size is an offline certificate property; for live execution they are reduced modulo the declared coefficient ring. The independent verifier multiplies and reduces integer polynomials directly, rather than trusting the determinants or the numerical conditioning of the calculation.

This identity implies

\[
\mathbb Z[\alpha_{37},\beta_{37}]=\mathbb Z[z].
\]

It is a universal reconstruction formula for the cyclotomic root coordinate: for any commutative ring and any z satisfying Phi37(z)=0, the same polynomial identity holds after specialization. If two such roots have identical unscaled alpha and beta, they are equal as ring elements.

At characteristic 37 the scalar roots coalesce; the full local algebra remains F37[e]/(e^36). Alpha(1+e) and beta(1+e) have first-order terms 33e and 2e respectively. The integral inverse recovers the nilpotent-bearing root rather than claiming the residue field has 36 distinct scalar roots. A scalar reduction cannot recreate discarded coefficients.

### 2.4 Operational implementation

The paired readout adapter accepts event-labelled unscaled observations in the same coefficient ring. It evaluates P and verifies both the cyclotomic relation and the two original observations at the recovered coordinate. Different events, unequal coefficient rings and out-of-image pairs are refused. All operations in the evaluation are modular adds, multiplies, powers and fixed integer coefficients.

| Certificate or test | Result |
|---|---:|
| Integral inverse identity | Exact |
| Exact determinant minors sampled | 8 |
| Root conjugations across 19 coefficient moduli | 684/684 |
| Root recoveries at 44 previous exception fields | 1,584/1,584 |
| Typed joint reads through the adapter | 252/252 |
| Deliberate different-event reads refused | 252/252 |

This is a second route to recover a collision hidden by projection, independent of the previous p² precision-lifting solution. It concerns the cyclotomic root coordinate, not the full integer source number or the non-abelian prime-class bit.

## 3. The seventh-order prime transport

The report's p=5 and p=13 identities suggest a genuine address operator. The normalized coefficient coordinate is

\[
D_j(n)=28n+c_j,\qquad(c_0,c_1,c_2)=(1,-3,9).
\]

Let a_j(n) be the coefficient of q^n in (q;q)_infinity times the j-th seventh-order function. Garvan's published Theorem 5.4 gives a signed lattice count with 7a²-b²=6D_j(n), a cone restriction 3|b|<7|a|, and explicit congruence/sign weights. His Theorem 5.6 gives associated inert-prime coefficient relations. Rather than leaving the sign undetermined, we derived the sign directly from the lattice weight and verified it against independently generated q-series.

Source: F. G. Garvan, [New mock theta function identities](https://qseries.org/fgarvan/papers/newmock57.pdf), Theorems 5.4 and 5.6. Standard seventh-order q-series definitions also appear in N. Andersen's [Vector-valued Modular Forms and the Seventh Order Mock Theta Functions](https://mathdept.byu.edu/~nick/papers/mtc7.pdf), introduction.

### 3.1 One compiler for all inert primes

For p inert in Q(sqrt(7)), multiplication of both lattice coordinates by p multiplies D by p². The destination branch k is the unique one satisfying c_k=p²c_j mod 28. The transformed index is

\[
n'=p^2n+\frac{p^2c_j-c_k}{28}.
\]

The fraction is an integer constant known at compilation. In the live residue path it is one affine multiply-add.

With e=(1,-1,-1), choose signs to restore the cone's congruence representatives. The quadratic character (12/a) and (12/b) factors contribute a product of one under p scaling; the sign change used for b cancels in sgn(b)(b/7). The remaining coefficient sign is

\[
\boxed{\ a_k(n')=\left(\frac{p}{7}\right)e_je_k\,a_j(n)\ }.
\]

The necessary inverse uses division by p in the lattice proof only. Because 7 is a quadratic nonresidue modulo p, if p divides the norm then p divides both lattice variables; hence the scaling bijection is exact. For p≥5 inert, p does not divide 6 or 28, so reindexing is valid. This handles the admissible nonnegative indices, with negative destination addresses refused.

| Prime | Source 0 → destination (offset, sign) | Source 1 → destination (offset, sign) | Source 2 → destination (offset, sign) |
|---:|---|---|---|
| 5 | 1 (+1,+) | 2 (-3,-) | 0 (+8,+) |
| 11 | 2 (+4,-) | 0 (-13,-) | 1 (+39,+) |
| 13 | 0 (+6,-) | 1 (-18,-) | 2 (+54,-) |
| 23 | 1 (+19,-) | 2 (-57,+) | 0 (+170,-) |
| 73 | 2 (+190,+) | 0 (-571,+) | 1 (+1713,-) |

The report's first two prime cases are thus part of one general compiler. The signs above are for the stripped coefficients a_j as defined, not unspecified ± branches.

### 3.2 The internal phase is cyclic six, not dihedral

Absorb e_j into the coefficient label, defining b_j=e_j a_j. Then

\[
b_k(n')=\left(\frac p7\right)b_j(n).
\]

The branch coordinate rotates according to p² mod 7, an order-three group. The remaining sign is one order-two character. The map p mod 7 to the square class value and Legendre character is an isomorphism from the six-element unit group to C3×C2=C6.

All these signed transport operators commute. Their affine address composition also commutes: both paths multiply D by p²q². Their internal phase orders are:

| Prime | Internal phase period |
|---:|---:|
| 5 | 6 |
| 11 | 3 |
| 13 | 2 |
| 23 | 3 |
| 73 | 6 |

This supplies another exact six-phase mechanism with a three-way branch and two-way sign. Returning to an internal phase does not restore the source address; forward transport multiplies D and may lose residue precision when the prime divides a target period. The relation with the earlier 1,332-state orbit map is structural at this stage, not a demonstrated identity of historical glyph labels or original ring addition.

### 3.3 Extended exhaustive coefficient tests

The exact lattice oracle generated 1,000,001 signed coefficients for each of the three functions. The independent direct q-series oracle ran to 25,000 in each of ten coefficient rings (L, five constituent lanes and four readout rings), each recurrence executed in its declared modulus.

| Prime | Stride comparisons | Nonzero comparisons | Forced-zero checks at odd valuation |
|---:|---:|---:|---:|
| 5 | 120,000 | 28,292 | 500,000 |
| 11 | 24,794 | 6,185 | 249,997 |
| 13 | 17,752 | 4,480 | 214,285 |
| 23 | 5,672 | 1,509 | 124,997 |
| 73 | 563 | 177 | 40,542 |

Full result across all 88 eligible inert primes through 1000: 188,252 exact stride comparisons and 2,255,646 odd-valuation zero checks. All pass. A joint filter with the five specified primes rejects 329,399, 329,389 and 329,394 distinct indices respectively in the three one-million-address coefficient ranges, with every rejection confirmed zero. This is a sufficient zero test, not a complete nonzero test.

An independent random-access coefficient routine scans only possible lattice coordinates for a single norm and passed all 15,003 checks at n=0..5000. This avoids computing preceding q-series terms when a sparse coefficient oracle is appropriate.

The affine transport adapter runs directly on the unchanged CRAM State multiply-add and fixed port reads. It passed 1,302,000 port comparisons over both widths, including signed 2048-bit inputs and 40 consecutive prime steps per test state.

### 3.4 Depth and source alias: a second finite-address obstruction

An inert p cannot divide the represented norm to an odd valuation. If v_p(D_j(n)) is odd, the coefficient is exactly zero. If it is even, divide the norm by successive p² factors in the mathematical oracle, changing branch and sign as appropriate. An even valuation alone does not prove the coefficient nonzero.

The runtime adapter requests a declared auxiliary p^e observation and reads the first nonzero valuation layer by modular tests. It refuses to infer an exact depth when the witness only establishes a lower bound. It never silently stores a full quotient.

The obstruction becomes explicit:

| Source branch | Address | Stripped coefficient |
|---|---:|---:|
| 0 | 6 | -1 |
| 0 | 18,151,333,206 | 0 |

The difference is exactly the previous three-register joint width 18,151,333,200. All 40 fixed port readings agree. The first norm D_0(6)=169=13². The second norm has 13-adic valuation exactly one. Thus its coefficient vanishes by inertness.

There is also a general proof for arbitrary fixed address moduli. Let T be their least common multiple, and p=13. Starting with a_0(0)=1, repeated p² transport gives

\[
n_k=\frac{13^{2k}-1}{28},\qquad a_0(n_k)=(-1)^k.
\]

Let e=v_13(T), choose an odd t≥e, and take 2k>t. Then n'_k=n_k+T*13^{t-e} shares every fixed address residue with n_k, while D_0(n'_k) has valuation exactly t and hence coefficient zero. The same construction works from the nonzero seeds in branches 1 and 2. Tests include periods with 13^33 support and very large address periods.

This is a distinct limit from the non-abelian prime-class obstruction. The stripped coefficient read is not determined by any fixed finite collection of ordinary address residues. The mechanism is a depth-sensitive norm valuation, and dynamic auxiliary observations can resolve it for specific inputs.

For inverse affine transport on target modulus t, use ordinary inversion only when gcd(p,t)=1. Otherwise a fresh read modulo p²t carries the scaled source coordinate p²n mod p²t. This retains it without live integer division. All 13,500 inverse checks pass in their declared ordinary or scaled representation; 5,400 missing-lift requests correctly refuse.

## 4. General coefficient-ring geometry

Let d=p^a m with gcd(p,m)=1. In characteristic p,

\[
\Phi_d(x)\equiv\Phi_m(x)^{\varphi(p^a)}\pmod p
\]

when a>0 (exponent one when a=0). The separable factors of Phi_m all have degree ord_m(p); for m=1 use degree one. Thus each local factor has extension degree f=ord_m(p), with nilpotent multiplicity phi(p^a), and the number of factors is phi(m)/f.

This identifies four regimes, not merely two: split fields, extension fields, split nilpotent jets and extension nilpotent jets.

Independent factorization of all orders 1..120 in eight characteristics (2,3,5,7,11,13,23,73) produced 960 matching cases.

For the 37-root readout specifically:

| Characteristic | Local decomposition of degree 36 |
|---:|---|
| 2 | 1 factor, degree 36 |
| 5 | 1 factor, degree 36 |
| 13 | 1 factor, degree 36 |
| 23 | 3 factors, degree 12 |
| 73 | 18 factors, degree 2 |
| 11 | 6 factors, degree 6 |

This is why scalar readings alone miss the full state. Even the shared address order may require different extension coordinates. On the 8 lane, the characteristic-two decomposition describes the reduction modulo 2; it is not a declaration that Z/8 is a field.

The exact integral lap compiler was tested for all root orders 1..400. It compared reversal, direct product and sawtooth routes for the applicable functions and then independently checked 290 modular route evaluations. Observed maximum absolute coefficient heights are 192 for 3f at odd order 385, 52 for even compensated f at 286, 36 for fifth-order f0, 48 for f1 and 14 for even psi0. These are finite observations, not an all-orders coefficient bound. The finite ring evaluation remains exact even if a future integral coefficient exceeds the centered lift range.

## 5. Additional third-order root switches

The supplied report calls attention to chi's 3-boundary. The remaining original third-order definitions are given in F. G. Garvan's [lecture notes](https://cbmsweb.org/wp-content/uploads/2023/07/Garvan-lecture5.pdf), third-order function slide. We compiled the complete denominator-period products for phi, psi and chi at primitive roots. The following are pointwise direct-series statements, not unproved assertions about radial limits or compensated functions at poles.

For chi, each denominator factor is 1-z^j+z^(2j). Its complete-period product at primitive order d is

\[
P_d=2-2\cos(d\pi/3),
\]

which follows by evaluating x^d-1 at the two primitive sixth roots. Hence the entire classification is governed by d modulo six:

| d mod 6 | Block product | Direct root behavior | Integral readout |
|---:|---:|---|---|
| 0 | 0 | Denominator zero | Pole-depth/compensation needed |
| 1,5 | 1 | Unit periodic block; no pointwise convergence | Finite block only |
| 2,4 | 3 | Block ratio 1/3 | 2 chi |
| 3 | 4 | Block ratio 1/4 | 3 chi |

For nonzero product the numerator repeats over d terms. Let S be the sum of numerator terms multiplied by the remaining suffix denominator factors. The finite block is S/P and the direct convergent sum is S/(P-1). In the unit case the term at every completed period is 1, so the direct series cannot converge. All 133 unit cases tested have nonzero block sums as well.

The compiler also verifies:

- phi denominator period k=d/gcd(d,2), product 2 when k is odd and zero when k is even. For odd d the phase is +1; for d=2 mod 4 it is -1, so the suffix normalizer is 3. For d divisible by 4 a denominator vanishes.
- psi has an odd-exponent denominator. At even d, k=d/2, the complete product is 2 and the numerator phase is (-1)^k. Its exact suffix normalizer is 2-(-1)^k. At odd d the denominator hits zero.

All 1,200 complete-period identities (four hundred orders for each of these three functions) pass. This reveals a useful operational seam: 2 chi must remain scaled on an even coefficient ring, and 3 chi can be unscaled on L where 3 is a unit but not automatically after attaching a coefficient ring divisible by 3. The distinction is computationally necessary, not a choice of numerical convention.

## 6. Error-correcting four-ring geometry

The four ring moduli have product 662,842,336,000, but L=lcm=873,080. Exactly one of every 759,200 possible independent scalar tuples is compatible. The joint Safe Basis/sister width is 201,681,480. With 780 and 1820 added, the joint torus width is 18,334,680, and the base/sister width is eleven times that. For a given extended-torus position there are eleven residues in the larger width, not eleven different lawful preimages of a jointly specified base-and-sister pair.

The mathematically useful distinction is a residue **code**, whose minimum Hamming distance is the smallest number of channels changed by a nonzero address displacement. For register moduli m_i with joint width T, this distance is

\[
d_{min}=\min_{p^e\parallel T}\#\{i:p^e\mid m_i\}.
\]

Proof: any nonzero displacement modulo T fails at least one maximal prime-power divisibility condition; all registers carrying that power differ. The displacement T/p attains the number of registers carrying that full power. Hence the formula is exact.

The four rings have one unique maximum prime power, 23. Exactly 22 nonzero isolated shifts of the 11,960 register are invisible, namely 520,1040,...,11440. All isolated changes in the other three registers violate at least one existing gate.

At unchanged joint width, the existing sister 13432 raises minimum distance to two: every single-register fault becomes detectable. But two carriers of a maximal prime-power component are not sufficient to decide which value is correct.

| Register configuration | Minimum distance | Guaranteed single-register property |
|---|---:|---|
| 260,365,584,11960 | 1 | Some undetectable faults |
| Above + 13432 | 2 | Detect all single faults |
| Above + 299=13*23 | 3 | Correct all single faults |
| Four rings +13432 +30030 | 1 | Unique base factors 3,7,11 need coverage |
| Above +231=3*7*11 | 2 | Detect all single faults |
| Above +5313=231*23 | 3 | Correct all single faults |

The 299 check is minimal for taking the five-register torus from distance two to distance three. Its two factors 13 and 23 are precisely the maximal powers appearing only twice. On the full Safe Basis join, 231 and 5313 supply the required additional independent copies. All check moduli divide the respective existing joint width, so they add error-detection/correction physical redundancy, not address resolution or new primary prime lanes.

The correction implementation projects each register to supported maximal prime powers, takes a strict majority and recompiles each individual register through fixed CRT weights. It confirms at most a single register disagreed with the repaired codeword. The algorithm is translation-equivariant, so exhaustive mutation at the zero codeword covers every possible single-register error at any codeword.

- Torus + existing sister +299: all **26,894** nonzero single-register substitutions corrected.
- Full Safe Basis configuration with 231 and 5313: all **62,167** substitutions corrected.
- 3,000 additional signed 2048-bit controls corrected.
- 432 injected whole-polynomial single-ring faults corrected at primitive order 37 (15,552 scalar coefficients).

The explicit double-error control demonstrates a possible miscorrection beyond the guaranteed contract. Independently acquired redundancy is essential; deriving all checks from an already corrupted register does not authenticate the source. A coherent address shift such as the L/2 two-register half-turn can produce a lawful new state and so requires event tracking or additional source evidence.

## 7. Pole-depth floor-drop without live division

For seventh-order summand index n=Kd+r, the three denominator multiplicities are

\[
K+\left\lfloor\frac{2r}{d}\right\rfloor,
\quad K+\left\lfloor\frac{2r-1}{d}\right\rfloor-\left\lfloor\frac{r-1}{d}\right\rfloor,
\quad K+\left\lfloor\frac{2r+1}{d}\right\rfloor.
\]

The corrections are compiled in a small residue table. At the unique split r=(d-1)/2 for odd d the correction triple is (0,0,1); at r=d/2 for even d it is (1,0,1). The first pole is not always ceil(d/2) in all three branches: for odd d it starts one index earlier in the third branch, and for even d the second branch starts later.

With source witnesses r=n mod d and s=n mod d*t, the decoder retains dK=(s-r) mod d*t. It adds each precompiled correction multiplied by d. When gcd(d,t)=1 the ordinary residue is recovered by multiplication by the inverse of d; otherwise the scaled ring representation is retained. No live division or stored K is necessary.

Tested all d=2..200, direct denominator enumeration 121,191 times, and 358,200 giant 4096-bit source depth readouts across six rings. Of these 206,100 use the scaled representation. These are summand denominator orders, not automatically the pole order of an infinite summed mock-theta function.

## 8. Insight ledger and next architectural action

| Insight | Status | Operational outcome |
|---|---|---|
| All supplied harness suites | Replayed PASS | Preserve input and checks |
| Primitive 37 paired lap inverse | Exact integral certificate | Recover root directly with two typed observations |
| Complete previous f3 collisions | 44/44 pair-local recovery | Use pair first, precision lift when needed |
| Seventh-order five prime signs | Derived from sourced cone, exact scan | Shared affine compiler plus six-state phase |
| Seventh-order depth alias | General proof + explicit 40-port collision | Refuse missing depth or request fresh witness |
| 299 redundant check | Exact minimality within configuration | Single-register correction |
| 231 and 5313 checks | Exact distance and error enumeration | Extend correction to S6/sister join |
| Prime-local algebra | Exact factor-type theorem and independent 960 cases | Split/extension/jet-aware readout |
| Third-order chi 2/3/6 switch | Exact product proof and 400 orders | Select finite block, convergence normalizer, or pole mode |
| Other phi/psi switches | Exact product proof and finite-block construction | Normalizer and denominator availability checks |

Recommended live observation flow: preserve the original primary register state; declare function, root order, coefficient algebra, event and normalization; use the integral lap when available; use a paired readout to decode the 37-root coordinate; use the precision lift or separate valuation/class witness only when the requested observable needs it. Independent redundant readouts correct one channel fault before interpretation. A class-dependent coefficient requires its own input rather than an assumption that every address ring sees it.

The supplied report uses the expression “Address Layer (Q^ab).” Its exact polynomial residue computations do not mean a finite coefficient ring contains the whole cyclotomic field or all its integer coefficients. A fixed modulus preserves its quotient, not every invariant of characteristic zero. The new joint integral inverse is unusually strong precisely because it has an explicit identity valid before taking any quotient. It also does not recover the arbitrary integer source from fixed residues.

Scope boundaries: this work tests the user's supplied arithmetic and extends it with documented algebraic operators. It does not establish that the manuscript's scribes used these mock-theta functions, does not establish every analytic radial-limit formula, and does not complete all seventeen functions. The new operator/decoder modules are standalone mechanical implementations in the preserved local CRAM model. Authentication still requires a trustworthy source of each event and independent redundant observations.
