# CRAM — ring-aware computational architecture
## Integration of the independent end report, extended tests and new mechanical results

**Date:** 2027-01-01  
**Input:** supplied independent computational audit (original text excluded from this public archive).  
**Implementation:** standalone extension of the prior Dresden CRAM atlas and residue engine. No upstream repository was modified.

## Executive result

The end report is particularly valuable because its unexpected results identify changes of algebra, not merely changes of numerical address. The expanded system makes this distinction explicit. The core is a phase-locked, reversible residue substrate with the unchanged Safe Basis (2,3,5,7,11,13), base 30,030, and sisters 13,432 and 10,800. Forty existing readout ports remain operational. The extension introduces a compiled target readout, scaled winding, an invertible orbit transport, typed ring-dependent observations, and independent spectral and class-sensitive readers.

Three advances go substantially beyond the supplied report:

1. **Complete spectral exception locus.** The exact f3 value at primitive 37th roots has 36 distinct algebraic conjugates. Their differences yield 18 independent norm certificates. Complete factorization and recursive primality proofs show that 43 split primes and precisely one nonsplit prime cause collisions, apart from the degenerate characteristics 2, 3 and 37. All 44 exceptional characteristics recover the full 36-value spectrum at the second precision level in the appropriate coefficient ring.
2. **Explicit transport of the 1,332-sector.** A reversible coordinate map replaces the mere orbit cardinality match. Its extension covers all 14,652 states in the periods 6 and 30, including the eleven-sheet lane. A nontrivial carry is needed to transport addition. All 1,774,224 pairs in the 1,332-state sector were tested.
3. **Universal carry threshold.** The report's finite polynomial certificate can be replaced by a short exact induction showing W01 < 0 for every n >= 4 and every integer base b >= 2. The rational circulation vanishes identically for n <= 3. The rank law is separately certified at all n=2..120 in eight bases.

The ring dependence is directly observable. At base 36 and n=4, the rational flux matrix has rank two, as does reduction to the fields of characteristics 11 and 13. It vanishes in characteristic 37. This is a valid projection of the same flux, rather than an arithmetic contradiction. Conversely, equal fixed address readings can coexist with distinct prime-class signs because those signs are not functions of a fixed residue address.

## 1. Executable architecture and separation of concerns

The previous atlas retains 78 physical positions, 74 numbered faces (72 with live programs), 134 records and 129 runnable programs. Its two widths replay 3,143 instructions and reverse them exactly. Existing source statuses remain unchanged, including five open records.

```mermaid
flowchart TD
    A["S6 and sister trays"] --> B["Ring-aware read plan"]
    B --> C["Address / winding"]
    B --> D["Orbit transport"]
    E["Explicit coefficient-ring witness"] --> F["Class or spectral reader"]
    C --> G["Typed event receipt"]
    D --> G
    F --> G
    G --> H["Compare or project"]
```

The live register engine stores (r,s,b), the remainders of a common source, not the full source integer or an accumulated quotient. The phase-lock requirements are r=s mod 2, r=b mod 30, and s=b mod 8. The joint widths are 201,681,480 without the third register and 18,151,333,200 with it.

The new `Engine` is a wrapper of the previous `State` and program dispatcher, not a replacement of the existing project. A receipt declares a source, event, observable, coefficient ring and value. It also includes root or prime identity where appropriate. It refuses implicit cross-ring comparisons, inconsistent register sources or events, phase mismatch and invalid normalization. A canonical modular projection is permitted only when the target modulus divides the source modulus. A derived rank does not itself admit a modular projection from a rational rank.

Source and event stamps in this implementation are caller-issued labels. Phase-lock proves arithmetic compatibility, not source authentication. A prime witness must be supplied at ingress: comparing its remainders to the tray confirms compatibility, not uniqueness or a proof that it is the historically intended source.

The command-line demonstration exercises atlas execution followed by its inverse, the 40-port substrate, the explicit orbit map, the class reader, carry rank reads in four coefficient rings and spectral collision resolution. It also rejects an attempted equality comparison of ranks from two fields.

## 2. Fifth Operator and scaled winding

### 2.1 Compiled modular readout

