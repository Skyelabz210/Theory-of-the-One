# The Watson root at −1 in characteristics 2 and 3

This note continues the [exact classification for primes p > 3](2026-11-22-cram-even-roots.md#exact-classification-in-prime-characteristic). It uses the same unreduced integer difference \(\Delta_k=W-(D-1)B\) from [`FORWatsonCongruence.lean`](../../adapters/MockThetaAnalytic/FORWatsonCongruence.lean). For \(p>3\), Lean proves that the multiplicity is 2 when \(k\) is odd and \(p\mid k+1\), and \(p^{v_p(k)}\) otherwise. That formula is false at \(p=2\) and at \(p=3\). This note records what is proved, what has been executed, and what the remaining proof needs.

## Results and their scope

| Case | Multiplicity of −1 | Status |
|---|---|---|
| \(p=2\), \(k\) odd | \(2\); moreover \((X^k+1)^2\mid\Delta_k\) | **Lean, every odd k.** [`FORWatsonCharTwo.lean`](../../adapters/MockThetaAnalytic/FORWatsonCharTwo.lean) |
| \(p=2\), \(k\) even | \(2^{v_2(k)+1}\) | **Executed** for every \(k\le600\) with expected multiplicity at most 130, and at full degree for \(k\le40\). Not proved. |
| \(p=3\), \(k\) even | \(3^{v_3(k)}\) | **Lean.** The existing `watson_rootMultiplicity_at_neg_one_of_even` requires only an odd prime. |
| \(p=3\), \(k\) odd, \(3\mid k\) | \(3^{v_3(k)}\) | **Lean.** The existing `watson_rootMultiplicity_odd_prime` applies at \(p=3\). |
| \(p=3\), \(k\) odd, \(k\equiv1\pmod3\) | \(1\) | **Lean.** `watson_rootMultiplicity_one_of_nonzero_slope`: \(2k(k+1)\equiv1\). |
| \(p=3\), \(k\) odd, \(k\equiv2\pmod3\) | \(4\) if \(k\equiv17\pmod{18}\), otherwise \(3\) | **Executed** for every such \(k\le600\). Reduced below to two Taylor-coefficient identities. |

The executed rows come from an independent exact replay. [Replay program](../../tools/check_watson_exceptional_characteristics.py) · [Receipt](../../evidence/current/quantum-radial/watson-exceptional-characteristics.json)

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

For even \(k\) the boundary term \((D-1)(1+U_k)\) survives modulo 2. The exact replay finds \((X^k+1)^2\mid\Delta_k\) over \(\mathbb F_2\) with cofactor 1 at \(X=1\) for every \(k\le40\). Since \(X^k+1=(X^h+1)^{2^{v}}\) with \(h\) odd, this divisibility would imply the multiplicity \(2^{v_2(k)+1}\) for all \(k\). It is currently a conjecture for even \(k\).

## Taylor coefficients at −1

Write \(a_j(k)=[Y^j]\Delta_k(Y-1)\). The exact replay confirms the following identities for every \(k\) in \([5,200]\):

| j | odd k | even k |
|---|---|---|
| 1 | \(2k(k+1)\) | \(2k\) |
| 2 | \(-k(k^3+2k^2+3k+5)\) | \(-k(2k^2-7k+9)\) |
| 3 | \(k(k^5+3k^4+6k^3+16k^2+41k+83)/3\) | \(k(6k^4-39k^3+152k^2-351k+358)/6\) |
| 4 | \(-k(k^7+4k^6+10k^5+34k^4+127k^3+430k^2+1236k+2718)/12\) | \(-k(2k^6-19k^5+125k^4-624k^3+2043k^2-3770k+3257)/6\) |

Lean already proves the rows \(j=1\) and the odd \(j=2\) row. The cubic identity holds from \(k=3\) and the quartic from \(k=5\). At smaller \(k\) the receipt records the actual values. The coefficients were found by exact interpolation on \(k\in[7,89]\) and then checked independently over the stated range. They contain no \(2^k\) term: the \(2^k\) contributions of \(D\) cancel at each order checked.

## Reduction of the characteristic-3 exceptional class

Take odd \(k\equiv2\pmod3\) with \(k\ge5\). Then \(a_1=2k(k+1)\equiv0\), and \(a_2\equiv-(-1)(-1+2-3+5)=3\equiv0\pmod 3\). The integer \(3a_3=k\,P_3(k)\) depends only on \(k\bmod 9\), so \(a_3\bmod3\) does too. The replay computes \(a_3\equiv1,2,0\) for \(k\equiv2,5,8\pmod9\). When \(a_3\equiv0\), the integer \(12a_4=-k\,P_4(k)\) depends only on \(k\bmod36\). The odd classes with \(k\equiv8\pmod9\) are 17 and 35 modulo 36, and both give \(a_4\equiv1\pmod3\). Hence the odd cubic and quartic identities imply the exceptional row of the table for every \(k\ge5\).

## Controls

The replay records four failures of the \(p>3\) formula: \(p=3,k=5\) (generic formula 2, observed 3), \(p=3,k=17\) (generic formula 2, observed 4), \(p=2,k=1\) (generic formula 1, observed 2), and \(p=2,k=4\) (\(p^{v_p(k)}=4\), observed 8). The previous characteristic-3 control, multiplicity 3 at \(k=5\), is reproduced. The six cases whose expected multiplicity exceeds 130 are listed in the receipt as not executed.

## Remaining work as a test-driven dependency graph

Each node gives the check that completes it. A node depends on those listed before it.

1. **Odd cubic coefficient in Lean.** Extend `oddLinearDifference_at_neg_one` to the third derivative. The summand of \(U_k\) at index \(n\) vanishes to order \(2\lceil n/2\rceil\) at −1, so only \(n\le2\) contributes at order 3. Prove \(\Delta_k'''(-1)=2k\,P_3(k)\) for odd \(k\ge3\). Check: the receipt values at \(k=3,5,7\).
2. **Odd quartic coefficient in Lean.** Prove the same for the fourth derivative, where the summands with \(n\le4\) contribute, giving \(\Delta_k''''(-1)=-2k\,P_4(k)\) for odd \(k\ge5\). Check: the receipt values at \(k=5,7\).
3. **Characteristic-3 exceptional theorem.** Use nodes 1–2 and the mod-9 and mod-36 residue tables to prove multiplicity 3 or 4 over \(\mathbb Z/3\). Regression: \(k=5,11\) give 3, and \(k=17,35\) give 4.
4. **Unified p = 3 theorem.** Combine node 3 with the three existing theorems into one statement for every positive \(k\), as `watson_rootMultiplicity_at_neg_one` does for \(p>3\).
5. **Even characteristic-2 divisibility.** Prove \((X^k+1)^2\mid\Delta_k\) over \(\mathbb F_2\) for even \(k\), or find the first counterexample. First extend the full-degree replay to \(k=64\) and \(k=128\), the first multiplicities above the current cap. Then test one candidate structural route: the multiplicity of each \(h\)-th root of unity over \(\overline{\mathbb F}_2\), or a relation between \(\Delta_{2k}\) and \(\Delta_k\).
6. **Unified p = 2 theorem.** Combine node 5 with `watson_rootMultiplicity_char_two_of_odd`.

## Reproduction

From the repository root, with the pinned Lean toolchain and Mathlib cache:

```bash
python3 tools/check_watson_exceptional_characteristics.py | diff -u evidence/current/quantum-radial/watson-exceptional-characteristics.json -
```

```bash
(cd adapters/MockThetaAnalytic && python3 verify_analytic.py && cmp .lake/verification/receipt.json verification.json)
```
