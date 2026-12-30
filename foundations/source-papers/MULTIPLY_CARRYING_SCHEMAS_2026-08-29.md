# Which Lane-Operator Schemas Can Carry a Multiplication

**A classification theorem for heterogeneous residue arithmetic**

Anthony Diaz (Acid) — HackFate.us / Skyelabz210
Working paper, 2026-08-29. Verification: `classify.py`, exact integers, zero floats.

---

## Abstract

In a residue system with a heterogeneous operator assignment — a different arithmetic
operator permitted on each lane — the operator space is combinatorially enormous, and the
practical question is not how large it is but which of its members can serve as a
multiplication. This paper gives a complete answer for the eight-operator root set. The
condition reduces to a single algebraic test: **an operator carries a multiplication exactly
when it is linear in its first argument.** Applying the test classifies the root set
completely, produces a closed-form count of multiply-carrying schemas for any basis, and
identifies a recovery map that is one lane-local modular multiply. On the safe basis
{2,3,5,7,11,13} there are 7,680 multiply-carrying schemas out of 262,144, of which 32 use
every lane to do multiplicative work. The classification is basis-agnostic and holds for
composite lanes.

---

## 1. The question

A schema assigns one operator per lane. On a six-lane basis with eight root operators there
are 8⁶ = 262,144 assignments; with more lanes or a richer root set the space runs to millions.
Any of them defines a perfectly good map. Almost none of them is a multiplication.

For a homomorphic multiply the requirement is concrete: the operation must produce the
product of the two inputs, or something a lane-local read can turn into the product. Lane-local
means no cross-lane data flow, so it is free in the sense that matters — it adds no
dependency chain.

The question this paper settles: **which schemas meet that requirement, and how many are
there?**

*Framing note.* The term "multiply-carrying" and Definition 2 below are mine, not from the
existing corpus. The result classifies the corpus's eight-operator root set; the definition
used to classify it is a choice I am making explicit so it can be argued with.

---

## 2. Definitions

Let $B = \{m_1,\dots,m_k\}$ be pairwise coprime moduli, $M = \prod m_i$, so that
$\mathbb{Z}/M \cong \prod \mathbb{Z}/m_i$.

**Root operator set.** $\Omega = \{\mathrm{add}, \mathrm{sub}, \mathrm{mul}, \mathrm{div},
\mathrm{sqr}, \mathrm{neg}, \mathrm{inv}, \mathrm{id}\}$, acting on a lane $m$ by

$$\mathrm{add}(a,b)=a+b,\quad \mathrm{sub}(a,b)=a-b,\quad \mathrm{mul}(a,b)=ab,\quad
\mathrm{div}(a,b)=ab^{-1},$$
$$\mathrm{sqr}(a,b)=a^2,\quad \mathrm{neg}(a,b)=-a,\quad \mathrm{inv}(a,b)=a^{-1},\quad
\mathrm{id}(a,b)=a,$$

all mod $m$. The two involving an inverse are partial — defined where the relevant argument
is a unit — and a router handles the complement.

**Definition 1 (schema).** $S = (\omega_1,\dots,\omega_k) \in \Omega^k$ defines
$\varphi_S : \mathbb{Z}/M \times \mathbb{Z}/M \to \mathbb{Z}/M$ lanewise by
$\varphi_S(a,b)_i = \omega_i(a \bmod m_i,\, b \bmod m_i)$.

**Definition 2 (multiply-carrying).** A lane operator $\omega$ carries a multiplication on
modulus $m$ if there exists $\beta : \mathbb{Z}/m \to \mathbb{Z}/m$ with

$$\omega(a,b) \equiv a \cdot \beta(b) \pmod m \qquad \text{for all } a,b \text{ in the domain.}$$

A schema is multiply-carrying if every one of its lanes is.

The reading: the lane computes $a$ times a **pre-distorted** $b$. Because $\beta$ is
lane-local, the distortion is a read, not a computation.

---

## 3. The reduction

**Lemma 1 (the distortion is forced).** If $\omega$ carries a multiplication on $m$, then
$\beta$ is uniquely determined by $\beta(b) = \omega(1,b)$, and the defining condition is
equivalent to

$$\omega(a,b) \equiv a \cdot \omega(1,b) \pmod m \quad \text{for all } a,b. \tag{$\star$}$$

*Proof.* Setting $a = 1$ in Definition 2 gives $\omega(1,b) = 1 \cdot \beta(b) = \beta(b)$,
so $\beta$ is pinned. Substituting back yields $(\star)$. Conversely $(\star)$ exhibits
$\beta = \omega(1,\cdot)$ as a witness. $\square$

This is the whole content of the paper compressed into one line: **carrying a multiplication
is exactly homogeneity of degree one in the first argument.** Everything below is the
mechanical consequence.

