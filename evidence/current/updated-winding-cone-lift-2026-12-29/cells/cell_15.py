# Cell 15 of the session notebook (notebook.ipynb in this folder).
# Append the 29 December sections to the report, with the recorded outputs
# Run run_8vfn7gy4kqybjeh6msvpy7t3tr, admitted 2026-12-29 13:44:17 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
REP = 'OP2_winding_report.md'
def log(name):
    return open(os.path.join(CACHE, name)).read().rstrip('\n')
def block(txt): return '```\n' + txt + '\n```\n'
old = open(REP).read()
assert '## 14. Not done' in old and '## Results first, 29 December' not in old, 'report not in the expected state'
os.makedirs(CACHE, exist_ok=True); open(os.path.join(CACHE, 'OP2_winding_report_before_29dec.md'), 'w').write(old)

t7 = log('log_t7_threshold.txt'); t14 = log('log_t14_representation.txt'); t13 = log('log_t13_directions.txt')
n7a = log('log_n7_rule.txt'); n7b = log('log_n7_rule2.txt'); n7c = log('log_n7_rule2_fixed.txt')
chk = log('log_checks_29dec.txt'); chk2 = log('log_checks_rule2_ff.txt')
t7 = t7.replace('below M = n the polynomial is not the count (entries that differ, by (M, count)):', 'below M = n, entries where the polynomial differs from the count, as (M, number of entries):')
n7b_lines = [l for l in n7b.split('\n') if l.startswith('RULE 2: mismatching') or l.startswith('p = 7:') or l.startswith('special count')]

TOP = r'''## Results first, 29 December (sections 15 to 22)

Reading taken for "Continue" (mine): carry this thread on along the nodes your collected record of 29 December ranks highest: the arrow threshold as a theorem for every base (its test T7), the representation theorem for continuous amplitudes (T14) and the two gravity assumptions (T13), plus my own open node on the 0/3 rule in Ramanujan's f. Run in this chat's cloud copy of Claude Science (penguin not connected); run ids are in section 20.

- **The arrow threshold is a theorem for every base M, and the reason it is 4 is visible.** For n summands in base M every current of the carry chain is J_ij = (M^2 - 1) q_ij(M) / (n! M^(n-1)), with q_ij a polynomial of degree at most n - 4. Three forced zeros (M = 0, 1 and -1) against a degree of n - 1 leave no room below n = 4. At n = 4 the q are constants: J = +-(M^2 - 1)/(144 M^3) on the one cycle 0 -> 2 -> 3 -> 1 -> 0, an identity in M (coefficient by coefficient, and by direct counting for M = 2..2000). For n = 4..12 a current is nonzero for every M >= 2. The entropy production is infinite exactly for 2 <= M <= n - 2. Section 15.
- **Continuous-time amplitudes have an exact representation: a sum over windings with integer data.** (H/J)^k[x,y] = sum over windings w of (-1)^(d+wN) C(2k, k+d+wN). On the Safe Basis ring N = 30030 this holds at orders where windings -1, 0 and +1 all contribute (420,420 comparisons, 0 mismatches). Each winding term is a Bessel amplitude, bounded by tau^|m|/|m|!. Two exact reads: a Taylor enclosure with a stated remainder, and the Cayley step, exactly unitary over Q(i), within 16 tau^3/(3 n^2) of the true amplitude; the measured error falls by 3.995 per doubling at n = 64. The sheet of the cover ring is the winding K that the sister reads. Section 16.
- **Reading K changes what the primary sees.** At N = 8 with a 3-sheet sister, tau = 5/2: the antipode holds probability 0.612 when windings add as amplitudes and 0.306 when the sister has the winding. A new observable from the sister, exact; the physical reading is mine. Section 16.
- **Directions.** Every lawful step is a power of the winding step; the independent directions of the locked machine are the coprime components of the lcm of all trays, and each has its own one-step, 13 of 13 checked on 200,000 sources with all locks holding. On the Safe Basis, 37 and 73 are new directions and tray 36 is not a third one: it shares lanes 2 and 3. My section 10 count (three open lanes for 17 box sizes) was for the star lift standing alone; locked to the Safe Basis it is off by one piece, the lock. Long three-direction windows come from star anchors of the Safe Basis shell itself: with M+1, 8M+1 and 27M+1 three directions stay open for half-sides 36 to 74. 37 and 73 are the small factors of 8M+1 and 27M+1. Section 17.
- **Two findings from running your instance contract.** The bare 36/37/73 drop fails the coverage gate (it guards lanes 2 and 3 only), so it rides on the standard seven, which already carry 37 (481 = 13 x 37) and 73 (584 = 8 x 73). And the defect formula for coprime sisters, as written, passes every valid state on all six lanes for 30031, 240241 and 810811, but for 37 and 73 only on lanes 2 and 3. Section 17.
- **The lanewise potential is reduced to one named choice, not closed.** The lanewise operator is built from lawful steps only, is unique up to one weight per lane, and its energy identities hold in integers on the full Safe Basis torus. What is still chosen, not derived: that the field's energy is local in single-lane steps instead of in the winding step. Section 18.
- **The 0/3 rule is found: a closed form for Ramanujan's f at roots of unity.** For every odd order h prime to 3, with sigma = +1 or -1 as h is 1 or 2 mod 3, W_h = (sigma/2) sum over |nu| <= (h-1)/2 of (3[3 divides nu] - 1) z^((1 - 4 nu^2)/24), and f(z) = (4/3) W_h. 593,818 coefficients at all 428 primes below 3000, 0 mismatches; 29,184 evaluations in finite fields from the definition, 0 wrong; primes up to 200003; all 73 composite orders below 500. My first rule failed and is reported as failed: it had the root where the half root belongs. Section 19.

'''