For source periods m_i, a target t is readable precisely when t divides lcm(m_i). At compile time, factor t into mutually coprime maximal prime powers q_j. Assign each q_j to a source period divisible by it. Let T_j=t/q_j and w_j=T_j(T_j^{-1} mod q_j). Summing the assigned w_j produces one fixed coefficient per register.

At runtime the readout is a single parallel modular sum of register values multiplied by these coefficients. It does not reconstruct a magnitude, run a Garner cascade or accumulate a source quotient. All inversion and factor-power decomposition happens during plan compilation. Phase compatibility and source/event equality are validated before the read.

For base M, the minimal sister supporting target t is the product of exactly those maximal prime powers of t that are not already supported by M. Each such power is necessary by the definition of lcm. This is a property of auxiliary period trays, not an addition of prime-power primary lanes.

The test battery covers:

- 220,040 fixed-port reads, compared against both the previous fixed plans and independent signed integer oracles. The inputs include 1,500 signed 2,048-bit integers and 4,001 consecutive signed integers.
- Every target t from 1 to 30,000 using a minimal sister, with 30,000 signed 1,024-bit reads.
- 49,205 deliberately removed prime-power supports, all correctly refusing an unreadable target.
- 5,002 explicit rejected invalid requests, including parity, event, source, ring identity, normalization, comparison and projection checks.
- All permitted divisor projections of the 40 fixed port targets, compared with an independent oracle.

### 2.2 Scaled winding solves an overlapping-sister problem

Let r=X mod m, s=X mod a, g=gcd(m,a), h=a/g, M'=m/g, and K=floor(X/m). When the phase gate passes, s-r is divisible by g. Define u=(M')^{-1} mod h.

Instead of dividing s-r at runtime, carry the scaled winding

\[
w=(s-r)u\bmod a.
\]

Then w=g(K mod h), as a canonical residue in Z/aZ. This works because s-r is congruent to mK modulo a, and M'u is congruent to 1 modulo h.

When gcd(g,h)=1, the reduced winding can be obtained without division by multiplying w by g^{-1} modulo h. Otherwise, the gauge is retained in its declared scaled representation, and compiled target readout can use the original source residues directly. No stored K is required.

| Base | Sister | g | Reduced period h | Read representation |
|---|---:|---:|---:|---|
| 6 | 13 | 1 | 13 | StarLift inverse -2 |
| 11 | 23 | 1 | 23 | StarLift inverse -2 |
| 36 | 73 | 1 | 73 | StarLift inverse -2 |
| 36 | 37 | 1 | 37 | K = r-s mod 37 |
| 30030 | 30031 | 1 | 30031 | Adjacent inverse -1 |
| 30030 | 13432 | 2 | 6716 | Scaled 2K mod 13432 |
| 30030 | 10800 | 30 | 360 | Scaled 30K mod 10800 |
| 11960 | 37960 | 520 | 73 | Reduced winding available |
| 365 | 584 | 73 | 8 | Reduced winding available |

All twelve configured base/sister pairs passed 1,332,012 comparisons with signed integer quotient oracles, including 110,001 consecutive signed sources and 1,000 signed 4,096-bit controls. 555,005 observations specifically used a scaled-only path. Compatibility fractions are 1/g. The report's 75%, 99.81% and 98.63% pairwise rejection rates follow from g=4,520,73 respectively. They describe a different gate family from base-versus-target gating.

## 3. Constructive orbit transport through the 36|37 interface

The report recognizes the correct obstruction: the natural product group of 222 orbits and six phases has exponent 222, so it cannot be isomorphic to the additive cyclic group of order 1,332. But the computational architecture needs a reversible operation, not an arbitrary identification of those natural groups.

### 3.1 Construct the coordinates

Remove the factor 2 from 30,030 and use lane coordinates (a,b,c,h,d) modulo (3,5,7,11,13). Multiplication by four fixes a, rotates nonzero b with order 2, nonzero c with order 3, nonzero h with order 5, and nonzero d with order 6.

Define the six-sector by d != 0, or by d=0 with b and c both nonzero. For d != 0, choose the two six-cycles modulo 13 with seeds 1 and 2. Their sheet sigma and phase k recover d. Normalize b and c by 4^{-k} and encode them as j=7 b_normalized+c_normalized, in 0..34.