Verified: Definition 2 and criterion $(\star)$ agree on all 8 operators for every modulus
$m = 2,\dots,40$ — 312 pairs, 0 mismatches.

---

## 4. Classification

**Theorem 1.** For a modulus $m \ge 2$:

| operator | carries a multiplication | condition |
|---|---|---|
| mul | always | $\beta(b) = b$ |
| div | always (where $b$ is a unit) | $\beta(b) = b^{-1}$ |
| neg | always | $\beta \equiv -1$ |
| id | always | $\beta \equiv 1$ |
| sqr | iff $m = 2$ | needs $a^2 \equiv a$ for all $a$ |
| inv | iff $\exp\big((\mathbb{Z}/m)^\times\big) \mid 2$ | needs $a^{-1} \equiv a$ for all units |
| add | never | — |
| sub | never | — |

*Proof sketch.* Apply $(\star)$ operator by operator.

- **mul.** $\omega(1,b) = b$, and $ab = a\cdot b$. Holds identically.
- **div.** $\omega(1,b) = b^{-1}$, and $ab^{-1} = a \cdot b^{-1}$. Holds wherever defined.
- **neg.** $\omega(1,b) = -1$, and $-a = a \cdot (-1)$. Holds identically.
- **id.** $\omega(1,b) = 1$, and $a = a\cdot 1$. Holds identically.
- **sqr.** $\omega(1,b) = 1$, so $(\star)$ demands $a^2 \equiv a$ for every $a$. This forces
  $m \mid a(a-1)$ for all $a$; taking $a=2$ gives $m \mid 2$, so $m = 2$, where it does hold.
- **inv.** $\omega(1,b) = 1$, so $(\star)$ demands $a^{-1} \equiv a$, i.e. $a^2 = 1$ for every
  unit $a$ — precisely that the unit group has exponent dividing 2. For $\mathbb{Z}/m$ this
  happens iff $m \mid 24$, i.e. $m \in \{2,3,4,6,8,12,24\}$.
- **add.** $\omega(1,b) = 1+b$, so $(\star)$ demands $a + b \equiv a + ab$, i.e. $b \equiv ab$
  for all $a,b$. Take $b=1$, $a=0$: gives $1 \equiv 0$. Fails for every $m \ge 2$.
- **sub.** $\omega(1,b) = 1-b$, giving the same requirement $b \equiv ab$, and the same
  failure. $\square$

The exponent-2 characterization is the classical fact that $(\mathbb{Z}/m)^\times$ is
elementary abelian of exponent $\le 2$ exactly for the divisors of 24; verified independently
by direct computation for $m = 2,\dots,60$.

**Corollary 1 (closed-form count).**
$$\big|\mathrm{carriers}(m)\big| \;=\; 4 \;+\; [\,m = 2\,] \;+\; \big[\exp((\mathbb{Z}/m)^\times) \mid 2\big]$$
and the number of multiply-carrying schemas on basis $B$ is $\prod_i |\mathrm{carriers}(m_i)|$.

Verified against direct enumeration for $m = 2,\dots,60$: 0 mismatches.

| basis | lanes | total schemas | multiply-carrying | active in every lane |
|---|---|---|---|---|
| {2,3,5,7,11,13} | 6 | 262,144 | **7,680** | 32 |
| {2,3,5,7,11,13,17,19} | 8 | 16,777,216 | **122,880** | 128 |
| {8,9,25,49} composite | 4 | 4,096 | **320** | 16 |
| {3,5,7,11,13} | 5 | 32,768 | **1,280** | 32 |

Note the composite row: the classification never used primality. It depends only on the
structure of the unit group, so composite lanes are covered by the same theorem.

---

## 5. Recovery

**Lemma 2 (recovery is one lane-local multiply).** Let $S$ be multiply-carrying with
$\beta_i = \omega_i(1,\cdot)$. Then wherever $\beta_i(b)$ is a unit,

$$ab \;\equiv\; \varphi_S(a,b)_i \cdot \big(b \cdot \beta_i(b)^{-1}\big) \pmod{m_i}.$$

*Proof.* By $(\star)$, $\varphi_S(a,b)_i = a\beta_i(b)$; multiply by $b\beta_i(b)^{-1}$. $\square$

The correction factor per operator: **mul** → 1 (nothing to do); **div** → $b^2$;
**neg** → $-b$; **id** → $b$.

Verified exhaustively over all $(a,b)$ pairs for every carrier on
$m \in \{2,3,5,7,8,9,25,49\}$: 11,988 recoveries, 0 mismatches.

---

## 6. Active versus degenerate lanes — a needed sharpening

Not every carrier does multiplicative work. Call a lane **active** if $\beta_i$ is
non-constant, i.e. the lane actually consumes $b$.

- Active: **mul** and **div** (and on $m=2$, only mul, since the sole unit is 1 and div
  collapses to the identity there).
