# CRAM composite-layer extension — exact verification
January 1, 2027

## Scope and status

Constructive extension of the supplied prime registration and mock-theta inverse report. Four-ring address lattice L=lcm(260,365,584,11960)=873080; unit cells phi(L)=304128. L=8*5*13*23*73. Missing Safe Basis factors 3,7,11 give U=231 and P=L*U=201681480. M=30030 is unchanged. P is a composite observation ring, not a new primary Safe Basis. All decision tests use integers or exact rational arithmetic. The plot uses floating point only for display. This is an independently implemented software audit, not an authenticated CRAM hardware/event replay, a change to the upstream repository, or an archaeological claim.

## 1. Composite factor crossings

Write n=r+LK, 0<=r<L. For every prime power q^e, a crossing is defined by r+LK=0 mod q^e, with shared factors handled by phase lock. The ordinary prime mask is the e=1 layer; the higher layers distinguish repeated factors. Let Omega(n)=sum over q^e of the crossing indicator, and omega(n)=sum over q of the e=1 indicator. For positive n>1: Omega=1 iff prime, Omega>=2 iff composite, and Omega-omega is excess multiplicity. Squarefree iff Omega=omega. The bounded software implementation enumerates all relevant q^e; it is not a claim of sublinear factorization.

Independent linear smallest-factor enumeration verified both counts for n=1..10,000,000. 665,134 prime-power layer types, 37,861,249 marked crossings, zero mismatches. The six local operator log components checked 3,483,392 unit factor products. Independently enumerated unordered prime pairs (including squares) gave 1,904,324 semiprimes. 1,295,915 semiprimes and 2,818,818 composites are torus units. All 304,128 unit cells contain composites; 303,018 contain semiprimes. 3,920,709 numbers are non-squarefree. The population table in composite_population.csv gives exact counts through Omega=23. Prime and composite occupancy of the same finite cell is expected: the extra observation is depth, not mere address.

## 2. Composite winding recurrence and registration

The prior 1..300 million packed prime bitmap was reused. A fresh, independent segmented line sieve and phase-line sieve agree on all 300,000,000 addresses in 300,000,001..600,000,000. The 686 included complete sheets have indices 0..342 and 344..686; sheet 343 crosses the original partition and is excluded. The pooled holdout windows A=115..342 and B=344..686 exclude cross-window pairs. The full analysis includes valid pairs spanning those boundaries. Pure q=199 overlaps: 29 pairs in A, 144 in B, 486 in the full set. Full lag 398: 289 overlaps; lag 597: 90.

For each stage cutoff c, define S_k as the remaining torus unit cells after the registered prime lines through c (excluding factors of L); retain the small prime itself. Let m_k be the actual count of primes in sheet k, and M_k=|S_k|. Conditional expected same-cell overlap of independently placed m_k and m_{k+d} in these allowed sets is
E(d)=sum_k |S_k intersection S_{k+d}|*m_k*m_{k+d}/(M_k*M_{k+d}).
The observed intersection is O(d); R(d)=O(d)/E(d). All terms and decisions are exact fractions. This is a conditional reference model, not an assertion of independence of the actual primes.

For unregistered q not dividing L, the same cell excludes one residue of q when q divides d, otherwise two. Relative local factor T_q(d)=(q-1)/(q-2) for q|d, otherwise 1. T(d)=product of these factors. Thus T(d) uses only the radical of d, not its exponents, and obeys T(ab)T(gcd(a,b))=T(a)T(b). For an unregistered q not dividing m, the detour score D_q(m)=(q-2)(R(mq)/R(m)-1) should be near 1; for a registered q, near 0. Threshold 1/2 classified with exact cross-multiplication. The median of R(1),R(2),R(4),...,R(128) supplies a baseline b; pure-prime test uses (q-2)(R(q)/b-1). Prediction for composite d uses solely the pure-prime labels and baseline, no fitted composite amplitudes.