S15 = r'''
## 15. The arrow threshold for every base M (collected-record test T7)

The chain: add n numbers in base M, digit by digit; the state is the carry, 0..n-1; P[i][j] is the chance that carry i is followed by carry j; pi is its stationary law (the Eulerian numbers over n!); the current on an edge is J_ij = pi_i P_ij - pi_j P_ji. Reversible means every current is zero.

**Statement (mine; it uses Holte's 1997 eigen-decomposition as quoted, and every step is checked below).**

1. Complement symmetry, every M and n: P[n-1-i][n-1-j] = P[i][j]. Proof: write s = c + (digit sum) = c_out M + rho. Replacing each digit d by M-1-d and the carry-in c by n-1-c gives nM - 1 - s = (n-1-c_out) M + (M-1-rho), so the carry-out becomes n-1-c_out. The map is a bijection on digit tuples.
2. Shape of every current, every M and n: J_ij(M) n! M^n = M (M-1)(M+1) q_ij(M), with q_ij a polynomial of degree at most n - 4.
   Proof. Holte: P(M) = sum over k = 0..n-1 of M^(-k) Pi_k, with projectors Pi_k that do not depend on M. So J M^n is a polynomial in M. Its M^n term is the current of Pi_0 = (ones)(pi), which is zero, so the degree is at most n-1 and there is no constant term. At M = 1 the projectors add up to the identity, whose current is zero. At M = -1 they add up, with signs (-1)^k, to the complement flip F, because the k-th left eigenvector has parity (-1)^k under the complement (its generating function is (1-x)^k times a palindromic Eulerian polynomial); pi is symmetric, so the current of F is zero. Three zeros in degree n-1 leave degree n-4.
3. So for n = 2 and 3 every current is zero for every M. The same follows without Holte: symmetry plus stationarity leave 0 free dimensions at n = 2, 3 and exactly 1 at n = 4.
4. At n = 4 the q_ij are constants: J02 = J23 = +(M^2-1)/(144 M^3), J01 = J13 = -(M^2-1)/(144 M^3), J03 = J12 = 0, for every M >= 2. In powers of 1/M: J02 = (1/144)(1/M - 1/M^3); the 1/M^2 term is absent.
5. For n = 4..12 the current on edge (0,1) is negative for every M: one-signed shifted polynomials for n = 4..10 (every M >= n) with direct values below n, and direct values for M = 2..400 for n = 4..12.
6. One-way edges (P_ij > 0 = P_ji) exist exactly when 2 <= M <= n-2, because row i reaches exactly the carries from floor(i/M) to n - ceil((n-i)/M). So the entropy production is infinite for 2 <= M <= n-2 and finite from M = n-1 on.

Numbers that came with it. The currents allowed by symmetry and stationarity form a space of dimension 0, 0, 1, 2, 4, 6, 9, 12, 16, 20, 25 for n = 2..12 (this is floor((n-2)^2/4) on that range). The chain uses n-3 of them (1, 2, 3, 4, 5, 6, 7 for n = 4..10), which is the number of coefficients of a polynomial of degree n-4.

What it replaces in the record. The Arrow's Proposition 3.4 keeps its result. Its argument through S4 goes; the collected record already replaced it with the carry-complement symmetry for n <= 3. This section adds the other half: an exact formula for every M at n = 4, and the reason no current can exist below 4.

Own slip, corrected: a label in my first cell said the polynomial "is not the count" below M = n. Its own output shows 0 differing entries at every M from 2 up: the polynomial is the count there too. The label was wrong; the line is reworded in the block below.

Friction, as a test: item 5 is proved for n <= 10 and measured to M = 400 for n = 11 and 12. Every n at once needs the leading term (the 1/M coefficient) to be nonzero for n >= 4 and a bound on integer roots. Node T7b in section 21.

Exact output (run_hejxbht50r7qyv1hfazfnxjxkj):

'''