- Degenerate: **neg**, **id**, **sqr**, **inv** — $\beta$ is constant, so the lane discards
  $b$ entirely and the product must be supplied by the correction map.

This corrects a claim I made earlier in conversation, that all 7,680 compute the product with
merely different data flow. That is loose. A degenerate lane does not compute the product; it
**relocates** the multiply into the recovery step. No arithmetic work is saved, only moved.
The honest split on the safe basis is **7,680 carriers, of which 32 are active in every lane**,
and it is the 32 that constitute genuinely distinct multiplication algorithms.

**Remark (the class is asymmetric).** Distorting the *second* argument instead — asking for
$\omega(a,b) = \alpha(a)\cdot b$ — yields only mul. The asymmetry is not deep: five of the
eight root operators (div, inv, sqr, neg, id) privilege the first argument by construction, so
the interesting family necessarily comes from distorting $b$.

---

## 7. Consequence: multiplication and division are one family

The 32 active carriers on the safe basis are indexed by the subsets of lanes assigned **div**
rather than **mul**. The two extremes are familiar objects:

- all lanes **mul** → the ordinary lanewise product;
- all lanes **div** → exact lanewise division.

Everything between is a mixed operator that multiplies on some lanes and divides on others,
and by Lemma 2 all of them land on $ab$ after a lane-local correction. So the multiply and
the divide are not separate primitives with separate implementations — they are the two
endpoints of a single $2^k$-member family, selected by a $k$-bit schema word. This is the
structural statement that sits underneath the existing division work in the corpus, reached
from the multiplication side.

For the homomorphic setting specifically: the tensor product step of a BFV multiplication is a
coefficient-wise product in each residue lane, so the set of schemas that can implement it is
exactly the carrier class. The classification says which ones, and Lemma 2 says what each one
costs to correct.

---

## 8. Verification record

`classify.py`, exact integers, no floating point on any path.

| check | scope | result |
|---|---|---|
| Definition 2 ≡ criterion $(\star)$ | 8 operators × $m=2..40$ | 312 pairs, 0 mismatches |
| Corollary 1 count formula | $m = 2..60$ | 0 mismatches |
| unit-group exponent ≤ 2 | $m = 2..60$ | exactly $\{2,3,4,6,8,12,24\}$ |
| Lemma 2 recovery | all pairs, 8 moduli, every carrier | 11,988 / 11,988 |
| mixed schema recovers $ab$ | (mul,div,mul,div,mul,div) on $M=30{,}030$ | 10,589 / 10,589 |

---

## 9. Limits, and what is not claimed

1. **This is a statement about the arithmetic substrate**, $\mathbb{Z}/M$. It says nothing
   about the error term in a lattice-based ciphertext, which exists to provide security and
   cannot be reduced by any choice of schema.
2. **Degenerate carriers save nothing.** Section 6 states this plainly rather than letting the
   larger count stand unqualified.
3. **The suggestion that schema diversity buys timing or fault diversity is untested.** I
   raised it in conversation; it is a hypothesis, and the test that would settle it is named:
   run a constant-time measurement suite across the 32 active carriers on controlled hardware
   and compare distributions. Until that runs, the claim should not be repeated.
4. **The classification is relative to this eight-operator root set.** A larger root set does
   not require new theory — criterion $(\star)$ is a one-line test — but the counts would need
   recomputing.
5. **Partial operators need their router.** div and inv are undefined off the unit group; the
   counts above treat them as carriers on their domain, which is the same convention the
   existing division work uses.

## 10. Closure under chaining

**Proposition.** Chaining two active carriers preserves the property. If $S$ and $T$ are
active carriers, then
$$\varphi_T\big(\varphi_S(a,b),\,c\big)_i \;=\; a \cdot \beta^S_i(b) \cdot \beta^T_i(c),$$
which is again linear in $a$, so the composite satisfies $(\star)$ with distortion
$\beta^S_i(b)\beta^T_i(c)$. Verified on $\{3,5,7\}$ across all $2^3 \times 2^3$ ordered pairs
of active carriers: **9,264 / 9,264, 0 mismatches.**

A note against a tempting overstatement: I had guessed the family carries a
$(\mathbb{Z}/2)^k$ group structure from the $k$-bit schema word. That framing is wrong as
stated — composition consumes a fresh argument $c$ rather than combining two schemas into a
third of the same arity, so it is not a binary operation on the family. What is true is the
proposition above: the class is closed under chaining, and the distortions multiply
independently per argument, one $\pm 1$ exponent per lane per stage.

## 11. Open

- Extend criterion $(\star)$ to a root set that includes degree-two forms, and recount.
- The constant-time measurement across the 32 active carriers (§9 item 3).
- Whether any operator outside $\Omega$ that is linear in its first argument is genuinely new,
  or whether $(\star)$ forces it to agree with $a \mapsto a\beta(b)$ for a $\beta$ already
  realized above. The criterion suggests the latter: $(\star)$ determines the operator
  completely from $\beta$, so the classification of carriers is really a classification of the
  admissible $\beta$, and any root set is exhausted by which $\beta$ its members realize.

