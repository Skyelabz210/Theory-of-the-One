# When the observer hides the direction of an update

Three tests link the branch work on relative phase and quotient differences to the carry-current experiments. They use different probability spaces. A reversible permutation, a reversible *observed stochastic process* and a physical time reversal are different claims.

## 1. Reading one stream one event late can reverse the apparent update order

The [branch experiment](../../../cram-branch-continuity-2027-01-01/README.md) uses a shift of 89,546,577,120. It moves the 10,800 reading by 7,920. To lock this additional view take the least common multiple with 10,800, giving H = 1,343,198,656,800. Here H includes the factor 23. Set A = 13H and B = 121H. At a fixed origin use independent input cases origin + Ax + By, with 0 ≤ x < 121 and 0 ≤ y < 13. Differences from the calibrated origin modulo 1,331 and 169 decode x and y by lookup. All the other views listed in the script remain fixed. These are relative coordinates. The input labels belong to the test harness.

Let U add Ay to the full state, and V add Bx. They act on the decoded pair by

- U(x,y) = ((x+y) mod 121, y)
- V(x,y) = (x, (y+x) mod 13)

Each step uses the current canonical representatives. Subtracting the same increment in reverse order gives the inverse. Use F = V after U, G = U after V. These are deliberately chosen feedback rules. No manuscript interpretation is required for the calculation.

**Observation theorem.** F V = V G and G U = U F. Conjugation by V preserves x. Conjugation by U preserves y. A uniform initial distribution is invariant under both changes of coordinates. It follows that every finite x trace has exactly the same probability under F and G. This also holds separately for y and any fixed function of either one. Equal cycle counts alone would be insufficient to give this result.

For an F trajectory, y at the previous tick equals (y−x) mod 13 at the current tick. Consequently (x at t, y at t−1) is exactly V inverse applied to the current state. The delayed observation follows G at every tick, with a changed initial condition. A source ID without a common event number could therefore support a perfectly consistent wrong order. This is a constructed diagnostic. The original video lacks the event stream that would identify the actual cause.

**Calibrated test.** From (1,0), F gives (1,1) and G gives (2,1). Across all 1,573 identical starts only 11 next states agree. Ten of those are fixed. Under known F, x alone resolves the state in two samples, since its increment recovers y. The residue of x mod 11 needs five samples, or three if accompanied by the parity of y. Even the entire y trace leaves the ten fixed points unresolved. The program counts equivalence classes of prefixes. Equality of consecutive counts implies no new split since the next partition is formed from the first symbol and the predecessor partition pulled back under F.

[Executable](phase_order.py) · [Tables](phase_order.json). All three signed calibrations ran both orders and both inverse sequences, giving 37,752 full-register steps after the contract controls. This experiment uses the reference implementation. The source identity, event checking and admissibility of a production sensor remain separate questions.

## 2. Exactly which carry observations have a time direction?

Use independent uniform base-b digits in each column, four addends, b ≥ 2, in stationarity. This is the classical carries process. Let C be its integer matrix of transition counts, P = C/b⁴, e = (1,11,11,1) as a column, π = e/24, and J = diag(π)P − Pᵀdiag(π). The code forms C by inclusion-exclusion, checks C1 = b⁴1 and Cᵀe = b⁴e symbolically, and independently builds counts by repeated convolution. In particular

    J[0,1] = −(b²−1)/(144 b³).

Reversibility of a recorded process means that every word and its reversal have the same probability. The full state current and a recorded word difference are two distinct observables.

| Fixed deterministic labelling | Reversible partitions | Direction visible at one step |
|---|---:|---:|
| One symbol | 1 | 0 |
| Two symbols | 7 | 0 |
| Three symbols | 2 | 4 |
| Four symbols | 0 | 1 |

The blind three-symbol observations merge carries 0 with 3, or 1 with 2. Thus recording carry mod 2 separately and carry mod 3 separately gives two reversible processes. Paired at a common event the two symbols identify the carry exactly and recover its current.

**Proof for every word length.** Write Lij = (uᵢ−uⱼ)(uᵢ−uⱼ)ᵀ for standard basis vectors u. For each row in this table form the symmetric matrix S = diag(e) + correction.

| Required equal emissions | Correction |
|---|---|
| 0 and 3 | L03 / 9 |
| 1 and 2 | −L12 |
| 0 and 1, also 2 and 3 | (L01 + L23) / 4 |
| 0 and 2, also 1 and 3 | (L02 + L13) / 4 |