For d=0, b and c nonzero, their cycles with seeds (1,2) modulo 5 and (1,3) modulo 7 recover a sheet and two phases. The phases combine modulo 6 by k=3 k2+4 k3. The other sheet gives j=35 or 36.

In both cases set

\[
e=4a+3\sigma\pmod 6,\quad r=e+6k,\quad s=j.
\]

Keep the lane-11 residue h. The reverse operation decodes a=e mod 3, sigma=e mod 2, the normalized b,c and the phase k. Multiplication by 4 becomes

\[
(r,s,h)\mapsto(r+6\bmod36,\ s,\ 4h\bmod11).
\]

When h=0, r+6/s unchanged equals translation by 222 modulo the 36|37 pair. The inverse subtracts 6 from r and multiplies h by 3 modulo 11. This is an explicit bijective dynamical conjugacy, not a claim that original source addition is preserved.

| Period of multiplication by 4 | State count |
|---:|---:|
| 1 | 3 |
| 2 | 12 |
| 3 | 18 |
| 5 | 30 |
| 6 | 1,332 |
| 10 | 120 |
| 15 | 180 |
| 30 | 13,320 |
| Total | 15,015 |

All 15,015 states were traversed. All 14,652 states in the selected sector decoded bijectively and stepped reversibly. The 363 other states correctly refuse this particular encoding. They remain present in the original substrate via their separate orbit types.

### 3.2 Hidden carry in a transported group operation

Write r=e+6k with e,k in 0..5. Transport the cylinder's addition explicitly to orbit coordinates:

\[
(e,k,s)+(f,l,t)=
\left(
(e+f)\bmod6,
(k+l+\mathbf1_{e+f\ge6})\bmod6,
(s+t)\bmod37
\right).
\]

The indicator is the carry across the phase boundary. If the indicator is omitted, the untwisted product operation is wrong in exactly 739,260 of the 1,774,224 ordered state pairs (5/12). All pairs pass with the carry included. Negation also passes for every state. This accounts for the exponent-222 obstruction and provides an actionable operator rather than discarding the 1,332 match.

The transported operation is a designed group law on the selected set. It is not original addition modulo 15,015: the six-sector is not closed under that original addition. Representatives and the j-ordering are engineering choices; glyph-level evidence has not uniquely selected them. The native lane-11 dynamics are carried separately.

## 4. Carry circulation: a universal result

For n digit inputs in base b, let C_ij count digit sums producing output carry j from input carry i. Let E_i be the Eulerian stationary numerator. Put W_ij=E_i C_ij-E_j C_ji. The normalized circulation is W/(n! b^n). This W is skew, has zero row sums and satisfies JWJ=W for the complement reversal J.

### 4.1 Correct orientation and rank

On the zero-sum subspace, the dimensions of the + and - eigenspaces of J are respectively a=floor((n-1)/2) and d=floor(n/2). A complement-invariant skew form comprises the two skew diagonal blocks. Thus its dimension is a(a-1)/2+d(d-1)/2=floor((n-2)^2/4). A complement-antisymmetric skew form is the off-diagonal block and has dimension ad=floor((n-1)^2/4).

The end report accidentally interchanges these two dimensions. It also states a realized rank n-3 for every n in 11..60, which is impossible for even n because a skew matrix over Q has even rank.

The correct maximum from those blocks is

\[
2\lfloor a/2\rfloor+2\lfloor d/2\rfloor
=\begin{cases}
n-2 & n\text{ even},\\
n-1 & n\equiv1\pmod4,\\
n-3 & n\equiv3\pmod4.
\end{cases}
\]

For n=2..120, all eight tested bases (2,3,5,7,11,13,36,37), 952 exact integer matrices realized that bound modulo prime 1,000,003. Since rational rank cannot be smaller than rank of the reduction, and the complement argument bounds rational rank from above, these are exact rational rank certificates. This is a finite certificate, not a proof of full realized rank at arbitrary n and base.

### 4.2 New universal irreversibility proof

The exact entry formula is

\[
F_n(b)=\binom{2b+n-1}{n}-(n+1)\binom{b+n-1}{n}
 -(2^n-n-1)\binom{b+n-2}{n}=W_{01}.
\]

Take t=b-1>0. Divide by the positive binomial B=binom(b+n-2,n) in this mathematical proof only. The sign of F_n is the sign of