---

## 12. Addendum: dropping the root set

The eight operators of §2 were an arbitrary sample. This section removes them. The result is
that the classification never depended on them, and that the sample was a poor one.

### 12.1 The theorem was already general

Criterion $(\star)$ says $\omega(a,b) = a\cdot\omega(1,b)$, and Lemma 1 says the distortion
$\beta = \omega(1,\cdot)$ is forced. But nothing constrains $\beta$. Running the implication
backwards: **for any function $\beta : \mathbb{Z}/m \to \mathbb{Z}/m$ whatsoever, the operator
$\omega_\beta(a,b) = a\beta(b)$ carries a multiplication.**

**Theorem 2.** The multiply-carrying lane operators on modulus $m$ are in bijection with
$\mathrm{Maps}(\mathbb{Z}/m, \mathbb{Z}/m)$. There are $m^m$ of them. Those with exact
recovery everywhere are the $\varphi(m)^m$ with $\beta$ unit-valued; recovery is
$b\beta(b)^{-1}$ by Lemma 2 in every case.

Verified: 2,000 randomly generated $\beta$ tables on lane 13, every $(a,b)$ pair —
338,000 recoveries, 0 mismatches.

### 12.2 What the root set actually sampled

| root operator | its $\beta$ |
|---|---|
| mul | $b$ |
| div | $b^{-1}$ |
| id, sqr, inv | $1$ |
| neg | $-1$ |

Four distinct distortions: $\{b,\; b^{-1},\; 1,\; -1\}$. On lane 13 alone the space has
$13^{13} = 302{,}875{,}106{,}592{,}253$ points. The root set was not a classification of the
operators — it was four of them, and three of those four are degenerate.

### 12.3 The ladder

| family | $\beta$ | count on {2,3,5,7,11,13} |
|---|---|---|
| the root set | $\{b, b^{-1}, 1, -1\}$ | 7,680 |
| **monomial** $\omega(a,b) = c\,a\,b^e$ | $c\,b^e$, $c$ unit, $e \bmod \lambda(m)$ | **33,177,600** |
| $\beta$ a permutation of the lane | bijective | $1.80 \times 10^{24}$ |
| all carriers | arbitrary | $2.40 \times 10^{37}$ |

Per-lane monomial counts $\varphi(m)\lambda(m)$: lane 5 → 16, lane 7 → 36, lane 11 → 100,
lane 13 → 144, against 4 from the root set. Verified: 398,984 monomial recoveries across
lanes {3,5,7,11,13,25,49}, 0 mismatches. (Lane 2 is the exception — its unit group is trivial,
so all monomials there collapse to one, and the root set's six were all degenerate anyway.)

The monomial family is the natural generalization the root set was gesturing at without
reaching: it offered the exponents $e \in \{0, 1, -1\}$ out of a family parameterized by the
whole exponent group $\mathbb{Z}/\lambda(m)$.

### 12.4 Sophistication is free on a small basis — and only there

An arbitrary $\beta$ on lane $m$ is a lookup table of $m$ entries. On the safe basis the lanes
are $2,3,5,7,11,13$, so the *most* sophisticated operator available costs exactly one table
read — identical to the cost of the least. There is no efficiency argument for preferring mul
over any of the other $13^{13}$ operators on that lane. The root set was not cheaper; it was
named.

On a large modulus the picture inverts. A $\beta$ table for a 30-bit lane is $1.07 \times 10^9$
entries and for a 60-bit lane $1.15 \times 10^{18}$ — impossible. There the only usable
carriers are those whose $\beta$ is **algebraically computable**, and the monomial family
$c\,a\,b^e$ is exactly that class: $\varphi(m)\lambda(m)$ members per lane, each costing one
modular exponentiation with recovery factor $c^{-1}b^{1-e}$.

So the design rule splits by lane size:

- **small lanes** — take any $\beta$; it is a table read, and the classification organizes the
  space rather than restricting it;
- **large lanes** — the classification bites, and the monomial family is what survives.

### 12.5 A limit on the theorem's force, stated plainly

On a small lane, even operators that fail $(\star)$ can be corrected to $ab$ by a table indexed
on $(a,b)$ — 169 entries on lane 13. So "carries a multiplication" stops being a real
restriction once the lane is small enough to tabulate. The theorem's practical content is
therefore not that it rules operators out on the safe basis; it is that it identifies which
operators keep a **closed-form, table-free** correction, and those are the ones that survive
to the large moduli where the FHE lanes actually live.

I would rather state that than let the $10^{37}$ figure stand as though it were a usable
inventory.
