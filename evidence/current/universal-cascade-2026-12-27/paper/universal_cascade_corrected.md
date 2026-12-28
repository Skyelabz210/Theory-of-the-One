# The Universal Cascade Series for Ramanujan's Triangular Basis

**White paper, extending "Transduction, Resolved" (Dec 2026). Checked and extended 27 Dec 2026.**

**Status tags:**
- **[P]** means proved in this paper.
- **[C]** means computed in exact integer or rational arithmetic.
- **[H]** means heuristic or numerical, not proved. (After this revision no statement carries [H].)

Corrections are folded in where they belong and marked **Correction (wrong)** when the statement or technique was incorrect, or **Correction (off by one)** when the method was right and something was missing inside it. Every number below was recomputed by the scripts in `universal_cascade/scripts/` (integers and fractions only; outputs in `universal_cascade/outputs/`).

**Scope.** Exact arithmetic on truncated q-series. Sections 1 to 4 to O(q^61) and j ≤ 60; parity to n = 2000; the s = 19 to 25 decompositions to O(q^600); all other lines s = 3 to 40 to O(q^200). Paper 18 is Ramanujan's "On certain arithmetical functions" (Collected Papers, 1927), read from `ramanujan_collected/source/by_paper/P18.txt`, §§24 to 26 and Table VI.

---

## Abstract

The cascade multipliers $u_n$ are not per-line data. For every $s$ they are the coefficients of one generating function,
$$
\sum_{j\ge1}u_j(s)\,t^j=q\,A(q)^{-s},
$$
where $A=\theta^2$ is a modular form of weight 1 and $t=\lambda(1-\lambda)/16$ is a modular function of weight 0, the Hauptmodul of the theta group. Each $u_j(s)$ is an integer-valued polynomial in $s$ of degree $j-1$ with explicit leading coefficient, and I prove this. The full inverse of the basis matrix factors as (reversion matrix) × (Toeplitz matrix of $A^{-s}$). So the cascade matrices of all lines are one fixed matrix twisted by a commuting one-parameter group of transfer matrices.

> **Correction (wrong), abstract.** The draft called $A$ and $t$ "two modular functions of weight 0". $A=\theta^2$ has weight 1. The draft also said "the cascade matrices of all lines form one commuting family". The inverses $L_s^{-1}$ do not commute with one another ($L_9^{-1}L_{11}^{-1}\ne L_{11}^{-1}L_9^{-1}$ at $d=12$ [C]). What commutes is the transfer group $T_\sigma$ of Theorem 8, and the abstract now says that.

From this I derive:
- An arithmetic theory of blind lanes: mod-4 invariance in $s$, periodicity mod $p$, and a Lucas-type factorization over the base-$p$ digits of $s$.
- A closed residual law for any slip, and exact slip extraction from the tail residuals.
- A proved singularity asymptotic.
- The extraction law for every $s$, the Eisenstein part in closed form, and the corrected top-coefficient law.
- A set of counterexamples, each traced to its cause.

---

## 1. Setup and two identifications

Write $\theta(q)=\sum_{n\in\mathbb Z}q^{n^2}$. Let $f(-q)=\prod(1-(-q)^n)$ and $f(q^2)=\prod(1-q^{2n})$, as in the paper. Define
$$
A=\frac{f^4(-q)}{f^2(q^2)},\qquad t=q\,\frac{f^{24}(q^2)}{f^{24}(-q)}.
$$
The paper's basis functions are $P_n=q^n G_n=A^{s}t^{n}$.

**Proposition 1 (identifications) [P; C to O(q^61)].** $A=\theta^2$, and $t=\tfrac1{16}\lambda(1-\lambda)$ with $\lambda=\theta_2^4/\theta_3^4$.

*Proof.* Write $(a;b)$ for $\prod_{n\ge0}(1-ab^n)$. Jacobi's triple product gives $\theta(q)=(-q;-q)^2/(q^2;q^2)$, so $A=\theta^2$. With $\theta_2=2q^{1/4}(q^4;q^4)^2/(q^2;q^2)$, $\theta_4=(q;q)^2/(q^2;q^2)$ and $(-q;-q)=(q^2;q^2)^3/((q;q)(q^4;q^4))$, both $t$ and $\theta_2^4\theta_4^4/(16\theta_3^8)$ reduce to the same eta quotient
$$
t=q\,\frac{(q;q)^{24}(q^4;q^4)^{24}}{(q^2;q^2)^{48}} .\qquad\blacksquare
$$
Both identities were also checked coefficient by coefficient to $O(q^{61})$, the second directly from $\theta_2,\theta_3,\theta_4$.

Hence
$$
P_n=\theta_3^{\,2s-8n}\Big(\tfrac{\theta_2^4\theta_4^4}{16}\Big)^n .
$$
This is Ramanujan's basis written in theta functions. The target series is $\theta^{2s}$, which is $r_{2s}$'s generating function.

Two consequences used throughout:
- $A=1+4q+\cdots\equiv1\pmod 4$ coefficientwise. So $A^{-1}-1=-4B'$ with $B'\in\mathbb Z[[q]]$ [C to O(q^61)].
- $t=q-24q^2+\cdots\in\mathbb Z[[q]]$ has leading coefficient 1. So every integer power series in $q$ is uniquely an integer power series in $t$.

Let $L_s=(c_{nj})$ with $c_{nj}=[q^n]A^st^j$: unit lower triangular, $c_{j+1,j}=4(s-6j)$.

