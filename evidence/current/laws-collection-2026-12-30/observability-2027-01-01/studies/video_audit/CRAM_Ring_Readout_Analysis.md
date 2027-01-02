# CRAM | Readout audit of the recorded agent

## Evidence and scope

The source recording runs 135.83 seconds. I inspected timestamped visual frames throughout the recording and additional windows near the reported conflicts. The soundtrack was not analyzed. The recording shows the Qwen4-Max interface, short visible code fragments and its progress summaries. It does not provide the full executed programs, original test specification, event-bound CRAM receipts or the final report. The tests delivered here independently implement the mathematics associated with the visible claims. They do not certify identical source execution.

| Approximate elapsed time | Recorded behavior | Diagnosis or test |
|---|---|---|
| 0:00–0:12 | Coefficient comparison and plans for faster product arithmetic | Distinguish direct product expansion from local Euler factors and internal consistency. |
| 0:15–0:21 | Exact versus modular convolution and padding failures | The agent reports an indexing defect. An exact sum and its reduction can be compared only at the same coefficient address. |
| 0:25–0:53 | Two dimension formulas for carry currents, sign changes under complement, modular skew check, rank claim | Complement eigenspaces were interchanged. Coefficient field specialization can separately change rank. |
| 0:57–1:00 | Counts and quartic character across split primes | Distinguish rational-prime residue, Gaussian class and prime-dependent field. |
| 1:02–1:30 | Quartic polynomial, floating precision and coefficient array order | Numerical precision and polynomial representation both affect the check. A reversed coefficient list represents the reciprocal polynomial when the constant coefficient is nonzero. |
| 1:32–1:40 | A nonzero recursive coefficient at 9 versus a direct zero | The bad-prime local rule at 3 needs an explicit conductor branch. |
| 1:40–2:00 | Eta checks, radial limits, underflow and Cayley inversion | A finite-field zero, an exact zero and a value rounded to zero have separate meanings. |
| 2:05–2:12 | Modulus 77, induced versus primitive character values | Changing character modulus changes which Euler factors are included. |
| 2:12–2:15 | Ramanujan tau congruences | A finite test can reject specific formulas but cannot rule out all conceivable congruences. |

## 1. Complement coordinates

Let J reverse the n carry-state indices. Define the net current W by W_ij = pi_i P_ij − pi_j P_ji, where P is the ordinary Holte carry transition and pi is its stationary distribution. Multiplying by n! b^n yields the integer matrix used by the oracle. The Eulerian stationary distribution is symmetric and the transition obeys index reversal. Thus W^T = −W, W 1 = 0 and JWJ = W.

Work over a field of characteristic different from two with the zero-sum condition interpreted as a linear condition. For rational coefficients (or an odd field with the same dimension counts), the zero-sum representation splits into J-even dimension a = ceil(n/2) − 1 and J-odd dimension b = floor(n/2). Via skew matrices as alternating two-tensors, the complement-even dimension is binom(a,2) + binom(b,2) = floor((n−2)^2/4). The odd dimension is ab = floor((n−1)^2/4). One can use the kernel of the sum functional even when the all-ones vector has zero norm in the coefficient field. Its J decomposition still has these dimensions.

At n=3, the invariant space has dimension zero and the anti-invariant space has dimension one. The explicit oriented triangle

    0  1 -1
   -1  0  1
    1 -1  0

satisfies zero row sums and JWJ = −W. It is the anti-invariant witness. Over characteristic two the two signs coincide. If a tester reduces this very triangle modulo 2 it also appears complement-invariant. Preserve the orientation label before reduction if it is needed later.

I verified the two dimension formulas by independent constraint-matrix elimination for n=2 through 16. For 192 carry matrices (n=2 through 25, eight bases 2,3,5,7,11,13,36,37) the exact realized rank was n−2 for even n, n−1 for n = 1 mod 4, and n−3 for n = 3 mod 4. This is an observed rank pattern for the tested ordinary net-current operator, not a universal rank theorem. Its rational rank is always even by skew-symmetry. The video statement around 0:53 about rank n−3 needs the operator and n range specified.

## 2. Exact ring-dependent rank loss at 36|37

For n=4 the ordinary base-b integer current is binom(b+1,3) times

    0 -1  1  0
    1  0  0 -1
   -1  0  0  1
    0  1 -1  0

At b=36 the coefficient is 7,770 = 210 × 37. Hence the integer current is nonzero and has rank 2. In the field F37 the entire current reduces to zero. The normalization denominator 4! × 36^4 is a unit modulo 37, so the normalized rational current also vanishes there. In F11, F13 and F1000003 the rank is 2. In F5 and F7 it is zero even though the normalization denominator is a unit. This is actual loss of information under projection. For n=5 base 2, the cleared current also vanishes modulo 2 and 3, but the normalization denominator is a nonunit; the normalized rational current itself cannot be reduced there by ordinary field inversion.

These examples reproduce the user's proposed mechanism with explicitly named rings. They do not establish that the recorded agent used 36 as its carry base during the conflicting F5 check.

### A constructive anchor identity

For Holte's n-addend carry matrix P_b and prime p > n, reduce the rational entries into Fp when p does not divide b. The integer count formula uses binomial polynomials of degree n. Their denominators are units since n < p. Therefore the count polynomial at b = p−1 is its value at b = −1. For i+j < n−1 the entries vanish. On i+j = n−1 the normalized entry is one. Complement symmetry gives the other half. Hence P_(p−1) = J in Fp.