\[
R_n-T_n,\qquad
R_n=\prod_{j=0}^{n-1}\frac{2t+2+j}{t+j},
\quad T_n=2^n+\frac{n(n+1)}{t}.
\]

Direct calculation gives R_2=T_2 and R_3=T_3. Set q_n=(2t+2+n)/(t+n). Then R_{n+1}=q_n R_n and

\[
T_{n+1}-q_n T_n
=\frac{(n-2)(2^n-n-1)}{t+n}>0
\quad(n\ge3).
\]

Induction gives R_n<T_n for every n>=4 and integer b>=2, hence W01<0. For n<=3 the invariant skew zero-sum space has dimension zero, hence W=0. This establishes the irreversibility threshold universally for this carry model. It is stronger than a coefficient-sign certificate at a finite number of n. The induction identity and sign were independently checked on 14,161 (n,b) combinations. The original polynomial proof certificate was also extended to n=120.

### 4.3 Why the agent sees different results

At n=4, b=36:

\[
W=-7770\begin{pmatrix}
0&1&-1&0\\
-1&0&0&1\\
1&0&0&-1\\
0&-1&1&0
\end{pmatrix}, \qquad 7770=210\cdot37.
\]

| Coefficient ring | Rank | Denominator n! b^n invertible? |
|---|---:|---|
| Q | 2 | Yes |
| F11 | 2 | Yes |
| F13 | 2 | Yes |
| F37 | 0 | Yes |
| F1000003 | 2 | Yes |

For prime p>n and base p-1, the normalized Holte carry transition reduces to J in Fp. As P_a P_b=P_ab, the two half-anchor factors 2 and (p-1)/2 compose to J in either order. The computation verified all 146 eligible n at p=5,7,13,23,37,73. The base-36/37 reflection is therefore an exact ring-specific effect. A zero circulation in the field doesn't imply zero circulation over Q.

## 5. Complete f3 collision classification

This is the largest new extension of the end report. It establishes an exact finite exception locus across characteristics, rather than increasing the sample bound alone.

Let z be a primitive 37th root, and define

\[
\alpha=\sum_{n=0}^{36}\frac{z^{n^2}}{\prod_{k=1}^{n}(1+z^k)^2}.
\]

The product over a complete block of 37 is 2. Direct evaluation of the convergent series at the root sums geometric blocks of ratio 1/4, so f3(z)=4\alpha/3. This establishes the exact root value, without assuming that every radial-limit interchange is automatic.

### 5.1 Integral compiler

In the cyclotomic integer ring, the inverse of 1+z^k for 1<=k<=36 is

\[
(1+z^k)^{-1}=\sum_{j=0}^{18}z^{2jk}.
\]

The proof multiplies by 1+z^k to produce the length-38 geometric sum, which is 1. Consequently alpha is an algebraic integer. Its exact integer vector of length 36 is in `spectra.json`. The 36 conjugates alpha(z^j), j=1..36, were constructed and verified distinct using integer coefficient arithmetic. This proves the evaluation has degree 36 over Q, without a numerical tolerance.

### 5.2 Global collision certificate

Put

\[
N_j=\left|\operatorname{Res}_x
\left(\Phi_{37}(x),\alpha(x)-\alpha(x^j)\right)\right|,
\quad 2\le j\le36.
\]

All norms are nonzero. N_j=N_{j^{-1}}, so only 18 unique inverse-pair representatives are needed. Their product with the appropriate multiplicities is the absolute discriminant of the conjugate values; each prime other than 37 dividing one of these norms is exactly a characteristic where two conjugates coincide over the algebraic closure. For primes splitting the roots, this is a collision in the base field. The factor 4/3 does not affect distinctions except in characteristics 2 and 3.

All 18 norms were computed exactly, completely factored, and verified through recursive full-factor primality certificates. There are 181 certified primes including the recursive factors. Each witness verifies a^{p-1}=1 mod p and gcd(a^{(p-1)/q}-1,p)=1 for every prime q dividing p-1. Every factor-product identity and resultant is recomputed in the read-only verifier. The complete discriminant has 45 distinct prime factors including ramification prime 37, with exponent 35 at 37, 12 at 149, 4 at 223 and 2 at 135049.

