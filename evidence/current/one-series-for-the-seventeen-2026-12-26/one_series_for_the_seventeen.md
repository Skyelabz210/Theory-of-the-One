# One series for the seventeen: tested against the laws register (public edition)

26 December 2026. Exact integers and exact root-of-unity arithmetic only; no floating point on any path except one labelled baseline line in the first run (noted where it appears; that line belongs to the held-back chart run, so it is not in this edition).

**Public edition.** The chart-specific parts of the full record (section 3.8's run at the chart's own values, the app coordinates in section 2, node T7, and the chart-value table of the log) derive from the researcher's birth data and are held back from this repository. What remains is every result that does not depend on them. The full record stays with the researcher.

## 0. Result

**Yes. One two-variable series gives all seventeen.** In the repository's own notation (radial review, "The rank and crank at the shadow prime 11"):

    R(w; q) = sum q^(n^2) / prod_{j<=n} (1 - w q^j)(1 - q^j/w)
    g(x; q) = sum q^(n(n+1)) / prod_{j=0..n} (1 - x q^j) prod_{j=1..n+1} (1 - q^j/x)        R(w; q) = (1 - w)(1 + w g(w; q))

- f, phi, chi are R at w = -1, i, e^(i pi/3) with nothing added. psi = q g(q; q^4) with nothing added.
- Each of the ten order-5 series and the three order-7 series is: a constant (0, 1 or 2) + c q^s g(q^a; q^m) + **one** infinite product whose exponents repeat (period 5, 7 or 10). Table in section 3.2.
- What this does to the register (document of 19 December): the offsets of law L1 come out of one formula on the index (15 of 15), the pairs of L5, L6, C2 are one rule (42 of 42), the order-5 gap of X6 closes (two relations found), node D2 passes both of its gates here (60,001 and 480,001 terms, both lanes), and one pair of laws that the register does not list appears and holds at 70 of 70 cases on q^1,400,000 in both lanes.
- What it does not do: the closure laws belong to the whole series. On q^1,400,000 the piece from the one series obeys a family's laws alone at 22 of 35 primes (family A), 21 of 35 (B), 16 of 34 (G); at the other primes only the sum obeys them. Which primes: section 3.6.

## 1. What other sessions already hold (searched, not redone)

| Check | Where | State there |
|---|---|---|
| R at w = -1, i, e^(i pi/3) equals f, phi, chi | chat "Long" (18 to 19 Dec; link private to his account, left out) | n <= 1000, exact |
| rank modulo 7 against the order-7 series (four relations) | same chat, with an independent agent run | about 285 terms each |
| rank modulo 5 against order 5 | same chat, agent "rank5_order5"; register X6 | "no hit" |
| chi0 = 2 F0 - phi0(-q); q chi1 = 2 q F1 + phi1(-q) | same chat (film script and report) | "checked to two thousand" |
| closure laws at l = 5, 7, 11, 13 on exact integer series | chat "CRAM residue space skill" (25 Dec; link private to his account, left out) | gates of the bundle |
| f + b = 2 phi(-q), f + 4 psi(-q) = b | same bundle, gate G32 | coefficient identities |
| **all seventeen as one series** | no session found | not done before today |

Searches run across all chats outside projects: "universal mock theta function g3 seventeen", "universal series all seventeen mock theta one series", "D7 one action Hecke double sum closure laws derived", "D2 faster chi0 chi1 identity generator", "mock theta conjectures Hickerson theta quotient g(q,q^5) verified exact integers", "Appell-Lerch universal function specializations seventeen series checked", and inside the three December chats.

## 2. Setup