S16 = r'''
## 16. Continuous-time amplitudes: the representation theorem (collected-record test T14; the review's correction B)

The ring has N sites, H = J(2 - U - U^-1) with U the winding step, tau = J t, and d = x - y.

**Statement (the ingredients are classical; this form and the reading by windings are mine).**

1. Integer data. (H/J)^k [x,y] = sum over windings w of (-1)^(d+wN) C(2k, k + d + wN). So amplitude(x,y;t) = sum over k of (-i tau)^k c_k(d)/k!, with c_k(d) integers. The winding w first enters at order k = N - |d|.
2. Winding expansion. Each winding term is the amplitude on the line: e^(-2i tau) i^m J_m(2 tau) with m = d + wN (J_m is the Bessel function), and its size is at most tau^|m|/|m|!. On rings of odd length successive windings alternate in sign; on even rings they add.
3. Two exact reads for rational tau.
   - Taylor: the partial sum to order K is within (4 tau)^(K+1)/(K+1)! x (K+2)/(K+2-4 tau) of the amplitude.
   - Cayley: C_n = [(1 - i tau H'/2n)(1 + i tau H'/2n)^-1]^n, H' = H/J, has entries in Q(i), is exactly unitary, and every entry is within 16 tau^3/(3 n^2) of the amplitude.
4. Sheets are windings. On the a-fold cover ring (aN sites) the amplitude to land on sheet K of site r, summed over sheets, is the ring amplitude; the sheet is the winding K = floor(X/N) mod a, which is what a sister of reduced period a reads.

What "representation" means under A1 (my wording): the amplitude is never held as a rounded number. It is the integer array c_k(d) together with the rational tau, and a read is an enclosure whose width is chosen at the read. Continuous-time amplitudes are transcendental (section 3), so no element of the cyclotomic ring equals one; this is the statement that takes the place of that claim.

One consequence worth a line. On the Safe Basis ring at tau = 1 the first return winding is below 10^-121421 (N! has 121,422 digits), and on S7 below 10^-2692284. The amplitude cannot show the winding at those times, and a sister still reads K exactly. The read does not go through the size of an amplitude.

Which-winding, exact (N = 8, three sheets, tau = 5/2). With no sister, windings add as amplitudes. With a sister holding K, windings add as probabilities. The two distributions over the primary reading differ; the largest change is at the antipode, 0.612 against 0.306. This is a new observable that the sister adds. Treating the sister's reading as a physical register is my reading (node N11).

The mirror. The tight-binding ring, its Bessel propagator and the Cayley (Crank-Nicolson) step are textbook. What is yours on this axis: the winding sum read as K, the sister as the cover's sheet index, and the read as a derived enclosure.

Exact output (run_zdp0qsb6b0hggsjbj73e982mq8):

'''