The result identifies exactly 44 nondegenerate exceptional prime characteristics:

- **43** primes are 1 mod 37 and thus have primitive roots in their base field.
- **One** prime, 135,049, is -1 mod 37 and has primitive roots only in a quadratic extension of its base field.
- The remaining prime factor 37 is degenerate because primitive order-37 roots coalesce in characteristic 37. Characteristic 3 has no 4/3 normalizer; characteristic 2 degenerates under the scaling.
- No other characteristic can collapse two of these algebraic conjugates.

The largest split exception is 21,650,676,544,412,304,399,873,905,767. This is not the upper limit of a prime scan: it is a factor of the exact norm certificate. All exceptions, including this 29-digit prime, have certified primality.

### 5.3 Projection and recovery

| Prime | Coefficient field | Distinct values at level 1 | Distinct at level 2 |
|---:|---|---:|---:|
| 149 | F149 | 31 | 36 |
| 223 | F223 | 34 | 36 |
| 593 | F593 | 35 | 36 |
| 178933 | F178933 | 35 | 36 |
| 516521 | F516521 | 35 | 36 |
| 135049 | F(135049^2), quadratic extension | 35 | 36 |
| Other 38 split primes (full list in evidence) | Fp | 35 | 36 |

Across all 43 split primes, one has 31 distinct values, one has 34, and 41 have 35. The independent recurrence and exact integer polynomial agree for every root at each tested precision. In the nonsplit case use u²=7, with 7 a nonresidue at p=135049. A primitive 37th root is z=101767+86519u. Its lift has coordinates (1671468191,15845655787) modulo p². Direct extension arithmetic gives 35 distinct values at level one and 36 at level two.

Hensel lifting supplies a primitive root witness modulo p², uniquely above each field root. One extra precision level restores all 36 values in every exceptional characteristic. For p=149, the roots 129 and 127 have identical f3 reading 127 modulo 149, yet their lifted values are 16368 and 11153 modulo 22201. Projecting either value down returns 127.

This is an operational collision-handling rule for the spectral readout. The reader first checks the address of the root, then declares the coefficient characteristic. Outside the exact exception locus there is no collision. In the exceptional fields, request a lifted root witness and evaluate in the second-level coefficient ring, or preserve the ambiguous class if that witness is unavailable. This does not make p² into a primary lane. It is an explicitly typed diagnostic observation. The lift oracle uses exact integer quotients outside the primary datapath, while the polynomial evaluation itself uses only modular operations.

The 37-root result does not establish analogous global exception loci for all seventeen mock-theta functions. Those functions and their product companions need their own exact integral or localized coefficient objects.

## 6. Prime class is a separate observable

The quartic supplied by the end report is

\[
H=x^4-23578503968570400x^3+269499185406087942528x^2
 +490453856866850787293184x+571751321233328637579104256.
\]

Its factored discriminant is recorded in `cm.json`. Every odd prime factor is 3 mod 4; hence H is square-free at every split prime p=1 mod 4, a useful universal guard absent from the finite test alone.

The exact reader computes deg gcd(H,x^p-x) and deg gcd(H,x^{p^2}-x), using arithmetic in Fp[x]/(H). The three split types give (4,4), (0,4), (0,0). The class labels are respectively principal, order two, and order four (inverse elements have the same conjugacy class). This reader uses the supplied ring-class polynomial interpretation. Its correctness was independently checked against Gaussian two-square representations and the quartic character (-3)^((p-1)/4) mod p.

| Type | Count below 1,000,000 | Eta prime coefficient |
|---|---:|---:|
| Principal | 9,760 | +2 |
| Order two | 9,804 | -2 |
| Order four | 19,611 | 0 |
| Total split primes | 39,175 | |

All three readers agreed at all 39,175 primes. The local Euler factors built from the class phase then reproduced the direct Euler-pentagonal expansion of eta(12z)^2 at all 999,999 coefficient addresses n=1..999999. No sign lookup table was used.

A decisive example is the two prime witnesses 97 and 18,151,333,297. The difference is the entire three-register joint width. Both give (97,97,97) and have equal readings on all 40 fixed ports. Their class orders are 2 and 1, with coefficients -2 and +2. The separate prime-dependent reader distinguishes them. Neither a fixed 37-root spectral evaluation alone nor another finite stack of ordinary address residues can be assumed to resolve the class bit. Under the stated class-field obstruction, the extra observable must genuinely depend on the prime or its ideal/Frobenius data.