- Series: integer coefficients built term by term (each term from the one before by a shift and one, two or three passes). Windows: q^200 for the identity table, q^12000 for the closure laws (chi0, chi1 there by the relation of section 3.5), q^80 in two variables for the identity of the two forms.
- Lanes of the register for node D2: primes 2147145001 and 2147024881, C program, integers modulo the prime.
- Roots: exact arithmetic in the field of the root, rational coefficients.
- Contract module as written (Theory-of-the-One AGENTS.md): primary 2, 3, 5, 7, 11, 13 (M = 30,030), extension lanes 17, 19, sisters 34, 57, 115, 203, 341, 481. The chart run that used it is held back.
- Names: G0, G1, G2 are the order-7 series, as in the register. Q:X is (q;q) times X.

## 3. Results

### 3.1 The two forms are one series

    R(w; q) against (1 - w)(1 + w g(w; q)), every power of q up to 80 and every power of w: 6244 nonzero coefficients compared, 0 differ

### 3.2 The seventeen from the one series (every power of q up to 200)

    f(q) = 2 - 2 g(-1; q): 0 of 201 differ
    psi(q) = q g(q; q^4): 0 of 201 differ
    phi(q) = R(i; q), chi(q) = R(e^(i pi/3); q): factor by factor
    2 phi(-q) - f(q) = theta4(q)/(-q;q): 0 differ;  f(q) + 4 psi(-q) = the same product: 0 differ;  4 chi(q) - f(q) = 3 theta4(q^3)^2/(q;q): 0 differ

The last line is from the 1920 letter. It means w = -1 (lane 2) alone reaches all four order-3 series up to a product, so the fourth root that phi and psi use is not needed.

| Series | constant | piece of the one series | product left over: prod (1 - q^n)^e(n), e over one period |
|---|---|---|---|
| f0(q) | 0 | - 2 q^2 g(q^2; q^10) | + prod, period 10: -1, 0, 0, -1, 2, -1, 0, 0, -1, 1 |
| f1(q) | 0 | - 2 q^3 g(q^4; q^10) | + prod, period 10: 0, -1, -1, 0, 2, 0, -1, -1, 0, 1 |
| F0(q) | 1 | + q g(q; q^5) | - q prod, period 10: 0, 0, 0, -1, -1, -1, 0, 0, 0, 1 |
| F1(q) | 0 | + q g(q^2; q^5) | + prod, period 10: 0, -1, 0, 0, -1, 0, 0, -1, 0, 1 |
| phi0(-q) | 0 | - q g(q; q^5) | + prod, period 10: 0, -2, -1, 1, 1, 1, -1, -2, 0, 1 |
| phi1(-q) | 0 | + q^2 g(q^2; q^5) | - q prod, period 10: -1, 1, 0, -2, 1, -2, 0, 1, -1, 1 |
| psi0(q) | 0 | + q^2 g(q^2; q^10) | + q prod, period 10: 1, -1, -1, 0, 0, 0, -1, -1, 1, 1 |
| psi1(q) | 0 | + q^3 g(q^4; q^10) | + prod, period 10: -1, 0, 1, -1, 0, -1, 1, 0, -1, 1 |
| chi0(q) | 2 | + 3 q g(q; q^5) | - prod, period 5: -2, 1, 1, -2, 1 |
| chi1(q) | 0 | + 3 q g(q^2; q^5) | + prod, period 5: 1, -2, -2, 1, 1 |
| G0(q) | 2 | + 2 q g(q; q^7) | - prod, period 7: -1, -1, 1, 1, -1, -1, 1 |
| G1(q) | 0 | + 2 q^2 g(q^2; q^7) | + q prod, period 7: 1, -1, -1, -1, -1, 1, 1 |
| G2(q) | 0 | + 2 q^2 g(q^3; q^7) | + prod, period 7: -1, 1, -1, -1, 1, -1, 1 |

How the table was made: for each series a search over c in +-1, +-2, +-3, shift q^0 to q^4, constant -1 to 2, argument q or -q, and the six (three) arguments of g; a form is accepted only when what is left is a single product with integer exponents that repeat, checked on every coefficient to q^200. f0, f1, psi0, psi1 also have a second form at -q (in the log). Reached: 17 of 17.