286 distinct lags through 600; 4116 exact expectation rows; six stages 0,11,97,127,199,257. Each stage: 45 pure prime labels, 153 pooled composite predictions, 239 full composite predictions, 356 radical closure pairs, 8 prime-square ratios, 138 composite detours, 45 median detour labels. Across stages: 270/270 pure labels, 828/828 individual composite detours and 270/270 composite median labels. Pooled composite prediction relative RMS 0.044198–0.045164%; full 0.035225–0.035866%; radical closure 0.055183–0.057778%. Prime-square ratio RMS 0.059303–0.061043%. RMS is displayed by integer scaling and integer square root, not used to classify. q=199 after stage97 has pooled pure score 1.00658755; full pure 0.94213653; composite detours 398 and 597 score 0.83888735 and 1.07223342. At stage199 these become 0.01925133, -0.05211591, -0.16823650, 0.07382961. The binary terms file permits exact re-evaluation. Multiple routes share the same data, so not independent statistical experiments. Finite local factor model alone gives tail product 41..97 excluding73 = 0.996412022818, 101..1999 = 0.998220756902; not a universal prime distribution or noise theorem.

## 3. Composite cyclotomic inverse

For odd order d, use the true cyclotomic polynomial Phi_d, not the prime-only all-ones polynomial. Write the normalized, unscaled lap channels
A(z)=sum_(n=0..d-1) z^(n^2)/prod_(j=1..n)(1+z^j)^2,
B(z)=sum_(n=0..d-1) z^(n^2)/prod_(j=1..n)(1+z^j),
C(z)=sum_(n=0..d-1) z^(n^2+n)/prod_(j=1..n)(1+z^j).
These are finite formal lap sums under the supplied normalization, not assertions about arbitrary radial limits at roots of unity. In the original normalization the scaled channels are 4A,2B,2C. At odd order, full-lap product is 2; the polynomial forms are built with the complementary product and cancellation of common integer factors before modular projection. Exact direct descending polynomial construction is checked independently. The unscaled forms have integer coefficient representatives modulo Phi_d. This is essential for even coefficient rings: multiplying by 2 or 4 is not injective there.

132 split-field tests (44 odd composite orders, first three split primes each), 9,414 primitive-root evaluations. 516 independently computed scalar lap values for d=45,55,65,77, 1,548 polynomial GCD checks using one, two and three channels. Pair collisions were found in three fields; none among the tested triples. For a field, gcd(Phi_d,A-a,B-b,C-c) has degree 1 for a unique result; degree other than 1 refuses the read. Over a composite coefficient ring, naive field gcd can encounter nonunits; use the polynomial-certificate method below.

For fixed P, use the 8 pairwise-coprime coefficient components 8,3,5,7,11,13,23,73 in an offline compiler. Breadth-first generation of monomials in A,B produces a full-dimensional basis mod each prime; a unit-pivot matrix solve lifts coefficients to the prime-power component, including 8. Compile a single polynomial H_d(A,B) with static orthogonal projection idempotents mod P. Independently verify by convolution that H_d(A(x),B(x))=x modulo BOTH Phi_d(x) and P. This is an exact polynomial certificate for any P-algebra specialization with Phi_d(z)=0, not just scalar samples, and covers ramified lanes. Runtime evaluates only additions and multiplications mod P; no runtime Garner, mixed-radix cascade, division, or inverse. Offline unit inverses use Euclidean inversion, and matrix arithmetic is bounded exact int64 (bound asserted).

28 orders certified, 224 lane checks: 21 composites (9,15,21,25,27,33,35,39,45,49,55,65,77,91,105,121,143,169,231,299,365) and 7 prime building blocks (3,5,7,11,13,23,73). Examples of polynomial dimension and terms: d45 24/36; d55 40/41; d65 48/51; d77 60/60; d231 120/179; d365 288/289. Certificates in root_certificates.json are directly evaluable. These are particular fixed ring/order results, not proof of global pair or triple injectivity.

## 4. Explicit alias witnesses and composite coefficient depth

Order 231, coefficient primes 463 and 2311, modulus 1069993:
root 331497 -> (367510,194736,20703)
root 139684 -> (367510,194736,85411).
Both roots have the same first two channels; third resolves them. Pair monomial rank 119/120 over F_463, triple 120/120. This is a constructive failure of two-channel observability and a recovery with the third. Analogous cases: order169, field2029, pair155/156, triple156; order299 field599, pair263/264, triple264. Full triple polynomial identities verified for the composite products and their deeper coefficient moduli p^2*p' (2787101357,495406759,858610793), 540 scalar depth-root checks. In all three cases the actual collision is preserved under the composite coefficient modulus, not merely hypothesized.