## 7. Manuscript program diagnostics

The report's numerical anomalies become repair and fault-localization operations when treated as program evidence. Existing source readings are retained, and no proposed repair is silently substituted.

### 7.1 69-step seam

The stored interval stream has 54 intervals of 177, 6 of 178, 9 of 148: 11,958. An exact target of 11,960 with the same length and fixed number of 148 intervals forces 52,8,9. There are binom(54,2)=1,431 possible pairs of positions to change from 177 to 178.

The total identifies the number of corrections but not their station positions. A trusted intermediate prefix read solves that problem. The discrepancy is always 0,1,2; it can therefore be read modulo 3 without wrap ambiguity. Recursively bisect the candidate positions and query the prefix at the midpoint. If a subinterval contains zero changes skip it; if every candidate is changed, recover it without more queries.

Every one of the 1,431 hypothetical fault pairs was exhaustively injected and located. With the known endpoints excluded, the worst case needs 11 interior prefix queries. The count and locations of the actual original manuscript corrections are not verified by the test; the diagnostic requires trustworthy prefix observations.

### 7.2 Page 62 six-place operand

The supplied six-place tuple (4,6,7,12,4,10) is 12,438,810. The readout shift needed to align the end day sign and month coordinate is 4,160 mod 18,980, equal to 16*260. It is 145 mod 365 and zero mod 260. This is an actual coupled address displacement, not a change of label only.

Enumeration of every canonical one- and two-digit change gives zero one-digit repairs and exactly three two-digit repairs:

| Original tuple | Candidate tuple | Signed delta |
|---|---|---:|
| 4,6,7,12,4,10 | 0,8,7,12,4,10 | -11,232,000 |
| 4,6,7,12,4,10 | 7,6,7,12,7,10 | +8,640,060 |
| 4,6,7,12,4,10 | 4,6,13,9,4,10 | +42,120 |

The end report's numerical delta 42,120 is correct, but its prose example of tun 12 to 13 and winal 4 to 9 would only give 460 with these weights. The exhaustive repair above corrects that mismatch. No unique repair is selected without source registration. The existing atlas already stores the two paths with matching visible 260/780 labels and divergent 4680-based winding; preserving the underlying event and coordinate is necessary.

## 8. Prime ladder and census additions

The independent sieve reproduced ordinary prime cells and twin/cousin counts to 100,000,000.

| Address cohort | Count |
|---|---:|
| Ordinary p>37 through 10 million | 664,567 |
| Twin lower member p>3 through 10 million | 58,979 |
| Populated ordinary cells mod 1,332 | 432 |
| Cell minimum / maximum | 1,490 / 1,595 |
| Twin K classes; singleton-root K=36 | 18; 1,679 |
| Other twin K class min/max | 3,292 / 3,464 |
| (10 million, 100 million] ordinary primes | 5,096,876 |
| Same interval twin starts | 381,332 |
| Same interval cousin starts | 381,636 |

The K cohort includes p=5,11,17,29, whereas the ordinary prime cell cohort excludes all p<=37. Separating those cohorts is necessary to reproduce the reported min/max exactly. The lower-member convention includes a possible upper partner beyond the block endpoint. Counts do not establish an asymptotic density or statistical independence.

The full Fermat-quotient scan tests 15 distinct Safe Basis pairs for every prime p>13 through one million: 1,177,380 comparisons, 26 equal-quotient pairs. Of those, exactly six involve **both bases primitive modulo p**: 19:(3,13), 37:(2,13), 47:(11,13), 593:(5,7), 3607:(5,13), 14797:(5,11). Thus the report's collision list is the primitive-root restricted list, not the unrestricted quotient collision list. No additional both-primitive pair appears between 100,000 and 1,000,000. This distinction gives the readout an explicit order filter.