Count of distinct pieces behind the seventeen: g(-1; q); g(q; q^4); g(q; q^5), g(q^2; q^5) (the same two as g(q^2; q^10), g(q^4; q^10) by class); g(q; q^7), g(q^2; q^7), g(q^3; q^7).

### 3.3 The register's L1 offsets and its pairs from the index (s, a, m)

    offset of X = 3a(m - a)/(2m) - m/24 - s
    equal: 15 of 15   (the formula was read off the three order-7 rows; the other 12 rows test it)

    f -1/24, psi -1/24, f0 -1/60, psi0 -1/60, f1 11/60, psi1 11/60, F0 -1/120, chi0 -1/120, phi0 -1/120, F1 71/120, chi1 71/120, phi1 -49/120, G0 -1/168, G1 -25/168, G2 47/168

Pairs (L5, L6, C2): with class = a/m (f0, F0, phi0, psi0, chi0: 1/5; f1, F1, phi1, psi1, chi1: 2/5; G0 1/7, G1 2/7, G2 3/7), the rule "class of the source = +- l times class of the target" gives every pair the register lists:

    register pairs that obey the rule: 42 of 42
    pairs the rule allows at l = +-2 mod 5 that the register does not list: F1 -> F0, chi1 -> chi0   (section 3.6)

### 3.4 The rank read on lane 5 against order 5 (register X6 says "no hit")

    N(1,5,5n) - N(0,5,5n) against chi0(n): n = 1..39: 0 differ; at n = 0 the left side is -1 and chi0(0) is 1  (so the series on the left is chi0 - 2)
    2 N(2,5,5n+3) - N(1,5,5n+3) - N(0,5,5n+3) against chi1(n): n = 0..39: 0 differ

Why the earlier scan saw nothing: the first relation is off at n = 0 by the constant 2 of the table above, and the second uses three classes, which a scan of single differences cannot see. X6 for order 5 now has two relations, the same two constants as the form table.

### 3.5 Node D2 (faster chi)

    chi0(q) = 2 F0(q) - phi0(-q),   chi1(q) = 2 F1(q) + phi1(-q)/q
    prime 2147145001  chi0  terms 0..60000: 0 differ (60001 nonzero);  direct 624 ms, by the relation 6 ms
    prime 2147145001  chi1  terms 0..60000: 0 differ (60001 nonzero);  direct 621 ms, by the relation 6 ms
    prime 2147024881  chi0  terms 0..60000: 0 differ (60001 nonzero);  direct 674 ms, by the relation 6 ms
    prime 2147024881  chi1  terms 0..60000: 0 differ (60001 nonzero);  direct 682 ms, by the relation 6 ms
    control, one coefficient of the direct series raised by 1: 1 differ (each of the four)
    Q:chi0 and Q:chi1 by the relation to q^480000: 261 to 284 ms each