The polynomial identities S1 = e and SP = PᵀS are verified entry by entry in [the certificate](carry_observer.py). Under the indicated equalities S commutes with every diagonal emission matrix D. In the word probability eᵀD₁P D₂P … Dₖ1 / 24, replace eᵀ by 1ᵀS. Move S to the right and transpose the scalar. The result is the reversed word probability. Every deterministic partition falls under a row or has a projected current entry equal to ±J[0,1]. The [exhaustive partition list](carry_observer.json) records a witness for each.

**A stochastic one-bit sensor can reveal more than any fixed deterministic bit.** Let aᵢ be the conditional probability of emitting 1 at state i, with independent emissions given the state path. The exact gap is

    Pr(0011) − Pr(1100)
      = −(a₀−a₃)(a₁−a₂)(a₀−a₁−a₂+a₃)(b⁴−1)/(288 b⁸).

If the first or second factor is zero the proof above applies. If only the sum factor vanishes, center the emission probabilities at their common pair mean to obtain (m,n,−n,−m). For the observed bits centered at that mean the difference of four-point moments at times (0,1,2,4) and (0,2,3,4) is

    −mn(m−n)(m+n)(b²−1)/(36 b⁹).

Its zeros are precisely covered by the four rows. Thus words of length at most five suffice to detect every irreversible sensor in this family. At b = 2 and a = (0,0,1/2,1) the four-bit gap is −5/98,304. This is a state-dependent emission, so merely flipping an already blind bit independently cannot produce that effect.

For five addends the deterministic indicator of carries 0 or 1 gives a four-bit gap of (b−1)³(b+1)²(b²+1)/(2880 b¹¹), strictly positive. Along with reversibility for one to three addends and the four-state classification this gives the first such deterministic binary witness at five addends. The checks include 106,496 binary words of length nine and 3,328 stochastic sensors across 13 bases. Finite checks support the symbolic argument.

## 3. What quotient differences measure

The branch beat uses differences of floor quotients reduced modulo 121 under a fixed translation. Here the measurement is the **variance before reduction** under a uniform digit X in [0,b). For distinct divisors p,q of b, let Rₚ = X mod p, g = gcd(p,q), Vₛ = (s²−1)/12 and

    D = pq (floor(X/p) − floor(X/q)) = (q−p)X − qRₚ + pR_q.

The quotient and remainder are independent over complete periods, so Cov(X,Rₚ) = Vₚ. Conditional on X mod g, the two reduced remainders are independent by coprimality of p/g and q/g. Both conditional means are the shared residue plus constants. Hence Cov(Rₚ,R_q) = V_g. Expansion gives

    Var(D) = (q−p)² V_b + q(2p−q)Vₚ + p(2q−p)V_q − 2pq V_g.

Solve for V_b and substitute into the independent four-addend model to get J[0,1] = −V_b/(12 b³). This is a consistency check under stated assumptions. It does not recover a dynamical current from arbitrary marginal samples. At base 30,030 all 2,016 divisor pairs agree, including 1,652 overlapping pairs. The [program](beat.py) and [results](beat.json) also cover six smaller bases.

Two controls show why the qualifications matter. At b=10 with p=3 and q=5 an incomplete period gives inferred 12V_b = 563/4 instead of 99. If the four digits are X, b−1−X, Y, b−1−Y for uniform X and Y, each marginal passes the beat test, while carry 2 is stationary with zero current. Joint sampling is essential.

## Physical interpretation and previous work

The testable physical question is how sampling channels and synchronization alter inferred time direction. A digital counter or laboratory Markov simulator can first log the full state and a common tick, then record the projected channels and repeat with controlled delay. Test word frequencies against the formulas on independent runs. Include stationary initial conditions, reversal controls and conditional sensor calibration. For heat or entropy production one would also need a physical transition mechanism, reservoir model, units and independent energy measurements. A nonzero arithmetic probability current alone supplies none of those.

Background literature includes [Diaconis and Fulman on carries](https://sites.math.washington.edu/~billey/classes/symmetric.functions/diaconis.fulman.monthly.pdf), [Chen on observed three-state hidden Markov models](https://arxiv.org/abs/1101.5482) and [Seifert on coarse graining](https://www.cambridge.org/core/books/abs/stochastic-thermodynamics/coarsegraining/424AE5FDA673C010A0FFD3CA2D9834D3). These references motivate the questions. The specific calculations above carry their own certificates. Priority in the wider literature is open.