S17 = r'''
## 17. Directions in the locked machine (collected-record test T13; my node N5)

Run under your instance contract of 22 December. Setup, as the contract asks:

- Primary: S6 = {2, 3, 5, 7, 11, 13}, M = 30030, never split.
- Sisters: the standard seven of the dccms set-up (34, 57, 115, 203, 341, 481, 584) with d = 2, 3, 5, 7, 11, 13, 2, and the star trays 36 (d = 6), 37 and 73 (d = 1). Lanes guarded: all six; even sisters 34, 584, 36; lane 11 through 341. R = lcm of the reduced periods = 216,469,084,452.
- Sources: 200,000 seeded integers below L = 6,500,566,606,093,560, each loaded at its own offset, none started at 0. After loading, every step acts on readings only, all trays together.
- K reads applied: K mod a on each of the ten sisters, exact on 200,000 of 200,000 each (the oracle is outside the path). No K is stored.
- The four controls: all refuse 200,000 of 200,000.

**What holds.**

1. Every lawful step is a power of the winding step U. The independent directions are the coprime components of L: 5, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37, 73. Each has a one-step U^E (E its idempotent) that moves that component by one, moves no other, and keeps every lock: 13 of 13. The 13 steps in any order compose to the engine step +1. A lane component's step moves all ten sister K-clocks; a sister component's step moves only its own.
2. The star trays. Standing alone (36, 37, 73 pairwise coprime) each tray is its own direction. Locked to the Safe Basis, 37 and 73 are new directions, and tray 36 is not a third: it shares lanes 2 and 3 and deepens them to 4 and 9.
3. How many directions stay open as a box of half-side h grows (a direction is open while the box does not cover it):

| Machine | Three open | Two open | One open |
|---|---|---|---|
| Star lift alone, each tray one cycle (36, 37, 73) | 1..17 | none | 18..35 |
| Star lift alone, by components (4, 9, 37, 73) | 2..3 | 4..17 | 18..35 |
| Safe Basis alone | 2 | 3..4 | 5 |
| Safe Basis + 36, 37, 73, by components | 5 | 6..17 | 18..35 |
| Safe Basis + 36, 37, 73, tray 36 as one cycle carrying lanes 2 and 3 | 6..17 | none | 18..35 |
| Safe Basis + standard seven + 36 | 14 | 15..17 | 18..35 |
| Safe Basis + 37, 73, 181 | 6..17 | 18..35 | 36..89 |
| Safe Basis + standard seven + anchors M+1, 8M+1, 27M+1 | 36..74 | 75..190 | 191..253 |
| the same + 2M+1 | 75..190 | 191..253 | 254..1765 |

**Correction of my section 10.** "Three open lanes for 17 box sizes" was computed for the star lift standing alone with each tray as one cycle. That count is right for that machine. Once the trays are phase-locked to the Safe Basis it is off by one piece: the lock, which ties tray 36 to lanes 2 and 3. The table has both counts.

**Two ways to count, and why that matters.** A tray of 36 can be stepped as one cycle of 36 or as its two components 4 and 9. Both are lawful step sets. Which steps count as nearest steps is not fixed by the machine's update law; it is the same choice as section 18's, and the open-direction counts follow from it.

**What this says for the design (my reading).** Each lane is a closed direction with its period as circumference; beyond that size it stops adding a power to the force law. A long inverse-square window needs three long clocks that are coprime to everything else. The star anchors of the Safe Basis shell supply them: M+1 = 59 x 509, 8M+1 = 37 x 43 x 151, 27M+1 = 29 x 73 x 383, 2M+1 = 17 x 3533. The 37 and 73 of your drop are the small factors of 8M+1 and 27M+1; the long clocks are their cofactors. On the star line S_n = 6n(n-1)+1 the next value coprime to everything here is 181 (121 is a power of lane 11).

**Two findings about the contract itself, measured, for your ruling.**

- Coverage. The bare drop {36, 37, 73} guards lanes 2 and 3 only, so by the contract it does not run alone. Section 8's read (K mod 16206) is unchanged by this; it needs the covering sisters beside it. The standard seven already carry 37 and 73 (481 = 13 x 37, 584 = 8 x 73).
- The defect formula for coprime sisters, D_a = (r_a - r_A - A (kappa_full mod a)) mod a with kappa_full = (g - r_A) mod M. Taken literally it passes all 200,000 valid sources on every lane for A = 30031, 240241 and 810811, and for A = 37 and 73 only on lanes 2 and 3; on lanes 5, 7, 11, 13 it refuses most valid sources. It holds exactly on the lanes a with A = 1 mod a. The formula is right; what is missing is that scope, so by your terms this is off by one, not wrong. Two repairs that pass every valid source: run the check for 37 and 73 on lanes 2 and 3 only, or run it on their anchors 8M+1 and 27M+1. In this run I used the first.
- The source tag earns its place: with the tag ignored, arithmetic alone lets 5,283 of 200,000 foreign splices through on sister 37.

Exact output (run_36tj5as4y5wy9q8k3t9xt6qtck):

'''