Then on 480,001 terms (the register's second gate), direct series against the relation, both lanes:

    prime 2147145001  chi0  terms 0..480000: 0 differ (480001 nonzero);  direct 52697 ms, by the relation 175 ms
    prime 2147145001  chi1  terms 0..480000: 0 differ (480001 nonzero);  direct 53905 ms, by the relation 173 ms
    prime 2147024881  chi0  terms 0..480000: 0 differ (480001 nonzero);  direct 54257 ms, by the relation 211 ms
    prime 2147024881  chi1  terms 0..480000: 0 differ (480001 nonzero);  direct 51058 ms, by the relation 170 ms
    control, one coefficient of the direct series raised by 1: 1 differ (each of the four)
    Q:chi0, Q:chi1 by the relation to q^1400000: 1660 to 1723 ms each

The direct series here is my own program from the definition, not the register's recorded generator. With the relation, chi0 and chi1 no longer stop at the stored window: round 3 of the register says "chi0 and chi1 are not extended (stored window only)"; they now extend to 1,400,000 in under two seconds a lane.

The argument of phi changes to -q; that is why the register's search at one argument found no relation. In the form table: 3 = 2 x 1 - (-1) on g(q; q^5), and 2 = 2 x 1 - 0 on the constants.

### 3.6 The closure laws on the whole series and on its two parts (q^12000, primes 5 to 43)

    whole series: 57 of 57 laws hold on every term;  piece alone: 24 of 57;  piece with its constant: 27 of 57

Where the piece obeys a law alone, the product part obeys it too (it must: the sum does). By family and prime (all laws of the family at that prime, piece with its constant):

    l =  5 G 0 of 3     l =  7 A 4 of 4     l =  7 B 0 of 2     l = 11 A 0 of 4     l = 11 G 3 of 3     l = 13 B 0 of 2     l = 13 G 0 of 3
    l = 17 A 0 of 4     l = 17 B 2 of 2     l = 17 G 0 of 3     l = 19 A 0 of 4     l = 23 A 4 of 4     l = 23 B 2 of 2     l = 23 G 3 of 3
    l = 29 A 4 of 4     l = 37 B 2 of 2     l = 41 G 0 of 3     l = 43 B 0 of 2     l = 43 G 3 of 3

Claude's reading, made from l <= 17 before the larger primes were run: family A closes apart when l = 5 or 7 mod 8, family G when l = 3 mod 4. New primes that agree on this window: A 3 of 3 (19, 23, 29), G 3 of 3 (23, 41, 43). Family B: apart at 17, 23, 37, together only at 7, 13, 43; no reading.

**The same on the register's own window: q^1,400,000, lanes 2147145001 and 2147024881, all 66 primes from 5 to 337** (run n11; series from gen_q_series.c; Q:f0 and Q:f1 equal the double sums of 3.7 on all 1,400,001 coefficients in both lanes).

    control, whole series:  family A: 140 of 140 hold on every term in both lanes;  family B: 70 of 70;  family G: 102 of 102;  laws that fail somewhere: none
    family A, 35 primes: every law closes apart (22): 7, 23, 29, 47, 59, 61, 97, 101, 103, 109, 127, 131, 149, 167, 181, 223, 229, 233, 257, 263, 269, 313
                         no law closes apart (13): 11, 17, 19, 73, 113, 137, 139, 179, 193, 211, 251, 331, 337;   some do: none
    family B, 35 primes: every law closes apart (21): 17, 23, 37, 47, 53, 73, 83, 103, 107, 113, 127, 137, 167, 173, 197, 227, 233, 257, 263, 293, 317
                         no law closes apart (14): 7, 13, 43, 67, 97, 157, 163, 193, 223, 277, 283, 307, 313, 337;   some do: none
    family G, 34 primes: every law closes apart (16): 11, 23, 43, 67, 71, 79, 107, 127, 151, 163, 179, 191, 211, 239, 263, 331
                         no law closes apart (18): 5, 13, 17, 41, 61, 73, 89, 97, 101, 157, 173, 181, 229, 241, 257, 269, 293, 313;   some do: none
    fewest terms at a prime: 13; fewest nonzero: 5

How the reading did:

- Family G (l = 3 mod 4): 30 of 30 primes above 17. It stands.
- Family A (l = 5 or 7 mod 8): 26 of 32 primes above 17. Incomplete, not wrong in direction: every prime that is 5 or 7 mod 8 does close apart, and six more do too: 59, 97, 131, 233, 257, 313. Each of those six is x^2 + 2y^2 with 5 dividing x or y (59 = 3^2 + 2x5^2, 97 = 5^2 + 2x6^2, 131 = 9^2 + 2x5^2, 233 = 15^2 + 2x2^2, 257 = 15^2 + 2x4^2, 313 = 5^2 + 2x12^2). The corrected rule, found after seeing the data: **the parts close apart unless l = x^2 + 2y^2 with 5 dividing neither x nor y**: 22 of 22 and 13 of 13.
- Family B: no single quadratic character of the 75 with |d| <= 120 sorts the 35 primes. A scan of every discriminant from -3 to -3000 by the class of quadratic forms that represents l finds three that sort every prime (-300, -1200, -2700, the last two multiples of the first): **the parts close apart unless l = 7x^2 + 6xy + 12y^2** (discriminant -300); apart when l = 2 mod 3 or l = 3x^2 + 25y^2. Found after seeing the data.
- The same scan returns -200 for family A (apart: -2 is not a square modulo l, or l = x^2 + 50y^2, or l = 2x^2 + 25y^2; together: l = 3x^2 + 2xy + 17y^2 or 6x^2 + 4xy + 9y^2) and -4 for family G.

So the product parts sit over -8 (family A), -3 (family B) and -4 (family G). These are the three characters the register already has in order 3: (-2/l) is the sign of psi (T1), l = 1 mod 4 is where f's relation exists (T3), and -3 is the shadow character of f (X1).

**The pair the register does not list.** With the constant of the form taken off the target:

    Q:F1(l^2 n + r)   = -eps5(l) (Q:F0(n)   - (q;q)(n))        r = (l^2 - 19)/30
    Q:chi1(l^2 n + r) = -eps5(l) (Q:chi0(n) - 2 (q;q)(n))

    l =  7: 245 terms (114 and 154 nonzero)   l = 13: 71 terms (39, 49)   l = 17: 42 terms (22, 30)
    l = 23: 23 terms (10, 17)                 l = 37: 9 terms (5, 8)      l = 43: 7 terms (4, 6)
    holds at 12 of 12 (prime, pair) cases; controls (other sign; constant left on; both; constant off by one) hold: 0 of 4 in every case

On q^1,400,000 in both lanes, every prime with (5/l) = -1 from 7 to 337 (35 primes):

    l =   7: 28572 terms (10816 and 14049 nonzero)     l =  13: 8284 terms (3293, 4319)     l =  17: 4845 terms (1955, 2589)     l =  23: 2647 terms (1100, 1459)
    l = 337: 13 terms (7, 11)                          (all 35 primes in laws_long_window_log.txt)
    holds at 70 of 70 (prime, pair) cases, both lanes, every term; fewest nonzero terms in a case: 7
    controls (other sign; constant left on the target; both) that hold: 0 of 210

The sign rule was read from l = 7, 13, 17 in a first run to q^2300 and then held at the other 32 primes. In the register's words: kappa = -1 for F1 -> F0 and chi1 -> chi0, as for f1 -> f0 and psi1 -> psi0, so family B has both directions like family A once the constants 1 and 2 are removed. (q;q) has no nonzero coefficient on the progressions of the listed laws F0 -> F1 (checked at 7, 13, 17), which is why the constant never showed on the source side.

### 3.7 Q:f0 and Q:f1 as signed counts on one form

    Q:f0 = sum_(n >= 0, |j| <= n) (-1)^j (1 - q^(4n+2)) q^(n(5n+1)/2 - j^2): 0 of 12001 coefficients differ
    Q:f1 = sum_(n >= 0, |j| <= n) (-1)^j (1 - q^(2n+1)) q^(n(5n+3)/2 - j^2): 0 of 12001 coefficients differ
    40 N + 1 = (10n + 1)^2 - 10 (2j)^2,   40 N + 9 = (10n + 3)^2 - 10 (2j)^2

The register's offsets d = 1/40 and 9/40 are these constants over 40, and the form is x^2 - 10 y^2, the same 10 as in "family A is present when 10 is not a square modulo l" (L2). This is the starting point for node D7; signs and presence are not derived here.

### 3.8 The one series at roots of unity (the chart run is held back)

The run of the seventeen at the chart's own values (script n9) is not part of this edition. What follows does not depend on it: the two forms of the one series compared at roots of unity, and the sum that stops.

**Through the one series.** The two forms give the same exact sum at roots of unity (11 of 11 cases; w = -1 at orders 1, 3, 5, 7, 11, 13; w = i at 1, 3, 5; w = e^(i pi/3) at 2, 3). The sum that stops,

    U(w; q) = sum q^(n+1) prod_{j<=n} (1 - w q^j)(1 - q^j/w),

read with w and q on one lane p (w = x^a, q = x^reading, x the p-th root) stops on every lane whose reading is not 0:

    number of terms = the smaller of a/reading and -a/reading on the lane: 300 of 300
    value at reading r = the value at reading 1 moved by x -> x^r: 300 of 300
    lane 11, a = 1, reading 1: -(1 - w)(1 - 1/w) U = (1 - x)^2, the value in the repository README: True
    w = 1 at the 11th root equals 43 + 22x + 22x^2 + 22x^3 + 31x^4 + 22x^5 + 33x^6 + 19x^7 + 22x^8 + 7x^9 of the radial review: True

The number of terms is one division on the lane (the lane's own inverse of the reading).

## 4. Friction, as tests

| Node | Claim | Test | Pass / fail | Status |
|---|---|---|---|---|
| T1 | The 13 product forms of 3.2 | Same check to q^2000 on the stored exact series | every coefficient equal / first differing n | PASS to q^200 here |
| T2 | F1 -> F0 - (q;q) and chi1 -> chi0 - 2(q;q), sign -eps5(l) | Both lanes to 1,400,000, every prime with (5/l) = -1 up to 337 | holds on every term / a first failing n makes it a prefix relation | PASS, 70 of 70, on arrays built here in the register's two lanes; next: the stored arrays, and 4,000,000 |
| T3 | When the piece and the product part close apart | Long window, all primes to 337 | all agree / list the misses | G: PASS 30 of 30 new primes. A: my reading incomplete (26 of 32), corrected rule fits 35 of 35 after the fact. B: rule found after the fact, 35 of 35. Next: both fitted rules on primes above 337 (needs q^4,000,000) |
| T4 | D2 against the present generator | Rows Q:chi0, Q:chi1 of ser_P_480000.bin against the output of d2_chi_by_relation.c | equal / first differing n | PASS against my own direct series at 60,001 and 480,001 terms, both lanes; the stored arrays are not on this machine |
| T5 | A companion term for each of the fourteen (the bundle's open statement 3) | Split R at w = 5th and 7th roots by residue class of n into the order-5 and order-7 series (3.4 gives two of the splits) and carry U across | each radial limit as a sum that stops, checked at orders 5, 7 by a labelled baseline / which series resists | NOT RUN |
| T6 | Order 3 needs a fourth root for phi, psi (4 = 2^2 is no lane) | The letter's relations to f | 0 differ | PASS (3.2): w = -1 reaches all four |
| T7 | The bare integers are blind on lanes 2, 3, 5 | Chart-specific: the instant stated to the second | readings nonzero on 3, 5 / still 0 | HELD BACK (not in this edition) |
| T8 | Signs L7, L8 and presence L2 to L4 from one action (D7) | From the double sums of 3.7: the map on (n, j) at an inert prime, pair, r, t and sign | reproduces L5 to L8 with no fitted constant / first mismatch | NOT RUN; 3.7 is its first step |

## 5. Files

- logs/one_series_log.txt (run n10, sections 1 to 8 with the chart-value table removed)
- logs/d2_chi_two_lanes_log.txt, d2_chi_two_lanes_480000_log.txt, laws_long_window_log.txt (run n11, the register window)
- scripts/: n10_one_series_for_all.py, n11_laws_on_the_long_window.py, mt_fields.py, d2_chi_by_relation.c, gen_q_series.c. n10 loads the chart module and its input files at its last section; those two files are held back, so the last section does not run from this copy.

Names from the literature, for the record only: g is called the universal mock theta function g3 (Hickerson; Gordon and McIntosh); the forms of 3.2 for order 5 are the mock theta conjectures; 3.4 is their statement in ranks. Every line above is from a run here.
