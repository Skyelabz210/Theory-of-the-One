# The Watson root at −1 in characteristics 2 and 3

This note continues the [exact classification for primes p > 3](2026-11-22-cram-even-roots.md#exact-classification-in-prime-characteristic). It uses the same unreduced integer difference \(\Delta_k=W-(D-1)B\) from [`FORWatsonCongruence.lean`](../../adapters/MockThetaAnalytic/FORWatsonCongruence.lean). For \(p>3\), Lean proves that the multiplicity is 2 when \(k\) is odd and \(p\mid k+1\), and \(p^{v_p(k)}\) otherwise. That formula is false at \(p=2\) and at \(p=3\). This note records the characteristic-3 classification, now proved for every positive \(k\), and the characteristic-2 classification, now proved for odd and for even \(k\).

## Results and their scope

| Case | Multiplicity of −1 | Status |
|---|---|---|
| \(p=2\), \(k\) odd | \(2\); moreover \((X^k+1)^2\mid\Delta_k\) | **Lean, every odd k.** [`FORWatsonCharTwo.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharTwo.lean) |
| \(p=2\), \(k\) even | \(2^{v_2(k)+1}\) | **Lean, every even k (27 December 2026).** `watson_rootMultiplicity_char_two` in [`FORWatsonCharTwoExact.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharTwoExact.lean) gives the exact multiplicity. The lower bound and the divisibility \((X^k+1)^2\mid\Delta_k\) are in [`FORWatsonCharTwoEven.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharTwoEven.lean). Also executed: full-degree \(\mathbb F_2\) division gives multiplicity \(2^{v_2(k)+1}\) for every \(k\le256\) (earlier replay) and every \(k\le200\) (new replay). Truncated Taylor arithmetic agrees for every \(k\le600\) with expected multiplicity at most 130. |
| \(p=3\), \(k\) even | \(3^{v_3(k)}\) | **Lean.** The existing `watson_rootMultiplicity_at_neg_one_of_even` requires only an odd prime. |
| \(p=3\), \(k\) odd, \(3\mid k\) | \(3^{v_3(k)}\) | **Lean.** The existing `watson_rootMultiplicity_odd_prime` applies at \(p=3\). |
| \(p=3\), \(k\) odd, \(k\equiv1\pmod3\) | \(1\) | **Lean.** `watson_rootMultiplicity_one_of_nonzero_slope`: \(2k(k+1)\equiv1\). |
| \(p=3\), \(k\) odd, \(k\equiv2\pmod3\) | \(4\) if \(k\equiv17\pmod{18}\), otherwise \(3\) | **Lean, every such k.** `watson_rootMultiplicity_char_three_exceptional` in [`FORWatsonCharThree.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharThree.lean). Also executed for every such \(k\le600\). |

`watson_rootMultiplicity_char_two` combines the two characteristic-2 rows into one statement for every positive \(k\), and `watson_rootMultiplicity_char_three` does the same for the five characteristic-3 rows. The executed rows come from an independent exact replay. [Replay program](../../tools/check_watson_exceptional_characteristics.py) · [Receipt](../../evidence/current/quantum-radial/watson-exceptional-characteristics.json)

## Characteristic 2 at odd half-periods

For odd \(k\) the boundary term is \(-(D-1)(-2U_k)\), which vanishes over \(\mathbb F_2\). The difference is therefore the cleared numerator
\[
\Delta_k\equiv\sum_{n<k}(-X)^{n^2}\prod_{j=n}^{k-1}\bigl(1+X^{2j+2}\bigr)\pmod 2.
\]
Each summand contains the last factor \(1+X^{2k}=(X^k+1)^2\) in characteristic 2. Removing it leaves
\[
R_k=\sum_{n<k}(-X)^{n^2}\prod_{j=n}^{k-2}\bigl(1+X^{2j+2}\bigr).
\]
At \(X=-1=1\), every summand with \(n<k-1\) contains the factor \(1+1=0\), so \(R_k(-1)=1\). Write \(X^k+1=(X+1)T\). Differentiating at −1 gives \(T(-1)=k=1\) in \(\mathbb F_2\). Hence \(\Delta_k=(X+1)^2\,T^2R_k\) with a cofactor that is nonzero at −1, and the multiplicity is exactly 2. Lean proves `watson_char_two_factor`, `watson_char_two_sq_dvd`, `watsonCharTwoCofactor_eval` and `watson_rootMultiplicity_char_two_of_odd`. Their axioms are `propext`, `Classical.choice` and `Quot.sound`.

For even \(k\) the boundary term \((D-1)(1+U_k)\) survives modulo 2. The exact replay finds \((X^k+1)^2\mid\Delta_k\) over \(\mathbb F_2\) with cofactor 1 at \(X=1\) for every \(k\le256\). This uses bitset arithmetic at full degree, which also covers \(k=128\) and \(k=256\), above the Taylor cap. Since \(X^k+1=(X^h+1)^{2^{v}}\) with \(h\) odd, this divisibility would imply the multiplicity \(2^{v_2(k)+1}\) for all \(k\). It is currently a conjecture for even \(k\). Two simple routes fail. First, \(\Delta_m(X)^2=\Delta_m(X^2)\) does not divide \(\Delta_{2m}\) for \(2\le m\le8\), so a Frobenius recursion is not available in that form. Second, for \(k=2,4,6,8\) none of \(W\), \(D+1\) or \(1+U_k\) is divisible by \(X^k+1\) on its own. A proof must therefore use the cancellation among the three terms, as the integer Watson identity does at the roots of \(X^k+1\).

## Taylor coefficients at −1

Write \(a_j(k)=[Y^j]\Delta_k(Y-1)\). The exact replay confirms the following identities for every \(k\) in \([5,200]\):

| j | odd k | even k |
|---|---|---|
| 1 | \(2k(k+1)\) | \(2k\) |
| 2 | \(-k(k^3+2k^2+3k+5)\) | \(-k(2k^2-7k+9)\) |
| 3 | \(k(k^5+3k^4+6k^3+16k^2+41k+83)/3\) | \(k(6k^4-39k^3+152k^2-351k+358)/6\) |
| 4 | \(-k(k^7+4k^6+10k^5+34k^4+127k^3+430k^2+1236k+2718)/12\) | \(-k(2k^6-19k^5+125k^4-624k^3+2043k^2-3770k+3257)/6\) |

Lean proves the whole odd column, with the cubic from \(k=3\) and the quartic from \(k=5\). These are `watson_third_derivative_at_neg_one` and `watson_fourth_derivative_at_neg_one` in [`FORWatsonMultiplicity.lean`](../../adapters/MockThetaAnalytic/FORWatsonMultiplicity.lean). Both hold over any commutative ring, as \(\Delta_k'''(-1)=6a_3\) and \(\Delta_k''''(-1)=24a_4\). Lean also proves the even \(j=1\) row. The even rows \(j=2,3,4\) are executed only. At smaller \(k\) the receipt records the actual values. The coefficients were found by exact interpolation on \(k\in[7,89]\) and then checked independently over the stated range. They contain no \(2^k\) term. For the odd column the proof shows why. The cleared numerator contributes \(2^k(-18k(k+1)-216)\) at order 3 and \(2^k(18k^4+60k^3+450k^2+408k+7248)\) at order 4. The denominator satisfies \(2D'(-1)=-2^kk(k+1)\) and \(12D''(-1)=2^k\bigl(3k^2(k+1)^2+4(k-1)k(k+1)\bigr)\). The boundary term has \(U_k'''(-1)=108\) for \(k\ge3\) and \(U_k''''(-1)=-3624\) for \(k\ge5\). These contributions cancel exactly.

## The characteristic-3 exceptional class

Take odd \(k\equiv2\pmod3\) with \(k\ge5\). Then \(a_1=2k(k+1)\equiv0\), and \(a_2\equiv-(-1)(-1+2-3+5)=3\equiv0\pmod 3\). The integer \(3a_3=k\,P_3(k)\) depends only on \(k\bmod 9\), so \(a_3\bmod3\) does too. The replay computes \(a_3\equiv1,2,0\) for \(k\equiv2,5,8\pmod9\). When \(a_3\equiv0\), the integer \(12a_4=-k\,P_4(k)\) depends only on \(k\bmod36\). The odd classes with \(k\equiv8\pmod9\) are 17 and 35 modulo 36, and both give \(a_4\equiv1\pmod3\). Hence the odd cubic and quartic identities imply the exceptional row of the table for every \(k\ge5\).

Over \(\mathbb F_3\) the ordinary third and fourth derivatives vanish identically, so Lean works with the integer Taylor coefficients \(c_j\) of \(\Delta_k\) at −1. `factorial_mul_watsonTaylorCoeff` proves \(j!\,c_j=\Delta_k^{(j)}(-1)\) through Mathlib's Hasse derivatives. `watson_taylor_coeff_map` shows that reduction modulo \(p\) commutes with the Taylor expansion. The multiplicity over \(\mathbb F_3\) is the first \(j\) with \(3\nmid c_j\). The residues of \(3c_3\) modulo 9 and of \(12c_4\) modulo 36 are decided from \(k\bmod9\) and \(k\bmod36\).

## Controls

The replay records four failures of the \(p>3\) formula: \(p=3,k=5\) (generic formula 2, observed 3), \(p=3,k=17\) (generic formula 2, observed 4), \(p=2,k=1\) (generic formula 1, observed 2), and \(p=2,k=4\) (\(p^{v_p(k)}=4\), observed 8). The previous characteristic-3 control, multiplicity 3 at \(k=5\), is reproduced. The six cases whose expected multiplicity exceeds 130 are listed in the receipt as not executed.

## Even characteristic 2: reduction to one finite identity (21 December 2026)

Work over \(\mathbb F_2\) and write \(R_k=\mathbb F_2[X]/(X^{2k}+1)\). Since \(X^{2k}+1=(X^k+1)^2\), the claim \((X^k+1)^2\mid\Delta_k\) is the claim \(\Delta_k=0\) in \(R_k\). Put \(P_m=\prod_{j<m}(1+X^{2j+1})\) and \(S_n=\prod_{j=n}^{k-1}(1+X^{2j+1})\).

**Symmetry lemma (paper proof; Lean pending).** For even \(k\), \(X^{n^2}S_n=P_{k-n}\) in \(R_k\) for \(0\le n<k\). In \(R_k\), \(1+X^{2(k-1-i)+1}=1+X^{-(2i+1)}=X^{-(2i+1)}(1+X^{2i+1})\). Reindexing \(j=k-1-i\) and using \(\sum_{i<t}(2i+1)=t^2\) gives \(S_n=X^{-(k-n)^2}P_{k-n}\). Then \(X^{n^2}S_n=X^{2kn-k^2}P_{k-n}\), and \(X^{2k}=1\) with \(k\) even gives \(X^{k^2}=1\). Summing over \(n\) turns the cleared numerator into \(W=\sum_{m=1}^{k}P_m\) in \(R_k\).

Hence for even \(k\), \(\Delta_k=E_k\) in \(R_k\), with
\[
E_k=\sum_{m=1}^{k}P_m+(P_k+1)(1+U_k),\qquad U_k=\sum_{n<k}u_nX^{n+1},\quad u_n=\prod_{i=1}^{n}(1+X^{2i}).
\]
The remaining claim is \(E_k=0\) in \(R_k\). It involves no signs, no even-k branch and no \(c\) parameter.

**Executed.** [Replay program](../../tools/check_watson_char_two_even_reduction.py) · [Receipt](../../evidence/current/quantum-radial/watson-char-two-even-reduction.json). For every even \(k\le200\) the congruence \(\Delta_k\equiv E_k\) and \(\Delta_k\equiv0\) hold modulo \(X^{2k}+1\). Divisibility of \(E_k\) by \(X^{2k}+1\) also holds for every odd \(k\le200\), so the identity is not an artifact of parity. Dropping the \(+1\) in \(P_k+1\), or shifting the \(P\)-sum by one index, fails at every even \(k\) in 2..20. Truncating \(U\) at \(N\ge k\) terms gives the same class; at \(k=4,8,12\) fewer terms already suffice (\(N\ge3,4,9\)), because \(u_n\) vanishes in \(R_k\) once \(n\) is large enough.

**A closed form for \(U\) (paper proof; executed).** In \(R_k\), \(P_k^2=0\). Over \(\mathbb F_2\), \(P_k^2=\prod_{j<k}(1+X^{2(2j+1)})\). Write \(k=2^eh\) with \(h\) odd. Then \(X^{2k}+1=(X^h+1)^{2^{e+1}}\), and an irreducible factor \(\psi\) of \(X^h+1\) of order \(d\mid h\) appears once in each \(1+X^a\) with \(d\mid a\). Among odd \(a<2k\) there are \(k/d\) such \(a\), so \(v_\psi(P_k)=k/d\) and \(v_\psi(P_k^2)=2^{e+1}h/d\ge2^{e+1}\). Hence \((P_k+1)^2=1\) in \(R_k\), and \(P_k+1\) is its own inverse. Therefore
\[
E_k=0\iff U_k=1+(1+P_k)\sum_{m=1}^{k}P_m\quad\text{in }R_k .
\]
The executed tool checks both sides' equality for every \(k\le200\) and the mutation that drops the \(P_kS\) term fails at every \(k\) in 2..20. The target is now one explicit statement: the series \(U_k=\sum_{n<k}X^{n+1}\prod_{i\le n}(1+X^{2i})\) equals a polynomial in the odd-exponent products \(P_m\).

Negative results from this pass, stated once. The classes \(G_k=E_k/(X^{2k}+1)\) satisfy no recursion \(G_{k+1}=aG_k+b\) with \(a\in\{X^c,1+X^c,1+X^c+X^{2c}\}\) and light \(b\) for \(k\le13\). For \(k=2^e\) the \(t\)-adic valuations with \(t=1+X\) are \(v(P_m)=m\), \(v(P_k+1)=0\), \(v(S)=v(1+U)=1\), and \(v(u_nX^{n+1})=0,2,6,8,16,18,22,24,32,\dots\) (twice the running sum of \(2^{v_2(i)}\)), so the identity is not a leading-term matching; it needs the full expansions.

Tension, stated once: this does not yet prove \(E_k=0\). The integer proof gets its vanishing from `watsonFiniteBoundary_eq_boundaryValue` at a root of unity, which has no direct analogue in the non-reduced ring \(R_k\), where \(X^k+1\) is nonzero but nilpotent. The reduction moves the work to a sign-free identity and drops the exactness question (cofactor 1 at \(X=1\)), which stays with the replay to \(k\le256\).

**Superseded on 27 December 2026 (scoped).** The tension above concerned the root-of-unity route, which indeed has no analogue in \(R_k\); that remark stays true. The identity \(E_k=0\) is proved by a different route, the sign-free cyclic recursion below, whose start \(a_0=0\) removes the circularity. The exactness question (cofactor 1 at \(X=1\)) is proved as well, so the last sentence of the paragraph no longer describes the state of the work.

## Even characteristic 2: the identity and the exact multiplicity (26–27 December 2026)

Notation as above, and \(T_n=X^{n^2}S_n\), \(N=\sum_{n<k}T_n\), \(V_k=\sum_{m<k}P_m\), \(W=\sum_{m=1}^{k}P_m\), \(c=1+P_k\), \(M=X^{2k}+1\).

**Node 5b, paper proof (no assumption on the characteristic).** Let \(A\) be a commutative ring and \(x\in A\) with \(x^{2k}=1\). Put \(P_m=\prod_{j<m}(1+x^{2j+1})\), \(H(y)=\sum_{m<k}P_my^m\), \(z=x^2\).

1. *Exact relation.* Because \(P_m-P_{m-1}=x^{2m-1}P_{m-1}\), \((1-y)H(y)=1-P_ky^k+xy\,H(zy)\) in \(A[y]\).
2. *Cyclic system.* At \(y=z^j\), \(y^k=(x^{2k})^j=1\). With \(h_j=H(z^j)\) and \(c=1-P_k\): \((1-z^j)h_j=c+xz^jh_{j+1}\). Since \(z^k=1\), \(h_k=h_0=H(1)=V_k\).
3. *A recursion with a free start.* \(x\) is a unit, so \(h_{j+1}=a_jh_j+b_j\) with \(a_j=x^{-(2j+1)}(1-z^j)\) and \(b_j=-x^{-(2j+1)}c\). At \(j=0\), \(a_0=0\), so the system is not circular: \(h_1=b_0\).
4. *Unroll.* \(V_k=h_k=\sum_{i<k}b_i\prod_{j>i}a_j\).
5. *Reflect.* Put \(n=k-1-i\). Then \(\prod_{j=i+1}^{k-1}(1-z^j)=\prod_{l=1}^{n}(1-z^{-l})=x^{-n(n+1)}\prod_{l=1}^{n}(x^{2l}-1)\), the two sign factors \((-1)^n\) cancelling, and \(\sum_{j=i}^{k-1}(2j+1)=k^2-i^2=(n+1)(2k-n-1)\). The total power of \(x\) is \(-(n+1)(2k-1)\equiv n+1\pmod{2k}\). The \(i\)-th term is \((P_k-1)\,x^{n+1}\prod_{l=1}^{n}(x^{2l}-1)\).

Hence
\[
\sum_{m<k}P_m=(P_k-1)\sum_{n<k}x^{n+1}\prod_{l=1}^{n}(x^{2l}-1)\qquad\text{whenever }x^{2k}=1.\tag{\(\ast\)}
\]
In characteristic 2, \(x^{2l}-1=x^{2l}+1\), the right sum is \(U_k\) and \(P_k-1=c\). Also \(W=V_k+c\). So \(V_k=cU_k\), and \(E_k=W+c(1+U_k)=V_k+cU_k=0\) in \(R_k\). Lean: `watson_odd_prefix_sum_identity` (ring-generic) and `watson_E_eq_zero`. Node 5a is `watson_symmetry_lemma`: for even \(k\), \(x^{n^2}S_n=P_{k-n}\) whenever \(x^{2k}=1\). Together, \(\Delta_k=0\) in \(R_k\) for even \(k\) (`watson_even_difference_eq_E`), so \((X^k+1)^2\mid\Delta_k\) for every \(k\ge1\) (`watson_char_two_sq_dvd_all`), and for \(k=2^eh\) the root \(-1\) has multiplicity at least \(2^{e+1}\) (`watson_rootMultiplicity_char_two_ge`).

**Exactness.** Write \(\Delta_k=(N+W)+E_k\) with \(E_k=V_k+cU_k\) for even \(k\). Each part is divisible by \(M\) with an explicit quotient.

* \(N+W=MA\) with \(A(1)=1\). By the symmetry lemma \(M\mid T_n+P_{k-n}\); call the quotient \(a_n\). From \(X^{2n+1}T_n=(1+X^{2n+1})T_{n+1}\) and \(X^{2n+1}P_{k-n}=(X^{2n+1}+X^{2k})P_{k-n-1}\), cancelling \(M\) gives \(X^{2n+1}a_n+P_{k-n-1}=(1+X^{2n+1})a_{n+1}\). At \(X=1\) the right side vanishes and \(P_m(1)=0^m\), so \(a_n(1)=0^{k-n-1}\). Only \(n=k-1\) contributes, and \(A(1)=\sum_{n<k}a_n(1)=1\). Lean: `watson_symmetry_dvd`, `watson_symmetry_quotients`.
* \(V_k+cU_k=MB\) with \(B(1)=0\). Over \(\mathbb Z[X]\), \((\ast)\) holds modulo \(X^{2k}-1\) with \(U^-=\sum_{n<k}X^{n+1}\prod_{l\le n}(X^{2l}-1)\): \(F=\sum_{m<k}P_m-(P_k-1)U^-=(X^{2k}-1)B_{\mathbb Z}\). The factor \(X^{2k}-1\) vanishes at 1 with slope \(2k\), so \(F'(1)=2k\,B_{\mathbb Z}(1)\). The inputs are \(P_m(1)=2^m\), \(2P_m'(1)=m^22^m\), hence \(2\sum_{m<k}P_m'(1)=2^k(k^2-4k+6)-6\), and \(U^-(1)=1\), \((U^-)'(1)=3\) for \(k\ge2\). They give \(2F'(1)=-4k\,2^k\), so \(B_{\mathbb Z}(1)=-2^k\), which is even. Modulo 2, \(U^-\equiv U\), so \(B(1)=0\). Lean: `watson_prefix_sum_dvd_int`, `watson_int_quotient`, `watson_cyclic_quotient`.
* So \(\Delta_k=MC\) with \(C=A+B\) and \(C(1)=1\) (`watson_char_two_even_cofactor`). For \(k=2^eh\) with \(h\) odd, \(M=(X^h+1)^{2^{e+1}}\) by Frobenius, and \(X^h+1=(X+1)T\) with \(T(1)=h=1\). Then \(\Delta_k=(X+1)^{2^{e+1}}\,T^{2^{e+1}}C\), and the last two factors are a unit at 1. The multiplicity is exactly \(2^{e+1}\) (`watson_rootMultiplicity_char_two_factored`). Odd \(k\) is `watson_rootMultiplicity_char_two_of_odd`, and `watson_rootMultiplicity_char_two` states both for every \(k>0\) as \(2^{v_2(k)+1}\).

**Executed.** [Replay program](../../tools/check_watson_char_two_5b_identity.py) · [Receipt](../../evidence/current/quantum-radial/watson-char-two-5b-identity.json). Each step above passes for every \(k\le200\), and the integer form \((\ast)\) in \(\mathbb Z[x]/(x^{2k}-1)\) for every \(k\le60\). The exactness layer computes, from the definition and without the Lean proof, the multiplicity of the root \(-1\) of \(\Delta_k\) for every \(k\le200\); the exact quotients \(A,B,C\) with \(A(1)=1\), \(B(1)=0\), \(C(1)=1\), the \(a_n\) recursion and \(a_n(1)=[n=k-1]\) for every even \(k\le80\); and the exact integer quotient with \(B_{\mathbb Z}(1)=-2^k\) for \(2\le k\le30\). Controls that must be rejected, and are: multiplicity \(2^{v_2(k)}\) or \(2^{v_2(k)+2}\), the recursion with \(P_{k-n}\) in place of \(P_{k-n-1}\), the sum of the \(a_n\) without its last term (value 0 at 1), and the claims \(B_{\mathbb Z}(1)=-2^k+1\) and \(B_{\mathbb Z}(1)=-2\) at \(k=1\).

**Verified on the merged tree (27 December 2026).** [ran, `python3 verify_analytic.py` in `adapters/MockThetaAnalytic`, exit 0, wall 938.9 s: clean rebuild of the local modules, then the audit with `-DwarningAsError=true`] `PASS analytic audit: 2339 declarations in 74 modules` (the tree before this module: 2298 in 73); `MODULE FORWatsonCharTwoEven 45 47` and `MODULE FORWatsonCharTwoExact 39 41`. Each of the 84 theorems of those two modules depends on `Quot.sound` and `propext` only (30) or also on `Classical.choice` (54); no `sorryAx` appears anywhere in the log. [ran, `sh tools/verify_winding_engine.sh`, exit 0, wall 129.5 s] `Build completed successfully (1821 jobs)`, `"theorem_declarations": 498` and every `PASS` line through `PASS sister-schedule controls` (the earlier run, before main was merged in, counted 457). The committed `adapters/MockThetaAnalytic/verification.json` is replaced by the new receipt (94 source files hashed; the earlier receipt hashed 86 and lacked main's six top-level `Crank*.lean` files as well as the two modules of this work). [ran, `python3 tools/check_watson_exceptional_characteristics.py`, exit 0, 17.8 s] its output is byte-identical to the committed `watson-exceptional-characteristics.json`.

**Friction, stated once.** (1) The integer lift is stated for \(k\ge2\). At \(k=1\), \((U^-)'(1)=1\) and \(B_{\mathbb Z}(1)=-1\), not \(-2\). That is an off-by-one at the boundary of a correct argument; the even case never reaches \(k=1\), and odd \(k\) is the separate theorem. (2) The exactness module is specific to \(\mathbb F_2[X]\) and takes its value-at-1 facts from the integer lift, so it is the one place where characteristic 0 enters; the cyclic identity itself is ring-generic. (3) These theorems concern the polynomial `watsonCongruenceDifference` over \(\mathbb F_2\). They make no statement about the continuum.

## Remaining work as a test-driven dependency graph

Each node gives the check that completes it. A node depends on those listed before it. Nodes 1–4 were completed on 5 December 2026. Each closing check passed as a Lean example in the analytic audit: \(\Delta_3'''(-1)=6\cdot998\), \(\Delta_5''''(-1)=24\cdot(-95270)\), and over \(\mathbb F_3\) the multiplicities 3, 4, 4, 1 at \(k=5,17,35,7\).

1. **Done.** **Odd cubic coefficient in Lean.** Extend `oddLinearDifference_at_neg_one` to the third derivative. The summand of \(U_k\) at index \(n\) vanishes to order \(2\lceil n/2\rceil\) at −1, so only \(n\le2\) contributes at order 3. Prove \(\Delta_k'''(-1)=2k\,P_3(k)\) for odd \(k\ge3\). Check: the receipt values at \(k=3,5,7\).
2. **Done.** **Odd quartic coefficient in Lean.** Prove the same for the fourth derivative, where the summands with \(n\le4\) contribute, giving \(\Delta_k''''(-1)=-2k\,P_4(k)\) for odd \(k\ge5\). Check: the receipt values at \(k=5,7\).
3. **Done.** **Characteristic-3 exceptional theorem.** Use nodes 1–2 and the mod-9 and mod-36 residue tables to prove multiplicity 3 or 4 over \(\mathbb Z/3\). Regression: \(k=5,11\) give 3, and \(k=17,35\) give 4.
4. **Done.** **Unified p = 3 theorem.** Combine node 3 with the three existing theorems into one statement for every positive \(k\), as `watson_rootMultiplicity_at_neg_one` does for \(p>3\).
5. **Done.** **Even characteristic-2 divisibility.** Prove \((X^k+1)^2\mid\Delta_k\) over \(\mathbb F_2\) for even \(k\), or find the first counterexample. The full-degree replay now covers every \(k\le256\), including 64 and 128. The direct Frobenius relation between \(\Delta_{2k}\) and \(\Delta_k\) fails, as noted above. Remaining candidate: lift the integer root-of-unity proof to second order. That means proving \(Q_k\equiv0\) modulo \((2,X^k+1)\) for \(Q_k=\Delta_k/(X^k+1)\), or showing that each \(h\)-th root of unity over \(\overline{\mathbb F}_2\) is a root of \(\Delta_k\) of multiplicity \(2^{v_2(k)+1}\). Closed on 27 December 2026 by `watson_char_two_sq_dvd_all` in [`FORWatsonCharTwoEven.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharTwoEven.lean); neither candidate route above was needed.
5a. **Done.** **Symmetry lemma in Lean.** Prove \(X^{n^2}S_n=P_{k-n}\) in \(R_k\) for even \(k\), hence \(\Delta_k=E_k\) there. Check: the receipt's \(\Delta_k\equiv E_k\) rows for even \(k\le200\). Status: Lean, 27 December 2026: `watson_symmetry_lemma`, which holds for even \(k\) in every commutative ring with \(x^{2k}=1\), and `watson_even_difference_eq_E`.
5b. **Done.** **The sign-free identity.** Prove \(E_k=0\) in \(R_k\) for every \(k\) (executed \(k\le200\)); equivalently, with \(P_k^2=0\) shown above, \(U_k=1+(1+P_k)\sum_{m\le k}P_m\). Candidate routes: induction on \(k\) through a deformation \(X^k=1+\varepsilon\), \(\varepsilon^{2^{v+1}}=0\); or a \(q\)-series identity for \(\sum P_m\) against \(\sum u_nX^{n+1}\). Check: first counterexample if any. Closed on 27 December 2026 by the cyclic recursion above: `watson_odd_prefix_sum_identity` and `watson_E_eq_zero`. Neither candidate route was needed. Replay: no counterexample for \(k\le200\).
5c. **Done.** **Exact multiplicity at even \(k\).** Show \(C=\Delta_k/(X^{2k}+1)\) has \(C(1)=1\). Check: the exactness layer of the replay, \(k\le200\). Closed on 27 December 2026 by `watson_symmetry_quotients`, `watson_int_quotient`, `watson_cyclic_quotient` and `watson_char_two_even_cofactor` in [`FORWatsonCharTwoExact.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharTwoExact.lean).
6. **Done.** **Unified p = 2 theorem.** Combine node 5 with `watson_rootMultiplicity_char_two_of_odd`. Closed on 27 December 2026 by `watson_rootMultiplicity_char_two`: for every \(k>0\) the multiplicity is \(2^{v_2(k)+1}\).

## Reproduction

From the repository root, with the pinned Lean toolchain and Mathlib cache:

```bash
python3 tools/check_watson_exceptional_characteristics.py | diff -u evidence/current/quantum-radial/watson-exceptional-characteristics.json -
```

```bash
python3 -I tools/check_watson_char_two_5b_identity.py --last 200 --int-last 60 --quotient-last 80 --lift-last 30 --receipt evidence/current/quantum-radial/watson-char-two-5b-identity.json && git diff --exit-code evidence/current/quantum-radial/watson-char-two-5b-identity.json
```

```bash
(cd adapters/MockThetaAnalytic && python3 verify_analytic.py && cmp .lake/verification/receipt.json verification.json)
```