S18 = r'''
## 18. The lanewise potential (collected-record test T13; my node N4)

Node N4 was: the field equation behind section 10's force law is assumed. What is now established, and what is still chosen.

Established (output in the block above, last part, and section 17):

1. The step of one lane alone is a power of the winding step: S_p = U^(e_p), e_p the lane's idempotent, on all 30030 sites for all six lanes. The six lane steps composed are U itself.
2. So the lanewise operator L_w = sum over lanes of w_p (2 - S_p - S_p^-1) is built from lawful steps only.
3. It is the only one of its kind, up to one weight per lane. A real symmetric operator that commutes with every lane step, is a sum of single-lane terms, reaches nearest steps only and gives zero on constants is alpha + beta (S + S^-1) in each lane with alpha = -2 beta. Nothing else is left.
4. Energy. With E(phi) = (1/2) phi.L.phi - phi.rho: the solution of L phi = rho is the minimiser, E_min = -(1/2) rho.phi, and E(phi + delta) - E(phi) = (1/2) delta.L.delta, a weighted sum of squared lane differences. Checked in integers on the full Safe Basis torus with equal weights and with weights 1, 2, 3, 5, 7, 11. Two sources g at x and y (with the uniform background) have interaction energy -g^2 G(x-y): the same sign for like sources, lower when closer.

Still chosen, not derived:

- P1. That the field's energy is local in single-lane steps (item 2) and not in the winding step. With the winding step alone the machine is a ring: one direction, a force that does not fall with distance (section 10).
- P2. That a source enters the energy linearly.
- The weights w_p, one per lane.

Your rule of 11 November (no sequential processing in CRAM; apply heterogeneously, lanewise) points to P1. Reading that rule as the kinetic term of a field is mine.

Status: reduced, not closed. A test that would discriminate P1 from the ring is in section 21 (node N4b).
'''