The carry matrices satisfy P_a P_b = P_(ab), because two independent consecutive digit columns in bases a and b are equivalent to a digit in the product base. Thus for p = 2m+1 with p > n,

    P_2 P_m = P_m P_2 = J (mod p).

This is a matrix-level connection to the same anchors 6|13, 11|23 and 36|73 used by StarLift. The identity was tested in both orders for 146 pairs (p,n), with p=5,7,13,23,37,73 and n=2 through p−1, together with P_(p−1)=J and zero current at that base. Unlike a vanishing net-current projection, the transition matrix still carries the complement permutation. A useful readout returns the transition action and net current separately. Do not infer the full integer current from its zero image.

## 3. Prime-dependent field reader

For q product f(z)=eta(12z)^2 = q product_(k>=1)(1−q^(12k))^2, define the local coefficient reader at an odd split prime p:

    z = (−3)^((p−1)/4) mod p.

For p = 1 mod 12, z=+1 gives coefficient +2 and z=−1 gives coefficient −2. For p = 5 mod 12, z has order four and the first coefficient is zero. The local determinant is +1 for split primes and −1 for inert primes away from 2 and 3. At primes 2 and 3 all positive-power coefficients vanish for this series.

Quartic reciprocity explains the class read. Choose a primary Gaussian prime pi = a+bi, with a odd and b even. The inert prime −3 is primary and has norm 9. Its reciprocity sign is +1 because (9−1)/4=2. The quartic character of −3 modulo pi equals the quartic character of pi modulo −3, namely pi^2 in F9. If b is zero modulo 3 the value is +1. If a is zero modulo 3 it is −1. With neither zero the value is ±i. Upon reduction into Fp through the Gaussian ideal these are exactly the three conjugacy classes above. The two order-four orientations are not separated by the order alone.

I enumerated all odd-even two-square representations of primes below one million and checked the exponentiation against them. The independent sparse convolution of Euler pentagonal terms verified every coefficient from 1 through 999,999 against the multiplicative reader. Match counts by split class were 9,760, 9,804, 19,611.

The two prime collision witnesses strengthen the architecture result. The prime 97 has odd/even representation 9,4, and the prime 18,151,333,297 has representation 129,721,36,384. They are congruent modulo all three configured registers 30,030, 13,432, 10,800 (joint width 18,151,333,200). The actual locally built atlas implementation confirmed equality at all 40 ports. Their class and eta coefficients are opposite. The prime-dependent ring Fp distinguishes them. A finite collection of fixed scalar residues cannot replace the class-sensitive reader. The example is verified by trial-division primality, exact sum of squares and modular exponentiation.

## 4. The conductor case at 77

For real characters induced from the quadratic characters modulo 7 and 11 to modulus 77, the missing Euler factors at 11 and 7 are respectively 10/11 and 8/7. The primitive product character has conductor 77. I computed certified intervals for the unscaled L(1,chi) values using 1,000 full periods and bounded the omitted tail by 1/1,000 via Abel summation. See the results JSON where bounds are integer numerators with scale 10^12. The approximate intervals are

| Character | L(1) interval |
|---|---|
| Primitive 7 | 1.186–1.189 |
| Primitive 11 | 0.946–0.949 |
| Induced from 7 to 77 | 1.078–1.081 |
| Induced from 11 to 77 | 1.081–1.084 |
| Primitive 77 | 0.496–0.499 |

A claim of 4.58 as a lower bound for these particular unscaled three L-values at modulus 77 fails. The video does not display enough of the source statement to identify its scaling, character or quantity with certainty.

## 5. Readout protocol for CRAM

A readout should identify the state/event and the observable independently. The following metadata is recommended for an operator receipt.

- State ID, source origin and instruction sequence position.
- Address modulus and coefficient ring or field as distinct fields.
- Observable, e.g. transition probability, cleared current, normalized current, rank, winding, Gaussian class or eta coefficient.
- Orientation and complement action where applicable.
- Normalization, denominator invertibility, relevant conductor and local factor branch.
- Projection or lift information, including a declared resolution limit.

If two reads share a compatible source and one is a defined reduction of the other, compare them by that reduction. For rank, compare ranks only with the coefficient field explicitly fixed. A lower modular rank is a permissible projected result. If a normalization denominator is a nonunit, refuse that normalized read and return the integer numerator separately. If a field depends on the prime input, record the actual input or its trusted class witness. Do not infer it from fixed-ring snapshots.

The checks here are independent computational witnesses. The recorded summaries alone cannot demonstrate which CRAM ring the agent actually accessed, and the full code and event metadata would be necessary to make that attribution.

## Reproduce

Run CRAM_Ring_Readout_Audit.py with Python 3.10 or later and assertions enabled. It uses the standard library and writes CRAM_Ring_Readout_Results.json. Arithmetic involving integer quotients and modular inverses is an independent verification oracle, outside the CRAM runtime. The separate local atlas verification compared all 40 readouts using State.literal and State.read.

References for mathematical conventions

- [Diaconis and Fulman, Carries, Shuffling, and an Amazing Matrix](https://sites.math.washington.edu/~billey/classes/561.fall.2021/past.articles/diaconis.fulman.pdf), Holte transition and Eulerian stationary distribution.
- [Dummit, Quadratic Integer Rings, quartic reciprocity](https://dummit.cos.northeastern.edu/teaching_sp21_4527/numthy_8_quadratic_integer_rings_v2.02.pdf#page=42).