**Normalization of the lines.** The line for $s$ is $N_s(\theta^{2s}-E_s)=\sum_{n\le d}k_nP_n$, where $E_s$ is the Eisenstein part (section 13) and $N_s$ is Ramanujan's Table VI scale. For odd $s$, $N_s=|E_{s-1}|/2$ with $E_m$ the Euler numbers. This reproduces Table VI exactly: $s=7$ gives $k_1=728$ ("61 f₁₄ = 728 …"), $s=9$ gives $(24416,-256)$ ("1385 f₁₈ = 24416 … − 256 …"), $s=12$ gives $16576,\,-32768$ over 691 [C]. It also reproduces this paper's numbers: $s=11$: $k=(1109416,-944768)$; $s=15$: $k=(5980796664,-42401497344,1224439808)$ [C]. Multiplying the unscaled line $\theta^{2s}-E_s$ by $|E_{s-1}|$ gives exactly twice Table VI's numbers; that factor 2 is the halving of Table VI against (145) already recorded for P18 in the Collected Papers record.

---

## 2. Main theorem

**Theorem 5 (universal series) [P].** For every $s\in\mathbb C$ there are unique $u_j(s)$ with
$$
q\,A(q)^{-s}=\sum_{j\ge1}u_j(s)\,t^j .
$$
Equivalently, $\sum_{j\ge1}u_j(s)P_j=q$. For every $d$, $(u_1,\dots,u_d)$ is the first column of $L_s^{-1}$.

*Proof.* As written in the draft; checked: $\sum_{j\le n}c_{nj}u_j=\delta_{n1}$ for $n\le 8$ at $s=11,17$ (Lean instance) and through Theorem 7 at seven values of $s$ [C]. $\blacksquare$

**Corollary 5.1 (Lagrange form) [P].**
$$
u_j(s)=\tfrac1j\,[q^{j-1}]\Big(\tfrac{d}{dq}(qA^{-s})\Big)\Big(\tfrac qt\Big)^{j}.
$$
This is the Lagrange–Bürmann formula with $q=t\cdot(q/t)$. Checked for all $j\le20$ at $s=0,3,11,-4$ [C] (the draft checked $j=3$).

---

## 3. Polynomiality, integrality and leading term

**Theorem 6 (binomial structure) [P; C].** With $w_{i,j}=[t^j]\,q\,(A^{-1}-1)^i\in\mathbb Z$, independent of $s$,
$$
u_j(s)=\sum_{i=0}^{j-1}w_{i,j}\binom{s}{i}.
$$
1. $u_j$ is a polynomial in $s$ of degree exactly $j-1$, and $u_j(s)\in\mathbb Z$ for every integer $s$.
2. $w_{j-1,j}=(-4)^{j-1}$, so the leading coefficient is $(-4)^{j-1}/(j-1)!$.
3. $w_{i,j}=\Delta_s^i u_j\,|_{s=0}$.

Proof as in the draft. **Verification [C]:** for $j\le60$, the binomial form equals the direct expansion at $s=-5,-1,0,1,6,9,11,13,15,17,21,41,100$ (0 mismatches); $w_{i,j}=0$ for $i\ge j$; $w_{j-1,j}=(-4)^{j-1}$; $4^i\mid w_{i,j}$ for all $i,j\le 60$.

### Table 1. Binomial coefficients $w_{i,j}$ [C]
Reproduced exactly (rows $j=2..6$ as printed).

### Table 2. Closed forms [C]
All five closed forms equal the binomial form at every integer $s\in[-20,60]$; as polynomials of degree $\le5$ they are therefore identities.

### Table 3. Values $u_1,\dots,u_8$ [C]
All 42 printed entries reproduced exactly. $u(17)=(1,-44,-32,-5056,-227266,-10662760)$.

**Remark (non-integer $s$) [P].** $u_j$ is a polynomial, so the series is defined for all complex $s$.

> **Correction (off by one).** The draft said integrality is a property of integer $s$ only. It holds for every $s\in\tfrac12\mathbb Z$ and fails off it. Reason: $A^{-s}=\sum_i\binom{-s}{i}(4C)^i$ with $A=1+4C$, and $4^i\binom{x}{i}\in\mathbb Z$ whenever $2x\in\mathbb Z$: at odd primes $x$ is a $p$-adic integer, so $\binom xi$ is $p$-integral, and at 2 the denominator of $\binom{a/2}{i}$ divides $2^ii!$, with $v_2(2^ii!)\le 2i-1$. At $s=\tfrac12$ this is just $A^{-1/2}=\theta^{-1}\in\mathbb Z[[q]]$. Off $\tfrac12\mathbb Z$ it fails at once: $u_2(\tfrac13)=\tfrac{68}3$, $u_3(\tfrac14)=\tfrac{1611}2$ [C]. Half-integral $s$ are the lines for odd numbers of squares and the weight-½ objects of section 16.

---

## 4. The full inverse, a group law, and slips anywhere

**Theorem 7 (inverse matrix) [P; C].** $(L_s^{-1})_{ni}=[t^n]\,q^iA^{-s}$. Checked $L_sM=I$ at $d=12$ for $s=-3,0,9,13,15,17,30$. For $s=17$ the rows are $(1)$, $(-44,1)$, $(-32,-20,1)$, $(-5056,-236,4,1)$, as printed.

**Corollary 7.1 [P; C].** $(L_s^{-1})_{i+1,i}=-4(s-6i)$; checked for $-5\le s<40$, $i<12$.

**Corollary 7.2 [P].** As printed.