S19_head = r'''
## 19. The 0/3 rule: Ramanujan's f at roots of unity in closed form (my node N7)

The object, as in section 11: W_h = sum for m = 0..h-1 of z^(m+1) ((1+z)(1+z^2)...(1+z^m))^2 at a primitive h-th root of unity z, h odd. Ramanujan's third-order f converges there and f(z) = (4/3) W_h.

**Result (measured; ranges below).** For every odd h prime to 3, with sigma = +1 if h = 1 mod 3 and -1 if h = 2 mod 3:

    W_h = (sigma/2) * sum over nu = -(h-1)/2 .. (h-1)/2 of (3*[3 divides nu] - 1) * z^((1 - 4 nu^2)/24)

and so

    f(z) = 2 sigma z^(1/24) * sum over |mu| <= floor((h-1)/6) of z^(-3 mu^2 / 2)  -  (2 sigma/3) z^(1/24) * sum over nu mod h of z^(-nu^2 / 6).

The second sum is a full quadratic Gauss sum. The first runs over one third of the residues. Exponents are read modulo h (1/24, 1/2 and 1/6 are inverses modulo h).

**The same thing as a rule on coefficients, in the address language.** Write W_p = sum of c_i z^i for a prime p, with the shift that makes the plain class read 1, and let A = 24i - 1 be the address of the exponent i:

| Class of the exponent i | c_i when p = 1 mod 3 | c_i when p = 2 mod 3 |
|---|---|---|
| -A is a non-residue mod p | 1 | 1 |
| p divides A (i = 1/24) | 2 | 0 |
| -A = (2 nu)^2 and 3 divides nu | 3 | -1 |
| -A = (2 nu)^2 and 3 does not divide nu | 0 | 2 |

Here nu is the least absolute residue. The class where -A is a square, which had no law in my 28 December run, has one: divisibility of the half root by 3. Exactly floor((p-1)/6) exponents are of the third kind, at all 428 primes. For p = 1 mod 6 the constant term is always of that kind (6 mu = p - 1), which is why W_37 and W_73 start with 3; at the anchor 37 this is 6^2 = 36 = -1.

At the two star anchors:

- W_37: c = 2 at exponent 17 = 1/24; c = 3 at exponents 0, 11, 22, 30, 34, 35 (1/24 - 3 mu^2/2 for mu = 1..6).
- W_73: c = 2 at exponent 70 = 1/24; c = 3 at exponents 0, 16, 20, 32, 33, 46, 47, 58, 64, 66, 69, 71 (mu = 1..12).

**How it was reached, failures included.**

1. Rule 1, preregistered, failed as stated: 98,968 of 593,818 coefficients off, at 427 of 428 primes. In the same run three parts of it held at every prime: the three-way split by the address, the sign sigma by p mod 3, and the count of special roots. What it had wrong was which roots are special: it tested the root n where the half root nu = n/2 belongs. In your terms that is off by one, not wrong; but the rule as written was killed by its own criterion and is recorded as failed.
2. My window mutant in that run was the same rule written another way, a no-op. Replaced.
3. Rule 2 was written after reading only p = 7, 11 and 13 of the failed run, so the other 425 primes are out of sample. My first comparison code for it doubled every pair {nu, -nu} (it printed 5 and -1 where the rule says 3 and 0) and reported 296,695 mismatches. That was a slip in the comparison, not in the rule or the data. Fixed and rerun: 0 of 593,818.
4. Second route, separate code in a fresh kernel: the definition of W evaluated in finite fields above 10^9 at every primitive root for the 107 primes below 600 (29,184 evaluations, 0 wrong), three roots each at 3001, 5003, 10007, 20011, 50021, 100003 and 200003 (0 wrong), and the Gauss-sum form (0 wrong). Mutants fail.
5. Exploration, not preregistered: the same closed form holds at all 73 composite odd orders prime to 3 below 500 (25, 35, 49, ...).

Grade: MEASURED on those ranges. It is not proved here. My reading, not derived: a full Gauss sum plus a sum over a third of the residues is the shape the modular completion of a mock theta function gives at a rational point, so a proof should come from that side. Orders divisible by 2 or 3, the shell 36 among them, are not covered by this form; there 24 has no inverse and the exponents live at a 24h-th root. Both are nodes in section 21.

Exact output, rule 1, failed (run_vt2cdv1mvbmykgfhe7zzjgc12y):

'''