For Phi6(a)=a²-a+1, the exact nontrivial root criterion was checked constructively for all 78,498 primes up to a million (39,231 eligible p>3 congruent to 1 mod 6; 78,462 roots verified). Necessity is elementary: a root has order 6, since multiplying by a+1 gives a³+1, and a=-1 can be a root only at p=3. Sufficiency follows by the existence of an element of order 6. The seed-67 orbit reproduces all four rungs. Among 4,784 eligible primes up to 100,000, it hits 85 and misses 4,699, with the latest observed first entry at prime 82,609, rung 483. The seed-67 orbit modulo 19 has preperiod 2 and cycle length 4. A4 is exactly 146333161267951906446613644307 (30 digits). At rung 3, A3 mod 1369=1147, divisible by 37 but not 37²; later residues modulo 37 are fixed at 1. The missing shell definition for the report's alternate twin witness remains open.

The composite inverse negative control confirms only four of the 29,464 units modulo 30,031 satisfy the naive exponentiation inverse: residues 1, 8143, 21888 and 30030. Extended Euclidean inversion is retained in read-plan compilation.

For the cylinder closure equation H(H+1)=c³+1, set y=2H+1 so y²=4c³+5. A complete exact bounded scan through c=100,000,000, using necessary modular square filters, is ten times the report's scan bound. Of 100 million c values, 1,803,778 survive the filters and are tested by exact integer square root. The only solutions in that bound are (H,c)=(1,1),(36,11). This is a bounded result; it does not independently prove integral-point completeness beyond the stated bound.

## 9. Test ledger

| Test | Verified scope |
|---|---:|
| Existing atlas forward/reverse | 129 programs, 3143 instructions, 2 widths |
| Orbit classification | 15,015 states |
| Reversible coordinate transport | 14,652 states |
| Transported addition | 1,774,224 pairs |
| Untwisted carry failures explained | 739,260 |
| Fixed ports | 220,040 comparisons |
| Minimal sister targets | 30,000 |
| Minimality refusal | 49,205 |
| Injected invalid readout refusals | 5,002 |
| Winding | 1,332,012 comparisons |
| Exact rational carry rank | 952 certificates |
| Polynomial sign | 119 dimensions |
| Universal induction regression | 14,161 cases |
| Anchor reflection | 146 |
| CM three-way reader | 39,175 primes |
| Eta local factor/convolution | 999,999 coefficients |
| Exact cyclotomic conjugates | 36 |
| Complete norm certificate | 18 norms, 181 certified primes |
| Exceptional spectral characteristics | 44, all separate at second precision |
| Eclipse localization | 1,431 injected pairs |
| Page 62 canonical repairs | all one- and two-digit alternatives |
| Bounded prime census | every prime through 100,000,000 |
| Quotient collision census | 1,177,380 pair comparisons |
| Phi6 root eligibility | all primes through 1,000,000 |
| Bounded closure | all c through 100,000,000 |

The table counts different tests with different semantics, not one aggregated performance metric. All intended assertions in the implemented battery passed; the deliberate negative controls were refused or matched their expected failure mode.

## 10. What is ready, and what remains source-bound

**Ready for architectural integration:** the exact compiled readout, scaled noncoprime winding, explicit reversible orbit mapping, carry law on transported coordinates, ring typing and rejection rules, class observable, exact 37-root spectral collision classifier, and two-channel error-localization algorithm.

**Designed choices to review:** the representative seeds for the finite orbit map, coordinate ordering j, event labels and certificate interface. The new orbit operation is transported from the cylinder, not derived as original addition in the base ring. The spectral lift is an auxiliary coefficient-ring diagnostic; no new primary basis is introduced. Prime inputs are explicit and the demonstration limits them to the deterministic primality-check range below 2^64; arbitrarily large inputs require separate certified primality witnesses.

**Still source-dependent:** this work does not authenticate the agent's claimed 137 individual arithmetic ledger rows, the 34 row originals, the historical manuscript readings, exact glyph registration or all 17 mock-theta functions and product companions. It does not verify the report's upstream Lean counts, PR state, visual entropy, 37-adic tower receipts, seventh-order pole constants, undocumented dispersion formula or missing shell conventions. No new facsimile evidence was fetched and no historical claim of a prime-class or mock-theta implementation by the manuscript's authors is established.

The important architectural direction is to attach every observation to its actual ring and computation event, and to extend precision or import a different observable only when that observation mathematically requires it. The system now has working mechanisms for both of those cases.