**Theorem 8 (group law) [P; C].** $L_s^{-1}=\mathrm{Rev}\cdot T_{-s}$, $L_{s'}L_s^{-1}=T_{s'-s}$, $T_\sigma T_\tau=T_{\sigma+\tau}$. Checked at $d=12$ on 16 pairs $(s',s)$ and four values of $s$.

**Consequence (corrected wording).** All cascade matrices are $\mathrm{Rev}$ twisted by the commuting one-parameter group $T_\sigma$; the matrices $L_s^{-1}$ themselves do not commute. Lines are linked by $u(s')=L_s^{-1}\cdot(\text{coefficients of }A^{s-s'})$ [C: checked for $s\in\{11,3\}$, $s'\in\{9,20,-2\}$]. Example $u_2(9)=u_2(11)+8=-12$ [C].

---

## 5. Residual law for any slip

**Theorem 9 (defect series) [P; C].** If $k_1$ is misprinted by $e_1$ and later coefficients are derived, then $R_1=-e_1$, $R_2=\cdots=R_d=0$, and $R_n=e_1\sum_{d<j\le n}c_{nj}u_j$ for $n>d$. The proof uses that the true line is exact, $V=\sum_{j\le d}k_jP_j$; section 14 proves that for every $s$, so the theorem is now unconditional. Checked for $n<30$ at $s=11$ ($e_1=6144$) and $s=15$ ($e_1=7$) on the Table VI–normalized lines.

**Slip extraction (corrected).** The draft found $\gcd(R_3,\dots,R_8)=12288=2\cdot6144$ at $s=11$ and concluded $e_1$ is only fixed up to a factor 2. Reproduced: $12288$ [C].

> **Correction (off by one).** One more residual removes the factor. $\gcd(R_3,\dots,R_9)=6144=|e_1|$ [C].
>
> **Theorem 9a [P].** For every $N>d$, $\gcd_{d<n\le N}R_n=|e_1|\cdot\gcd_{d<j\le N}u_j(s)$.
>
> *Proof.* $\gamma_n=\sum_{d<j\le n}c_{nj}u_j$ is a unit-triangular integer transform of $(u_{d+1},\dots,u_N)$, so both vectors span the same lattice. $\blacksquare$ (Checked: lattice gcds agree for every $N<30$ at $s=11$.)
>
> The tail gcd is odd for every $s\le 7940$: $u_j(s)\equiv u_j(0)\pmod 4$ (Theorem 10), and an odd $u_j(0)$ exists at some $j>d$ (section 15 lists them to 2000). It equals 1 for every $s=5,\dots,40$ with $j\le120$ [C]. So the slip is read exactly from the tail residuals once they reach the first odd step past $d$; at $s=11$ that is $n=9$.

---

## 6. Arithmetic of blind lanes

A lane $p$ is blind to a generic slip at step $n$ iff $p\mid u_n$.

**Theorem 10 (mod-4 invariance) [P; C].** $u_j(s)\equiv u_j(0)+s\,w_{1,j}\pmod{16}$ and $u_j(s)\equiv u_j(0)\pmod4$. Checked for $-12\le s<30$, $j\le60$.

**Corollary 10.1 (lane 2 and lane 4) [P].** Whether lane 2 is blind at step $n$ depends only on $n$. The odd steps up to 200 are
$$
S\cap[1,200]=\{1,9,17,33,49,57,89,105,113,153,161,169,177\},
$$
so for $n\le34$ the draft's $\{1,9,17,33\}$ stands [C]. Section 15 proves that every odd step is $\equiv1\pmod8$ and gives the exact rule for $S$.

Lane 4: $u_n(0)\equiv0\pmod4$ unless $n\equiv1\pmod4$ [P, section 15]; for $n\le20$ the residues are $1,0,0,0,2,0,0,0,3,0,0,0,2,0,0,0,3,0,0,0$ [C]. So lane 4 sees exactly the steps $n\equiv1\pmod4$ with $u_n(0)\not\equiv0\pmod 4$: $5,13$ beyond the odd steps $1,9,17$ in that range, for every $s$. The first reachable odd step is $n=9$, needing $d\ge9$, i.e. $s\ge37$.

**Theorem 11 (periodicity mod $p$) [P; C].** $u_j(s)\bmod p$ depends only on $s\bmod p^{\lfloor\log_p(j-1)\rfloor+1}$. The bound is the minimal period at all eight tested pairs: $(3,3)\to3$, $(3,4)\to9$, $(5,5)\to5$, $(7,7)\to7$, $(3,9)\to9$, $(3,10)\to27$, $(5,6)\to25$, $(5,7)\to25$ [C]. Section 15 gives the sharper digit factorization.

**Theorem 12 (step-3 lane law) [P; C].** As printed; the blind classes are lane 3: $s\equiv0,1$; lane 5: $s\equiv3$; lane 7: $s\equiv1,5$; lanes 11, 13: never; and also lane 19: $s\equiv4,10$, lane 101: $s\equiv37$. The "iff 505 is a square mod $p$" criterion holds for all 26 odd primes below 105 [C]. Checks at $s=15$ ($u_3=-168$) and $s=13$ ($u_3=-240$) reproduced.

**Step-2 law [P].** As printed.

---

## 7. Analytic structure and asymptotics

**Proposition 13 (radius of convergence) [P].** $\sum u_j(0)t^j=q(t)$, the reversion of $t=\lambda(1-\lambda)/16$. On $|t|<1/64$ the branch $\lambda=(1-\sqrt{1-64t})/2$ has $\mathrm{Re}\,\lambda<\tfrac12$, and the nome $q(\lambda)$ is analytic off $[1,\infty)$, so $q(t)$ is analytic on the slit plane $\mathbb C\setminus[1/64,\infty)$ with its only singularity on $|t|=1/64$ at $t=1/64$ ($\lambda=\tfrac12$, $q=e^{-\pi}$). There $q(t)=e^{-\pi}-\tfrac12q'(\tfrac12)\sqrt{1-64t}+O(1-64t)$, and the transfer theorem gives
$$
u_j(0)\sim C\,64^j j^{-3/2},\qquad C=\frac{q'(\frac12)}{4\sqrt\pi}=\frac{\pi^{3/2}e^{-\pi}}{4K^2},\quad K=K(\tfrac1{\sqrt2})=\frac{\Gamma(1/4)^2}{4\sqrt\pi},
$$
using $dq/d\lambda=\pi^2q/(4\lambda(1-\lambda)K^2)$ (Legendre). **Checks [C]:** the ratios $u_{j+1}/u_j$ are $55.5270,\,59.4980,\,60.9350,\,61.6191$ at $j=10,20,30,39$ (as printed) and $63.5207$ at $j=199$ against $64(1-\tfrac3{2j})=63.5175$. The enclosure $C^2\in[0.0003062443,\,0.0003062443]$ (integer-endpoint intervals, AGM for $K$) matches the second-order extrapolation of $u_j(0)^2j^3/64^{2j}$ at $j=200$, $0.00030624$.

**Proposition 14 (dependence on $s$) [P; C].** For fixed $s$,
$$
\frac{u_j(s)}{u_j(0)}\to A(e^{-\pi})^{-s}\Big(1-\frac{s}{2\pi}\Big),\qquad A(e^{-\pi})=\theta_3(e^{-\pi})^2=\frac{\sqrt\pi}{\Gamma(3/4)^2}=1.180340599016\ldots,
$$
with relative error $O(1/j)$.

*Proof.* $H(q)=qA(q)^{-s}$ is analytic on $|q|<1$ ($\theta_3=\prod(1-q^{2n})(1+q^{2n-1})^2$ has no zeros there), and $q(t)$ maps the slit disk into $|q|<1$. So $H(q(t))=H(e^{-\pi})+H'(e^{-\pi})(q(t)-e^{-\pi})+O(1-64t)$, and the singular term is $H'(e^{-\pi})$ times that of $q(t)$; transfer gives the limit $H'(e^{-\pi})=A^{-s}(1-s\,qA'/A)$ at $q=e^{-\pi}$, with the next singular term $(1-64t)^{3/2}$ giving the $O(1/j)$ correction.

The constant: with $q=e^{i\pi\tau}$, $\theta_3(\tau)=\eta(\tau)^5/(\eta(\tau/2)^2\eta(2\tau)^2)$ and $\tfrac1{2\pi i}\tfrac{d}{d\tau}\log\eta=E_2/24$ give
$$
q\frac{d}{dq}\log\theta_3=\tfrac1{12}\big(5E_2(\tau)-E_2(\tau/2)-4E_2(2\tau)\big).
$$
At $\tau=i$: $E_2(i)=3/\pi$, and $E_2(-1/\tau)=\tau^2E_2(\tau)+\tfrac{6\tau}{\pi i}$ at $\tau=2i$ gives $E_2(i/2)=-4E_2(2i)+12/\pi$. So the bracket is $3/\pi$, $q\theta_3'/\theta_3=1/(4\pi)$, and $qA'/A=2q\theta_3'/\theta_3=1/(2\pi)$. $\blacksquare$

**Constant check (exact enclosure) [C].** With $\pi$ from Machin's series (alternating partial sums), $e^{-\pi}$ from Taylor bounds with remainder, and $\theta,q\theta'$ from positive partial sums with tail bounds, all on intervals with integer endpoints over $10^{70}$ widened outward:
$$
qA'/A\big|_{e^{-\pi}}\in[0.1591549430918953357688837633725143620344\ldots],\qquad |qA'/A-\tfrac1{2\pi}|<10^{-66}.
$$
That passes the 20-digit criterion by 46 digits.

**Numerics [C].** The draft's table is reproduced to its four digits. Extended, with second-order extrapolation in $1/j$ at $j=200$:

| $s$ | Prediction | $j=40$ | $j=200$ | extrapolated, $j=200$ |
|---|---|---|---|---|
| 6 | 0.016666590925 | 0.016781 | 0.016691 | 0.016666586260 |
| 9 | −0.097233079463 | −0.102109 | −0.098177 | −0.097233137214 |
| 11 | −0.121168057928 | −0.127416 | −0.122376 | −0.121168137205 |
| −3 | 2.429624663575 | 2.367597 | 2.417059 | 2.429624586961 |
| 20 | −0.079236721084 | −0.081378 | −0.079672 | −0.079236642202 |

Agreement is to 7 or 8 digits at every $s$ tested.

**Consequence [P].** For large $j$ the sign of $u_j(s)$ is the sign of $1-s/2\pi$: positive for $s\le6$, negative for $s\ge7$.

---

## 8. Counterexamples and failed generalizations

1. **Top-coefficient law fails for $s\equiv3\pmod4$.** Reproduced: $k_d=(-1)^{d+1}2^{s-1}$ holds at $s\equiv1\pmod4$, and at $s=19$, $k_4=-1586874318848=-2^{15}\cdot7\cdot13\cdot19\cdot37\cdot757$; at $s=23$, $k_5=2056589122469888=2^{19}\cdot23\cdot67\cdot661\cdot3851$ [C]. **Why, and the law that holds (section 13):** for $s\equiv3\pmod4$,
$$k_d=(-1)^{d+1}\,2^{s-7}\,(3^{s-1}-1),$$
so $s=19$ gives $-2^{12}(3^{18}-1)$ and $s=23$ gives $2^{16}(3^{22}-1)$. The factor $3^{s-1}-1=\sum_{d\mid3}\chi_{-4}(3/d)\,d^{s-1}$ is the Eisenstein coefficient at index 3; at $s\equiv1$ the index is 1 and the coefficient is 1, which is why a pure power of 2 appeared. Holds at all 29 odd $s$ from 5 to 61 [C].
2. **"$u_j(0)$ odd iff $j\equiv1\pmod8$" is false.** Confirmed: $u_{25}(0)$ even. The half that holds is proved: odd implies $j\equiv1\pmod 8$ (section 15).
3. **Star read at $n\ge3$.** Reproduced at $s=15$: $M_3+1=169$, $(k_2-V(3))\bmod169=40$, $k_1\bmod169=63$ [C].
4. **"Lane 5 is forgiving" is false in general.** Confirmed (step-2 law).
5. **"Lane 2 is blind at every step" is false.** Confirmed; the seeing steps are the set $S$ of section 15.
6. **The zero of $u_2$ at $s=6$ is vacuous for tabulated lines.** Confirmed.
7. **The gcd extraction.** *Reversed:* it is exact once the residuals reach the first odd step past $d$ (Theorem 9a). $R_1$ also gives it directly.

---

## 9. Corrections to my earlier reports

- "$u_n$ even in 35 of 36 steps" → "30 of 31": the first report's step list is not in this text, so this count could not be recomputed. What is now exact: lane 2 is blind at step $n$ iff $n\notin S$, for every $s$.
- "Lane 2 blind at steps 2 to 7 for odd $s$" → all integer $s$: confirmed (and all $s\in\tfrac12\mathbb Z$).
- The 2-adic statement is a theorem for every $n$, not only $n\le34$ (section 15).
- The defect series is valid for all $n$: confirmed, and unconditional after section 14.

---

## 10. What the universal series does *not* establish

Each item is now closed:
- **The Eisenstein part** is in closed form for every $s\ge3$ (section 13). The $k_n$ themselves follow from one formula, $k_n=-N_s\,[t^n]\big(E_s/\theta^{2s}\big)$ (section 14).
- **$d=\lfloor(s-1)/4\rfloor$ products suffice for every $s$**, and the tail $[t^n]A^{-s}V$ vanishes for every $n>d$, not only through $t^{d+3}$ (section 14).
- **Even $s$:** the Eisenstein form is in section 13, and $d=\lfloor(s-1)/4\rfloor$ holds as for odd $s$ (section 14; checked $s=4,\dots,40$ even).
- **The mock-theta bridge (gate b):** closed as stated in section 16: the cascade joins the bridge's packets on CRAM, and its tail separates modular lines from mock ones.

---

## 11. Open problems and tests

1. **Prove Proposition 14, including $qA'/A|_{e^{-\pi}}=1/(2\pi)$.** CLOSED: proof in section 7; constant enclosed to $10^{-66}$.
2. **Extraction law.** CLOSED for all $s$, with the tail characterized (section 14).
3. **Odd steps for lane 2.** CLOSED: every odd step is $\equiv1\pmod8$, $S$ is given by an exact recursion, and it is listed to $n=2000$ (117 steps) (section 15).
4. **Mod-$p$ structure of Rev.** CLOSED: Lucas-type factorization proved and checked (section 15).
5. **$s=19..25$ at 600 coefficients.** CLOSED: all seven lines exact through $q^{599}$ (section 14).
6. **Lean.** CLOSED: both files compile under Lean 4.27.0-rc1, the repo's pin (section 17). The core-Lean instances of Theorems 5 to 9 build, and so do the general forms over formal power series against Mathlib 3bdc7047, with no `sorry`.

---

## 12. Reproducibility

Recipe as printed, now in `universal_cascade/scripts/`: `qseries.py` (engine), `check_core.py` (sections 1 to 4), `check_arith.py` (sections 5, 6, 8, 15), `check_analytic.py` (section 7), `eisenstein_fit.py` and `check_eis_closed.py` (sections 13, 14), `top_coeff.py` (section 8.1), `check_bridge.py` (sections 3, 16). Run `python3 -I scripts/<name>.py`; outputs land in `outputs/`.

---

## 13. The Eisenstein part in closed form [P for the form; C for the coefficients]

Let $\chi=\chi_{-4}$, $E_m$ the Euler numbers, $B_s$ the Bernoulli numbers, and $\mathcal E_s(q)=1-\frac{2s}{B_s}\sum\sigma_{s-1}(n)q^n$. For $s\ge3$:

- **Odd $s$:**
$$E_s(q)=1+\frac{4}{E_{s-1}}\sum_{n\ge1}\Big(\sum_{d\mid n}\chi(d)d^{s-1}+(-1)^{\frac{s-1}2}2^{s-1}\sum_{d\mid n}\chi(n/d)d^{s-1}\Big)q^n .$$
- **Even $s$,** $\varepsilon=(-1)^{s/2}$:
$$E_s(q)=\frac{\varepsilon\,\mathcal E_s(q)-(1+\varepsilon)\,\mathcal E_s(q^2)+2^s\,\mathcal E_s(q^4)}{2^s-1}.$$

These are Ramanujan's (131) to (134) in explicit form. For every $s=3,\dots,61$, $\theta^{2s}-E_s$ lies exactly in the span of $P_1,\dots,P_d$ (to $O(q^{200})$ for $s\le40$, $O(q^{600})$ for $s=19..25$, $O(q^{4d+40})$ for $s=41..61$), and the fitted Eisenstein coefficients equal these closed forms [C].

**Top coefficient for every $s\ge5$ [C, all 57 lines $s=5..61$]**, in the unscaled line $\theta^{2s}-E_s=\sum\tilde k_nP_n$:

| $s\bmod4$ | $\tilde k_d$ | first index of $E_s$ at the cusp where $\theta$ vanishes |
|---|---|---|
| 1 | $(-1)^{d+1}2^{s}/E_{s-1}$ | 1 |
| 3 | $(-1)^{d+1}2^{s-6}(3^{s-1}-1)/\lvert E_{s-1}\rvert$ | 3 |
| 2 | $(-1)^{d+1}2^{s-5}\cdot2s/((2^s-1)B_s)$ | 2 |
| 0 | $(-1)^{d}\,2^{2s-12}\cdot2s/((2^s-1)B_s)$ | 4 |

*Mechanism [P].* By section 14, $E_s/\theta^{2s}$ is a polynomial of degree $d$ in $t$, so $\tilde k_d$ is $-(-16)^d$ times its leading $\lambda^{2d}$ coefficient. That coefficient is the first Fourier coefficient of $E_s$ at the cusp where $\theta_3$ vanishes, at index $s-4d\in\{1,2,3,4\}$. Index 1 contributes 1; index 3 contributes $3^{s-1}-1$. The table's exact constants are the computed values; a closed derivation of the cusp expansion is the one step written here only as a mechanism.

---

## 14. Extraction law and the sufficiency of $d$ [P]

**Theorem 15 (structure).** Let $\Gamma_\theta$ be the theta group (in $q=e^{i\pi\tau}$), with Hauptmodul $t$. For every real $s>0$, the forms of weight $s$ with the multiplier of $\theta^{2s}$ are exactly
$$M_s=\{\theta^{2s}Q(t):\ Q\in\mathbb C[t],\ \deg Q\le s/4\},$$
and the cusp forms are those with $Q(0)=0$ and $\deg Q<s/4$, i.e. $\mathrm{span}\{P_1,\dots,P_d\}$ with $d=\lceil s/4\rceil-1$, which is $\lfloor(s-1)/4\rfloor$ for integer $s$.

*Proof.* $G/\theta^{2s}$ has weight 0 and is $\Gamma_\theta$-invariant. It is holomorphic on the upper half-plane because $\theta$ has no zeros there, and at the cusp $\infty$. $\Gamma_\theta$ has genus 0 and two cusps, and $t$ is a Hauptmodul with a simple pole at the second cusp (where $\theta_3$ vanishes) and no other pole. There $\theta^{2s}$ vanishes to order $s/4$ in the local parameter. So $G/\theta^{2s}$ is a polynomial in $t$ of degree $\le s/4$, and $\theta^{2s}t^n$ vanishes at both cusps iff $1\le n<s/4$. $\blacksquare$

**Corollary 15.1 (extraction law, every $s$).** $E_s$ is in $M_s$: it is the Eisenstein projection, and the projection commutes with the theta-group involution that fixes $\theta^{2s}$. So $V=\theta^{2s}-E_s\in\mathrm{span}\{P_1,\dots,P_d\}$, and for every $n\ge1$
$$k_n=N_s\,[t^n]\,A^{-s}V=-N_s\,[t^n]\Big(\frac{E_s}{\theta^{2s}}\Big),$$
since $A^{-s}\theta^{2s}=1$. The tail vanishes: $[t^n]A^{-s}V=0$ for every $n>d$. Equivalently, the Eisenstein part is $E_s=\theta^{2s}\big(1-\sum_{n\le d}\tilde k_nt^n\big)$, a polynomial of degree $d$ in $t$ times $\theta^{2s}$.

**When does the tail vanish? (characterization).** For any target $V\in\mathbb Z[[q]]$: $[t^n]A^{-s}V=0$ for all $n>d$ iff $V\in\mathrm{span}\{P_1,\dots,P_d\}$ (given $[t^0]=0$), iff $V$ is a cusp form for $\Gamma_\theta$ of weight $s$ with $\theta^{2s}$'s multiplier. A target that is not modular, a mock theta function for instance, has an infinite tail.

**Corollary 15.2 (the s = 19 to 25 rerun).** All seven lines $s=19,\dots,25$ hold exactly through $q^{599}$, and every line $s=3,\dots,40$ through $q^{199}$ [C]. Theorem 9 is therefore unconditional.

---

## 15. Two-adic structure, the odd steps, and the Lucas factorization [P; C]

**Theorem 16 (lane 2, all steps).** Over $\mathbb F_2$, $t\equiv q\,\psi(q)^8$ with $\psi(q)=\sum_{k\ge0}q^{k(k+1)/2}$. Hence the reversion $\rho(t)=\sum u_n(0)t^n$ satisfies
$$\rho(t)\equiv\frac{t}{\psi(\rho(t^8))}\pmod 2 .$$
So $\rho(t)=t\,\omega(t^8)$ with $\omega(x)=1/\psi(x\,\omega(x^8))$, and
$$S=\{n:\ u_n(0)\text{ odd}\}=\{8m+1:\ [x^m]\,\omega\equiv1\}.$$

*Proof.* Mod 2, $(q;q)^8\equiv(q^8;q^8)$, so $t\equiv q(q^8;q^8)^3$, and $(q;q)^3\equiv\psi(q)$ (Jacobi). Write $\rho=t\,w$. Then $w=\psi(\rho)^{-8}=(1/\psi\circ\rho)(t^8)$ by Frobenius. $\blacksquare$

The recursion reproduces the direct expansion for $n\le200$ and gives $S$ to $n=2000$: 117 steps, starting $1,9,17,33,49,57,89,105,113,153,\dots$ and ending $\dots,1857,1889,1921,1985$ [C, `outputs/check_arith.json`]. Since $x\omega(x^8)=x+O(x^9)$, $\omega$ agrees with $1/\psi$ through $x^8$; the support of $\omega$ for $m\le60$ is $0,1,2,4,6,7,11,13,14,19,20,21,22,25,26,29,30,32,34,39,42,43,44,48,\dots$.

**Theorem 17 (lane 4 and lane 8).** $u_n(0)\equiv0\pmod4$ unless $n\equiv1\pmod4$, and $u_n(0)\equiv0\pmod8$ for every even $n$.

*Proof.* $(1-x)^4\equiv(1-x^2)^2\pmod4$ gives $t\equiv q(q^4;q^4)^6\pmod4$. Lifting $w\bmod2$ (a series in $t^8$), $w^4$ is a series in $t^8$ mod 8, so $w\equiv1/F(t^4w^4)$ is a series in $t^4$ mod 4. The same step with $(1-x)^8\equiv(1-x^2)^4\pmod8$ gives $t\equiv q\cdot(\text{series in }q^2)\pmod8$. $\blacksquare$ Checked to $n=200$ [C].

**Theorem 18 (Lucas-type factorization of $u_j(s)\bmod p$).** Let $\alpha(t)=A^{-1}$ written in $t$, and $\rho(t)=\sum u_j(0)t^j$. For a prime $p$ and $s\ge0$ with base-$p$ digits $s=\sum_k s_kp^k$,
$$\sum_{j\ge1}u_j(s)\,t^j\equiv\rho(t)\prod_{k\ge0}\alpha\big(t^{p^k}\big)^{s_k}\pmod p .$$
For negative $s$ use the $p$-adic digits; only $k$ with $p^k\le j-1$ affect $t^j$. Coefficientwise,
$$u_j(s)\equiv\sum_{j_0+\sum_kp^km_k=j}u_{j_0}(0)\prod_k[t^{m_k}]\alpha^{s_k}\pmod p .$$

*Proof.* $A^{-s}=\prod_k(A^{-p^k})^{s_k}$ and $A(q)^{p^k}\equiv A(q^{p^k})$; then $A^{-1}(q^{p^k})=\alpha(t(q^{p^k}))\equiv\alpha(t)^{p^k}\equiv\alpha(t^{p^k})$ over $\mathbb F_p$. $\blacksquare$

Checked against direct $u_j(s)$ for $p\in\{3,5,7,11,13\}$, $-30\le s<60$, $j\le40$: 0 mismatches [C]. Theorem 11 is the corollary that only digits below $p^{\lfloor\log_p(j-1)\rfloor+1}$ enter.

---

## 16. The mock-theta bridge (gate b) [P; C]

**Where gate (b) was looked for.** "Transduction, Resolved" itself was not found. The searches covered Theory-of-the-One on `main` (9adefc0) and on `claude/focused-maxwell-me2fw6` (795b5c9), grepping every `.md`, `.tex`, `.lean`, `.py` and `.json` file for "gate (b)", "gate b" and "gate" within 60 characters of "bridge"; no hit defines it. They also covered `.agents/skills/cram-mock-theta-bridge` (SKILL.md, references/proof-map.md, references/replay.md), `foundations/profinite_bridge/2026-11-20` (The Profinite Bridge, section 5 "A Fourier bridge for the series themselves") and the indexed past sessions. So the gate below is stated from the bridge's own record. That statement is my formulation.

**The bridge as recorded.** The profinite bridge (20 Nov 2026) joins the K readout to a series' residue packets. A degree's class mod $b$ is read from its own written state through the star lift: $\kappa=((s-r)\bmod A)\cdot u\bmod A$ with $A=M+1$, $u=-1$, then transduced to $b$. Coefficients are binned by that class, and the finite root evaluation $\sum_{n<N}a_n\zeta^n=\sum_cP_c\zeta^c$ ($\zeta^b=1$, $b$ readable) holds packetwise. The phase controls are $b=10,22,24,34,44$.

**Gate (b), stated.** The universal cascade reaches the bridge when:
- (b1) the cascade lines extend to the weight-½ line where Ramanujan's mock theta functions live, with integer data;
- (b2) a line's coefficients, computed residue-native and read through the star lift on the intact Safe Basis, enter the bridge's packets and its finite root evaluation exactly;
- (b3) the cascade separates modular lines from mock ones by its tail.

**(b1) [P].** By the integrality correction of section 3, $u_j(s)\in\mathbb Z$ exactly for $s\in\tfrac12\mathbb Z$. At $s=\tfrac12$, $u_j(\tfrac12)=[t^j]\,q\,\theta^{-1}$, and the line of any $F\in\mathbb Z[[q]]$ is $k_n(F)=[t^n]\,\theta^{-1}F\in\mathbb Z$. For third-order $f(q)=\sum q^{n^2}/(-q;q)_n^2$:
$$k(f)=(1,-1,-24,-849,-35539,-1633971,-79756307,\dots).$$
Other checks: $u_j(s)$ is integral at $s=\pm\tfrac12,\pm\tfrac32,\tfrac52,\tfrac92$ for $j\le60$, and the polynomial form at $s=\tfrac12$ equals the direct $\theta^{-1}$ line for $j\le30$ [C]. The class-number line $s=\tfrac32$ has $d=0$, so $\theta^3$ is pure Eisenstein. There $r_3(n)=12(H(4n)-2H(n))$ for all $n<400$ [C], and $\sum H(n)q^n$ is Zagier's weight-3/2 mock modular form with shadow $\theta=A^{1/2}$.

**(b2) [C] — run on CRAM, residue-native** (`scripts/gate_b.py`, `outputs/gate_b_cram.json`). The contract is `cram_contract.py`, copied verbatim from the Collected Papers record (sha256 8d52b69b…). Setup:
- Primary $S_6$, $M=30030$, intact.
- Sisters: the record's ten (1650, 1078, 242, 4862, 15202, 9614, 792, 2750, 7546, 2662), plus 60061 $=2M+1=17\cdot3533$ for the order-34 phase.
- The star pair 30031/30029 and the star rung for the declared bound $2^{8N+40}$ (287 digits). That makes 17 trays, each computing the line with its own modulus.

The four negative controls pass first: T05 and T08b refused, O8 refused, and T03f catches 6390 of 6390 mutants. Results for $N=120$:

| Line | Coefficient reads (11 targets) | Boundary reads | Degree classes read (5 phases) | Packets read | Root evaluations |
|---|---|---|---|---|---|
| $f$ on the $s=\tfrac12$ line | 1320/1320 | 120/120 | 600/600 | 134/134 | 5/5 |
| Ramanujan $s=9$ line (Table VI scale) | 1320/1320 | 120/120 | 600/600 | 134/134 | 5/5 |
| cascade $u_j(\tfrac12)$ | 1320/1320 | 120/120 | 600/600 | 134/134 | 5/5 |

The targets are 2, 3, 4, 5, 7, 8, 11, 13, 17, 25 and 121. Each degree's class mod 10, 22, 24, 34 and 44 is read from that degree's own written state. Packets are summed tray by tray, each tray adding its own residues, and read through the contract. Root evaluations are compared in $\mathbb Z[\zeta_b]$ reduced mod $\Phi_b$, direct against packets.

**(b3) [P; C].**
- **Modular lines stop.** The $s=9$ line read on CRAM is $(24416,-256)$ followed by 117 zeros through $n=119$, as Theorem 15 requires.
- **Mock lines never stop. Theorem 19.** For every $D$ there is $n>D$ with $k_n(f)\ne0$. *Proof.* If $k_n(f)=0$ for all $n>D$, then $f=\theta\,Q(t)$ with $Q$ a polynomial. That makes $f$ a weakly holomorphic modular form of weight ½ for the theta group (poles allowed only at the cusp where $t$ has its pole). Then the holomorphic part of Zwegers' completion would itself be modular, and the difference, the nonholomorphic Eichler integral, would be modular with nonzero $\xi_{1/2}$-image. That contradicts the nonzero unary shadow (`xiHalf_mockCompletion`, `adapters/MockThetaAnalytic/MockCompletion.lean`) and Bringmann–Ono's theorem that mock theta functions are not weakly holomorphic modular forms. $\blacksquare$ On CRAM, $f$'s line has 109 nonzero coefficients among the 109 indices from 11 to 119.

So the tail test of Theorem 15 is the cascade's own modular-versus-mock detector. A line stops at $d$ exactly when its target is a theta-group cusp form, and it runs on forever for a mock theta function. Both behaviours are read residue-native through the same packets the bridge uses.

## 17. Lean

Both files build under Lean 4.27.0-rc1, the toolchain Theory-of-the-One pins. Receipts are in `lean/receipts/`.

**Core instances, `lean/UniversalCascade.lean` (core Lean 4, no Mathlib).** It defines the truncated series, $A$, $t$, $u_j(s)$, $c_{nj}$, $(L_s^{-1})_{ni}$ and $w_{i,j}$ in exact integers, and closes by `native_decide`:
- Proposition 1 to $O(q^{30})$.
- Theorem 5 at $s=11,17$.
- Theorem 6 at ten values of $s$.
- Theorem 7 at $s=13,15,17$.
- Corollary 7.1.
- Theorem 8 on two pairs.
- Theorem 9 at $s=11$ ($e_1=6144$) and $s=15$ ($e_1=7$).
- The printed $u(11)$ and $u(17)$ vectors.

It compiled on the first build, with no changes. A mutant with one digit of $u_8(11)$ changed is refused. The axioms are `propext`, `Lean.ofReduceBool` and `Lean.trustCompiler`, the last two coming from `native_decide`.

**General forms, `lean/general/` (Mathlib 3bdc7047).** These hold for every truncation size $d$ and every commutative ring:
- **Theorem 8:** `toep_mul`, $T(ab)=T(a)T(b)$; `toep_comm`, the transfer matrices commute; `Lmat_mul`, $L(ab)=T(a)\,L(b)$.
- **Theorem 7 core:** `Lmat_eq_toep_mul_Rmat`, $L=T(A)\cdot R$ whenever $t$ has zero constant term.
- **Theorem 5, every $d$:** `det_Rmat` gives $\det R=1$ when $t=q+O(q^2)$, `det_Lmat` gives $\det L=(\text{constant term of }A)^d$, and `existsUnique_solution` gives exactly one $u$ with $Lu=v$ for every $v$ when $A$ has constant term 1.
- **Theorem 6, q-level core:** `coeff_X_mul_one_add_pow` proves $[q^m]\,q(1+B)^s=\sum_{i<m}\binom si[q^m]\,qB^i$ for every natural $s$. `coeff_X_mul_pow_self` gives the leading coefficient $([q^1]B)^i$.
- **Theorem 9:** `defect_split`.

No `sorry`; the axioms are only `propext`, `Classical.choice` and `Quot.sound`.

Four proof-script fixes were needed before the general file built. Each was off by one: the step was right, but something inside it was missing.
- A `noncomputable` marker on the definitions.
- A natural-number rewrite in the convolution reindexing.
- A natural-number rewrite in the shifted Toeplitz entry.
- An explicit form of two range inclusions.

No statement changed.

**Not written in Lean:** the substitution forms that need `PowerSeries.subst`. These are the all-order uniqueness of the $t$-expansion, the entry formula $(L_s^{-1})_{ni}=[t^n]q^iA^{-s}$ for general $s$, and Theorem 6 for negative and complex $s$. The finite-$d$ forms above cover every coefficient at every order, but not as one power-series identity.

Mathlib's download cache host is not reachable from the container that built this, so the needed Mathlib modules (1,645 jobs) were built from source at the pinned commit.