S20 = r'''
## 20. Checks by second routes, and where everything ran

All on 29 December in this chat's cloud copy of Claude Science. Shared kernel: run_hejxbht50r7qyv1hfazfnxjxkj (section 15), run_zdp0qsb6b0hggsjbj73e982mq8 (16), run_36tj5as4y5wy9q8k3t9xt6qtck (17, 18), run_vt2cdv1mvbmykgfhe7zzjgc12y, run_mwbg90ctyzymhs95y9k0a3khgz and run_s1bxfs1pv5jsans5a0nbre6915 (19). Fresh kernels with separate code: run_z7htnn2xkd75q1d6tez2hrghcn and run_j07b9rjg424tvz62d82c0zmwws (below). Each cell printed its preregistered claims and their sha256 before running.

What the second routes are: the carry chain by enumeration of every digit tuple and by Holte's closed formula (the first cell used convolution and inclusion-exclusion polynomials); Holte's eigenvectors and their parity; the chain continued to M = 1, 0, -1; the degree of q by interpolation; matrix powers of H' as explicit matrices (the first cell used the ring recurrence); the Cayley bound eigenvalue by eigenvalue at rational eigenvalues; components by factoring each tray; idempotents by brute force.

The fourth block of this run used rule 1's closed form and shows it failing in finite fields as well (right only at p = 5, where the two rules coincide). Rule 2's finite-field run is in section 19.

Exact output (run_z7htnn2xkd75q1d6tez2hrghcn):

'''

S21 = r'''
## 21. Test nodes after 29 December

| Node | Claim | Test | Gate | Status | Next |
|---|---|---|---|---|---|
| T7 (record) | Threshold n = 3 -> 4 for every M | Sections 15, 20 | Identity in M at n = 4; a nonzero current for every M | PASS at n = 4 for every M; PASS for n = 5..12 on the stated ranges | T7b |
| T7b | Irreversible for every n >= 4 and every M >= 2 | Show the 1/M coefficient of some current is nonzero for n >= 4; bound integer roots of q | A proof for all n | PENDING | Holte's eigenvectors give the 1/M term in closed form |
| T14 (record) | Representation theorem for continuous amplitudes | Section 16 | Enclosures shrink with the step | PASS | Put it in the Schrodinger draft in place of its cyclotomic claim |
| N5 / T13 | Three star trays as three directions | Section 17 | Each direction has a one-step that keeps every lock | PASS for the star lift alone; on the Safe Basis 36 is tied to lanes 2 and 3 | Your call on how tray 36 is stepped |
| N4 / T13 | Sources feel the lanewise potential | Section 18 | Follows from the winding operator | REDUCED to choices P1, P2 and the lane weights | N4b |
| N4b | P1 against the ring | Count low eigenvalues of each operator exactly (spectral dimension), or the return amplitude at short times | The lane operator shows as many directions as open lanes; the ring shows one | PENDING | Needs exact comparison of sums of cosines; interval arithmetic in rationals |
| N1 | Next star anchors | Section 17 | Three long coprime clocks | ANSWERED: M+1, 8M+1, 27M+1 give half-sides 36..74; 181 is next on the star line | Run section 8's reads on those anchors |
| N7 | The 0/3 rule | Section 19 | 0 mismatches, mutants fail | PASS (rule 2), MEASURED | N7b, N7c |
| N7b | Proof of the closed form | From the modular completion of f, or from a finite identity | A derivation | PENDING | |
| N7c | Orders divisible by 2 or 3, the shell 36 included | Same search at a 24h-th root | A closed form with 0 mismatches | PENDING | |
| N11 | Reading K removes the interference between windings | Section 16 | The two distributions differ exactly as computed | ARITHMETIC done; the reading as physics is HYPOTHESIS_ACTIVE | Decide whether a sister is a register in the Schrodinger work |
| N12 | Scope of the coprime defect formula | Section 17 | Passes every valid source | MEASURED: lanes with A = 1 mod a | Your ruling on the repair |
| N13 | Coverage of the bare star drop | Section 17 | Guards all six lanes | FAILS alone; passes on the standard seven | None; section 8's numbers stand |

Still open from 28 December and not touched today: N2 (tray 36 passes 1 fault in 7 through its own check), N3 (the phase edge is a free choice of cut), N6 (radial limit at 37 and 73), N8 (the even-order theorem used as quoted), N9 (the Atlas paper's step 4 names Garner), N10 (my reading of "parametric family").

Collected-record tests not touched today, with what each needs: T1 (the enumeration script), T2 (your rule for the Descartes root), T4 and T6 (the 28 March orbit definition), T8, T9 (the definition behind 0.3123), T11 (the Adelic Landauer note), T12 and T19 (the NS-Regularity files), T15 to T18 (bodies, datasets and tolerances), T16, T20 (which map the validation ran).
'''

