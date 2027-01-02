# Dresden bearer, 36/37 and 72/73: phase-lock and lift study

Research note, 1 January 2027. Scope: finite exact residue arithmetic and the existing Dresden/CRAM transposition. Navier–Stokes is outside this study. The six-primary basis remains M=30030; 36, 37, 72, 73, 365, 584 and 1460 are observations/analytical charts, not replacements of the primary modulus. All residues in a comparison must come from the same source and event and use a common epoch.

## Previous sessions located

The previous `maya_four_bearer_winding_bridge.md` records Dresden 25–28, the four-bearer selector and 1460-day lift. `PrimeAtoms_Dresden_StarLift_Mechanics.pdf`, section 5 and 6, records the 36→72 bridge via 584 and the 9360 seam. `CRAM_Dresden_Report_Mining_Cycle_III.md` records 36×37−1=11³ and 3×36²−1=23×13². These are prior-session observations; the new tests below target cross-chart behavior and do not repeat the previous large battery. The previous report's pair-level lift agrees with the direct observations used here.

SLUB Dresden describes a possum-masked carrier and New Year imagery on each of pages 25–28. Susan Milbrath identifies the upper figures as possum gods and describes a burden associated with the old year. These are historical scholarly descriptions; the precise four-port arithmetic map below is a project research model, not an established ancient algorithm. Sources: https://www.slub-dresden.de/en/explore/manuscripts/the-dresden-maya-codex/content and https://www.instituteofmayastudies.org/wp-content/uploads/simple-file-list/Newsletters/2022_issues/IMS_2022_06.pdf.

## 1. Adjacent stars and sign

For M>0 and X integer, r=X mod M and s=X mod (M+1), so K=floor(X/M) satisfies K mod (M+1)=(r−s) mod (M+1). Its negative class is (s−r) mod (M+1). This is signed residue information, not exact unbounded K without extra precision/window.

The centered six-pointed star numbers are S(n)=6n(n−1)+1. For n=2,3,4: 13,37,73; shells S(n)−1 are 12,36,72. Thus 72/73 is the next shell/anchor pair after 36/37 in this specific indexing. 71 and 73 are twin primes, but 35 and 37 are not (35=5×7). The numbers 37 and 73 are not themselves a twin-prime pair.

At 36/37, 73≡+1 mod36 and 73≡−1 mod37. Multiplication x↦73x is an involution mod 1332 because 73²≡1 mod1332. If r=x mod36, s=x mod37 and k=(r−s) mod37, then the transformed coordinates are r'=r, s'=−s, k'=(2r−k) mod37. Thus it flips the anchor phase while keeping the shell phase; it does not simply negate k in general.

## 2. A direct two-reading lift into 72/73

With r=x mod36 and t=x mod584, authentic same-source readings satisfy t−r divisible by gcd(36,584)=4. The ring 584 is 8×73. Set

    b = ((t−r)//4) mod2
    u = r+36b
    v = t mod73
    k72 = (u−v) mod73.

Then b is the missing binary phase, u=x mod72, v=x mod73, and k72=floor(x/72) mod73. No scalar source is reconstructed by this read. The direct 584 reading supplies both needed projections. 36 and 584 together distinguish exactly lcm(36,584)=5256=72×73 source classes. The bit is necessary: x and x+36 agree modulo36 but occupy opposite mod72 sheets.

The 37 observation remains separately needed: gcd(5256,37)=1 and 5256≡2 mod37, so x and x+5256 agree on both input readings yet differ on 37. The joint chart period of (36,37,584) is lcm(36,37,584)=194472=37×72×73.

## 3. Four-bearer cycle meets the star chart

On the 20-day selector, 365 advances by 5, giving four positions. Simultaneously 365 advances by 1 modulo13, so the pair closes after 52 years: 52×365=18980. The four-state lift is 1460=4×365. For z=x mod1460, q=z//365 and h=z mod365, q in 0..3; (q+h) mod4 agrees with the phase mod4 seen on 260, 584 and 11960. The assignment of q to a named page needs an epoch anchor.

A four-year step has ring displacements (1460 mod260, mod365, mod584, mod11960)=(160,0,292,1460). Hence the bearer sheet returns, the 365 ring returns, and the 584 ring turns by exactly one half. The second circuit closes both 365 and 584 because 2920=8×365=5×584.

## 4. Cross-chart increment law — new check

Set u=x mod72, v=x mod73, k=(u−v) mod73. For the 584- and 1460-day shifts, write D=a×73 where a is respectively 8 and 20. Then

    c = 1 if u+a≥72 else 0,
    u'=(u+a) mod72,
    v'=v,
    k'=(k+a+c) mod73.

Equivalently floor((x+D)/72)−floor(x/72)=a+c. The source's 73 phase stays fixed because D is a multiple of 73. The ±1 adjustment is the actual carry at the 72 seam. The 37 phase instead advances by −a mod37, since 73≡−1 mod37. As an edge case x=71, a=8 gives u'=7 and k'−k=9; a=20 gives u'=19 and k'−k=21.

## 5. Key negative control: the same 73 is not a reversible multiplier on both charts

In the original 36×37 chart, multiplication by 73 is an involution. In the 72×73 chart it maps the 73 residue to zero. The image contains only 72 of 5256 possible states, not all 5256. Example: x=0 and x=72 differ modulo73 but 73x≡0 mod5256 for both. Thus the old sign-flip action cannot be carried unchanged into the expanded chart while retaining its 73-lane information. This is distinct from translation by 584 or 1460, which is a permutation and keeps the 73 residue fixed. The relationship between a reversible replacement and the original action is an open construction question.

## 6. Exact tests and limits

The companion `bridge_checks.py` tests all 194472 signed source representatives in one full joint period, including 388944 translation instances, authentic-reading phase compatibility, 5256 distinct 36/584 states, both winding carry cases, the 73 involution on 1332 and its 72-state image on 5256. The shift checks include negative source representatives. Observed counts by step and seam carry: 584→172864 no-carry, 21608 carry; 1460→140452 no-carry, 54020 carry. Bit counts are 97236 per sheet. These are exhaustive finite checks plus the elementary identities stated above. The first experimental version mistakenly multiplied the raw 584 residue by the inverse of 8 modulo73; the oracle caught that error. The correct read is simply t mod73, because t itself is the source residue, not a quotient by 8.

This does not establish that Maya scribes intended the model, that all natural periods are exact astronomical constants, that a 36/37 pair is a new contract star, or that fixed finite readings give unrestricted winding precision. No production CRAM harness, Lean formalization, or repository contract change was performed in this study.