If d=product of coprime prime powers d_i and z_i=z^(d/d_i), then e_i is the inverse of d/d_i modulo d_i; z=product z_i^e_i (exponent sum 1 modulo d). Verified polynomially for 15 composite orders: 15,21,33,35,39,45,55,65,77,91,105,143,231,299,365. For example d45=9*5, z9=z^5,z5=z^9; z=z9^2*z5^4. This provides a factor-composed root reader if its component lap channels are observable separately. It does not imply that the component observations can be derived from a global pair which has an alias.

## 5. Composite sisters and winding depth

For a sister modulus c, g=gcd(L,c), h=c/g. Reading s requires s=r mod g. A valid read returns k=( (s-r)/g )*(L/g)^(-1) mod h; equivalently reduce the difference modulo c first. At runtime the implemented compiled map g*j -> j handles the exact quotient through a lookup, then multiply by the precomputed unit inverse. Joint resolution L*h=lcm(L,c). Independent coprime component widths give h=lcm(h_i); general sister sets also combine by LCM, not blindly by product. The reader rejects incorrect phase locks and invalid types/ranges. A finite lookup has a memory cost; this is not a universal constant-cost arbitrary-width claim.

29 sisters tested: 30,654 valid local/signed checks, 81,513 phase-lock refusals, 7,100 prime-power component projection checks, 999 local multiplication image checks. Examples c:g:h = 45:5:9, 55:5:11, 65:65:1, 77:1:77, 121:1:121, 231:1:231, 365:365:1, 1332:4:333, 30030:130:231. A multiplication by a in Z/LZ is bijective iff gcd(a,L)=1, kernel size g, image L/g. 231 is invertible on L, but multiplication has kernel size231 on the full P. This is a ring-sensitive operation with an exact diagnostic, not contradiction. Source 97 and source 201681577 alias on L and 231. Adding sister 693=3^2*7*11 yields 97 vs559: repeated-factor depth separates the otherwise identical pair. This is an additional observation, not information contained in the original finite stack.

## 6. Original harness audit and boundaries

Original extracted harness passed gates 1–3; failed mutant 3 in gate4. Its wrong-slope mutant selected first 500 primes, all on sheet K=0, where correct and incorrect slopes coincide; no counterexample could be observed. Repaired harness changes only the mutant selector to primes p>=L; all four gates and all four mutant refusals pass. Original and repaired sources and logs included. This is a test-coverage repair, not silent relaxation of the acceptance criterion.

Core result: the composite extension has three separate observables: distinct factor support, prime-power depth, and root/class-sensitive phase. A finite residue stack does not uniquely determine primality or the nonabelian ring-class sign for unbounded sources. Observables can separate alias fibers when independently supplied. The recurrence result is an exact local model plus a bounded empirical comparison, not proof of mathematical randomness disappearing. The actual root certificates are algebraic identities on the stated rings and orders. Ancient historical intent remains outside the software verification. No repository was modified and no hardware/event authentication is claimed.

## Reproduction

From this directory, Python 3 with NumPy (and matplotlib only for chart), C++17 compiler, little-endian machine. First regenerate the previous 300m bitmap in the adjacent atom_layers_next directory via extend.cpp. On a machine with sufficient RAM and CPU:

    python supplied_prime_harness_repaired.py
    python root_composites.py
    python composite_field_witness.py
    python winding_composites.py
    g++ -O3 -std=c++17 replicate_bitmap.cpp -o replicate_bitmap
    ./replicate_bitmap
    g++ -O3 -std=c++17 -mpopcnt exact_lags.cpp -o exact_lags
    ./exact_lags
    python lag_diagnostic.py
    g++ -O3 -std=c++17 composite_depth.cpp -o composite_depth
    ./composite_depth
    python visualize.py

The original supplied_prime_harness.py intentionally reproduces the coverage failure described above. The public copy provides source and selected certificates. Rebuild binary inputs and large tables as directed in the top-level reproduction notes.