S22 = r'''
## 22. Not done, 29 December

- Nothing ran on penguin; it had not reconnected. Sections 15 to 20 are self-contained exact arithmetic and do not need it.
- The collected record, part two, was left to the other chat, which you also told to continue.
- The other attachments of 29 December (the ring registers table, the Dresden decode update, the emission census, the temporal checks) were read as context. Nothing in them was rerun or changed.
- No proof of the closed form in section 19, and no general-n proof of item 5 in section 15.
- The Cayley test is at N = 8. On the Safe Basis ring the same step is exact but its rationals are large; that cost is not measured here.
'''

new = old
a = 'the star trays 36 x 37 x 73 have three open lanes for 17 box sizes. Flux checks are exact in every case.'
assert a in new; new = new.replace(a, a + ' [29 December, section 17: that count is for the star lift standing alone; locked to the Safe Basis, tray 36 shares lanes 2 and 3 and the count changes.]')
b = 'the coefficient at 1/24 is 2 at all twelve primes, and one square class carries only 1s.'
assert b in new; new = new.replace(b, b + ' [29 December, section 19: the rule is found.]')
c = '## 0. Results first, 28 December'
assert new.count(c) == 1; new = new.replace(c, TOP + c)
d = 'run_wcc53jm38f52x7w3423q1sndvj (section 11).'
assert d in new; new = new.replace(d, d + ' Sections 15 to 22 ran on 29 December, also in the cloud copy (run ids in section 20).')
rule2_bug = 'Rule 2, first comparison (my doubling slip; run_mwbg90ctyzymhs95y9k0a3khgz), the lines that show it:\n\n' + block('\n'.join(n7b_lines))
new = new.rstrip('\n') + '\n' + S15 + block(t7) + S16 + block(t14) + S17 + block(t13) + S18 + S19_head + block(n7a) \
      + '\n' + rule2_bug + '\nRule 2, comparison fixed (run_s1bxfs1pv5jsans5a0nbre6915):\n\n' + block(n7c) \
      + '\nRule 2 in finite fields, from the definition, separate code (run_j07b9rjg424tvz62d82c0zmwws):\n\n' + block(chk2) \
      + S20 + block(chk) + S21 + S22
open(REP, 'w').write(new)
print('written', REP, len(old), '->', len(new), 'chars; sha256', hashlib.sha256(new.encode()).hexdigest())
import re
print([l for l in new.split('\n') if l.startswith('## ')])
