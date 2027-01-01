# N9b prereg: Phase 9.1-9.3, operator atlas and subcriticality, blindness removal (T30, T30b) and Ramanujan cascade defect recovery, Holte carry-chain observer

Owner of the program: Anthony Diaz. Repo (read only): /home/user/Theory-of-the-One @ 4f1ea6198712233ea602472cf4925887bbb9adc7.
Scratch root S = /tmp/claude-0/s/331309591101/scratchpad. Brief: S/work/briefs/N9b.md. Spec: S/work/TESTSPEC.md.
Source statements: section 5, Phase 9 items 1 to 3, of S/uploads_txt/2b252e83-5th_operator_dec_30.txt (lines 449 to 466), and section 3 of the same file (lines 192 to 262) for the law names.

## 0. Frame

Run kind: **offline exact-integer batch (not a CRAM run)**. The script does pure arithmetic over residues, series and rational chains. It never builds a Config or State of the corrected contract (AGENTS.md reference module), so the contract preflight and the four contract controls (T05, T08b, O8, T03f) are not run and none is printed. The Safe Basis S6 = {2,3,5,7,11,13}, M = 30,030, is used only as the list of moduli the statements name. It is closed; every "drop a lane" line below is a negative control that shows what a lane carries, never a candidate basis.
The repo's historical kernel evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_4.py is imported read-only from the scratch clone S/replay/repo, only as the source implementation of the 12 operators (dispatch_lane, EmissionLedger, ALPHABET_12). My own operator table is written independently and compared with it. Nothing in that file is edited.
Rules observed in run.py: no floats, no random module, no logarithm, no Garner, mixed radix or DynCRT code, no Fermat inverse used as an inverse (the power x^(p-2) appears only as the named polynomial whose degree is tested, written with the ** operator and a variable exponent, and every runtime inverse is extended Euclid), no stored K, epoch or rollover counters. Nothing is sampled: every sweep is exhaustive on the window printed for it, and the run is deterministic.

Ledger friction, stated once: the test ids T11 to T49 cited in the doc (T11 to T14, T15, T15e, T16 to T20r, T17c, T30, T30b, T33, T46, ...) belong to a notebook ledger (CRAM_Developer_Architect_Guide_v9_1.md and the NINE65_v7 notebook) that is not in this repository. The statements themselves are tested.

## 1. Search record (what exists where; verified by the script by path existence and sha256 where it is a file)

- Operator atlas: kernel files evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_{1,2,3,4}.py and the copies under ramanujan-mock-theta-2026-12-13/cram_skill_v2/kernel/ (ALPHABET_12, dispatch_lane, EmissionLedger kinds LaneLocal, RepresentativeLoss, Undefined(passthrough), Materialization). cram_skill_v2/REPORT.md line 36 corrects the skill text: squaring is 2-to-1, not bijective. Uploads: d55a71ce-5th_2.txt lines 78 to 92 (lane table, "rho(B5) = min(B5) = 3 ... deg <= 2 < 3"), 8471fae9-Off_by_one.txt lines 217 to 262 (carry operator C, T11 degrees 2,4,6,10,12; Sqr 2-to-1, (p+1)/2 values, "7/13 mod 13, 19/37 mod 37, verified in T12"), 2b252e83 lines 335 to 340 (Drop Lane 3 removes the rho(B5) = 3 floor). No repo hit for "D_poly", "I_poly", "subcritical", "248,832", "2,985,984".
- Check-lane blindness: repo evidence/current/cram-research-cycle/f05/ (README.md, PROOF.md, check_exact.py, receipts/exact-controls.log) defines the single-lane replacement model on the full window and prints 1,051,050 attempts. Uploads: 8471fae9 lines 371 to 381 (T30 "10,510,500 checks", T30b, T46), 2b252e83 lines 232 to 243 and 249 to 255. The "bell x2" dataset, the T46 fault set and the ten check moduli behind 10,510,500 are not defined anywhere I can read.
- Ramanujan cascade: repo evidence/current/universal-cascade-2026-12-27/ (REPORT.md, paper/universal_cascade_corrected.md, scripts/{qseries,check_core,check_arith,eisenstein_fit,check_eis_closed}.py, outputs/*.json, lean/UniversalCascade.lean); uploads 4c4150a3-universal_cascade_corrected.txt (byte-identical to b8bfee48-universal_cascade_corrected_2.txt), 2b252e83 lines 192 to 262, d55a71ce lines 270 to 302, 8471fae9 lines 436 to 449. My series code is written independently of scripts/qseries.py.
- Holte carry chain: repo tools/check_compendium_claims.py (A16a to A16k), docs/reviews/2026-12-22-compendium-audit.md, evidence/current/compendium-audit/{claims.json,groupA.txt}, docs/ARCHITECTURE.md line 37. Uploads: 8471fae9 lines 275 to 311, d55a71ce lines 430 to 465, a058e47c-Cram__December_30.txt section 4, e64003ed-Prime_family_forced.txt near line 411. The chain definition IS stated (n independent uniform base-M digits, carry c_{t+1} = floor((c_t + S_t)/M), emitted digit (c_t + S_t) mod M, state space {0..n-1}), so nothing in N9b.4 is blocked on a definition except the ledger tallies.

- Inputs in the resumed container (added 2026-12-30 by the session that resumed this test after the first session stopped at a usage limit, before registration): the upload texts 2b252e83 (5th_operator_dec_30), 8471fae9 (Off_by_one), d55a71ce (5th_2), a058e47c (Cram__December_30), 4c4150a3 and b8bfee48 (universal_cascade_corrected) could not be restored here (their original files were not found in the owner's Drive or the project files); e64003ed (Prime_family_forced) and 76fe3f32 (Working laws) were restored and match the manifest sha256. The search record prints each upload as OK (sha256 equal to work/inputs_manifest.tsv) or BLOCKED(input missing: <name>). No gate below reads an upload: the statements quoted from them above are kept as quoted statements, and the cascade numbers are compared with the repository copies (paper/universal_cascade_corrected.md, scripts/check_core.py). numpy, mpmath and python-flint are not used (they are not installed here); run.py is standard-library Python.

## 2. Definitions fixed before the run (my readings are labelled)

D1 (operators, STATED by the kernel): alphabet A S M D Q N I _ R X Y C. A = a+b, S = a-b, M = a*b, Q = a*a, N = -a, _ = a (all mod p); D(a,b) = a*b^-1 if gcd(b,p) = 1 else Undefined(passthrough) with value a; I(a) = a^-1 if gcd(a,p) = 1 else Undefined(passthrough) with value 0; R = modular square root with branch bit (passthrough value a on a non-residue); X = max(a,b), Y = min(a,b) of the residues in [0,p); C(a) = 1 if 2a >= p else 0. Ledger kinds: Undefined(passthrough) for undefined, RepresentativeLoss for X, Y, C, LaneLocal for the rest.
D2 (reduced polynomial): the unique polynomial of degree <= p-1 in each variable that equals f on F_p (or F_p^2). Degree = total degree. Computed by two independent routes (coefficient formula c_i = -sum_a f(a) a^(p-1-i), c_0 = f(0), and the binomial expansion of sum_a f(a)(1-(x-a)^(p-1))) and verified by evaluation at every point.
D3 (named polynomials, my reading, HYPOTHESIS for the names): D_poly(a,b) = a*b^(p-2); I_poly(x) = x^(p-2). The brief and the doc name no other definition; both are the reduced forms of a*b^-1 and a^-1.
D4 (rho, STATED in d55a71ce line 86): rho(B5) = min(B5) = 3, B5 = {3,5,7,11,13}.
D5 (T30 model, STATED by f05/README.md and check_exact.py): clean code = {(primary word of x, x mod A) : x in [0,M)}; a fault replaces one primary coordinate by any other canonical value; it is MISSED iff the faulty word with the unchanged check value is in the clean code, that is iff the faulty primary address r' (read by table lookup over the 30,030 words, no recombination formula) satisfies r' = x mod A. Attempts = M * sum(p-1) = 30,030 * 35.
D6 (T30b, my natural reading, labelled): a delta d in [1,255] is invisible to a check modulus A iff A divides d.
D7 (cascade, STATED by the paper): A = theta^2, t = q f(q^2)^24 / f(-q)^24 = lambda(1-lambda)/16, c_nj = [q^n] A^s t^j, L_s = (c_nj) unit lower triangular, (L_s^-1)_ni = [t^n] q^i A^-s, u_j(s) = (L_s^-1)_j1, V(n) = [q^n] N_s (theta^(2s) - E_s), N_s = |E_(s-1)|/2 for odd s, d = floor((s-1)/4), R_n = V(n) - sum_{j<=d} c_nj k_j' with k_1' = k_1 + e_1 and k_2'..k_d' derived so that R_2 = ... = R_d = 0. Eisenstein part for odd s: E_s = 1 + (4/E_(s-1)) sum_n (sum_{d|n} chi(d) d^(s-1) + (-1)^((s-1)/2) 2^(s-1) sum_{d|n} chi(n/d) d^(s-1)) q^n, chi = chi_-4 (this is the repo's closed form; I re-derive the k vector from it and compare with the printed Table VI numbers).
D8 (Holte chain, STATED): as in section 1; P_ij = Pr[c_{t+1} = j | c_t = i]; J_ij = pi_i P_ij - pi_j P_ji; C(M,n) = sum_{i<j} |J_ij| (total circulation, the repo's definition in A16e); p_ij(M) = M^(n-1) J_ij(M).
D9 (structural fact, my derivation, used for exact interpolation): M^n P_ij(M) = sum_{k=0}^{j} (-1)^k C(n,k) sum_{s=Mj-i}^{Mj+M-1-i} C(s-kM+n-1, n-1) is a polynomial in M of degree <= n valid for every integer M >= 1 (all binomial arguments below -(n-1) are excluded by k <= j; arguments in [-(n-1), -1] vanish). So n+1 exact values determine it, and held-out points are genuine checks.

## 3. Nodes (criteria). Each is PASS iff all its gates pass. A mutant or control "must fail" means the stated check is run on the corrupted object and must NOT accept it.

### N9b.1a Schema counts (arithmetic, COMPUTED)
Claim: 12^5 = 248,832 and 12^6 = 2,985,984 (T14). Window: exact.
Gates: 1a.1 12^5 by repeated multiplication equals 248,832 and equals the count of all length-5 words over 12 letters (streamed). 1a.2 same for 12^6 = 2,985,984. 1a.3 12 is the only k in [2,200] with k^5 = 248,832, and the only one with k^6 = 2,985,984; factorizations 2^10 3^5 and 2^12 3^6. 1a.4 the kernel alphabet has 12 distinct letters, 6 ring-core + 2 unit-inverse + 1 branch + 3 representative.
Mutants: alphabets of 11 and 13 letters give 161,051 and 371,293 for 5 lanes (must differ from 248,832).
Recorded, not predicted: what is counted. My reading (HYPOTHESIS, not in the sources): operator-assignment words with one letter per lane of B5 (5 lanes) and of S6 (6 lanes).

### N9b.1b Reduced polynomial degrees (D2, D3)
Claim: A, S, M, Q, N, _ have degree <= 2 on B5; Q has degree 1 on F_2; D_poly degree p-1; I_poly degree p-2; X, Y degree p+1; C degree p-1 (T11 lists 2,4,6,10,12 for C). Window: all 12 operators, p in {2,3,5,7,11,13}, every point of F_p or F_p^2 (the B5 gates use p in {3,5,7,11,13}).
Gates: 1b.0 route A = route B coefficientwise and the polynomial reproduces the function table at every point, for every (operator, p) (the counts are printed). 1b.1 degrees of A, S, N, _ are 1 and of M, Q are 2 on every p in B5 (so <= 2). 1b.2 Q has degree 1 on F_2. 1b.3 D_poly = a*b^(p-2) has total degree p-1 on every p in B5 and agrees with the kernel D on every (a, b != 0) (the number of disagreements with the kernel D at b = 0 is recorded). 1b.4 the reduced polynomial of the kernel's I (value 0 at 0) equals x^(p-2) coefficient by coefficient, degree p-2, on every p in B5. 1b.5 X and Y have total degree p+1 on every p in B5. 1b.6 C has total degree p-1 on every p in B5 (2,4,6,10,12).
Mutants that must be refuted on every p in B5: the wrong statements "X degree p", "Y degree p", "C degree p-2", "I degree p-1", "D_poly degree p", "M degree 1", "Q degree 1" (7 x 5 = 35 refutations); a single-value perturbation of the Q table must raise its degree above 2 for p in {5,7,11,13}.
Recorded, not predicted: the full table (degrees and per-variable degrees) for all 12 operators at all six primes, including p = 2, R with branch bit 0 and 1 (R is not in the source's list), and the reduced degree of the kernel's D with its passthrough value (my expectation: p, which differs from the stated p-1; a FRICTION to be reported if observed).

### N9b.1c Undefined(passthrough) ledger entries on D(a,0) and I(0)
Claim: D(a,0) and I(0) are recorded as Undefined(passthrough). Window: every operator, every prime of S6, every (a,b) in [0,p)^2, both branch bits: 12 x 377 x 2 = 9,048 calls.
Gates: 1c.1 my independent table equals the kernel dispatch_lane (status and value) on all 9,048 calls. 1c.2 D(a,0) is Undefined(passthrough) with value a for all a (41 entries over S6) and Ok for every b != 0; I(0) is Undefined(passthrough) with value 0 (6 entries) and Ok for every a != 0. 1c.3 the kernel EmissionLedger tallies (Undefined(passthrough), RepresentativeLoss, LaneLocal) over the distinct-input grid equal the tallies derived from the definitions in D1.
Mutants that must be detected: a copy of the kernel dispatcher with D(a,0) returning Ok(0); one with I(0) returning Ok(0); one with the R branch swapped.
Recorded: the tallies; the R non-residue entries (not in the source's list).

### N9b.1d Subcriticality floor, arithmetic only (T33, D4)
Claim: deg <= 2 < rho(B5) = 3. Window: B5 and the six degrees of N9b.1b.
Gates: 1d.1 the maximum degree over {A,S,M,Q,N,_} x B5 is 2 and is attained by M and Q on every p in B5. 1d.2 2 < p for every p in B5 and 2 < min(B5) = 3. 1d.3 negative control "drop Lane 3": min(B5 without 3) = 5, so the floor 3 is carried by lane 3 alone (dropping 5, 7, 11 or 13 leaves 3). 1d.4 negative control "lane 2 inside": M has degree 2 on F_2, and 2 < 2 is false, which is why lane 2 sits outside B5.
Not tested here: the DKAM subcriticality theorem itself (Lean item t_infinite_dkam_ns of the notebook repo; only a zip mentions DKAM in this repo). See DAG N9b.D2.

### N9b.1e Squaring is 2-to-1 (T12)
Claim: for prime p, r -> r^2 mod p is 2-to-1 on nonzero residues and hits (p+1)/2 values (7/13 mod 13, 19/37 mod 37). Window: p in {2,3,5,7,11,13} and p = 37, every residue.
Gates: 1e.1 image sizes 2,3,4,6,7 for p = 3,5,7,11,13 (each nonzero image has exactly 2 preimages, 0 has 1). 1e.2 7/13 and 19/37 as printed. 1e.3 p = 2: squaring is the identity (bijective). 1e.4 A, S, N, _ and I (I(0) = 0) are bijections of F_p for every p of S6; M(., b) is a bijection iff b != 0; Q is not injective for any odd p of S6.
Mutants that must be refuted: "Q is bijective" (the wording the repo's REPORT.md line 36 corrects) and image size (p-1)/2.

### N9b.1f The pair (X, Y): injectivity facts, and the word "non-mutuality" (T12, T13)
Claim in the doc: "bijectivity/injectivity/non-mutuality of (X, Y)". No sentence in the repo or the uploads says which of the three properties is asserted for (X,Y) or what non-mutuality means.
Computed facts (window: all p in S6, all pairs): |image of (a,b) -> (X,Y)| = p(p+1)/2; the map is not injective on ordered pairs (p(p-1)/2 two-element fibers) and is injective on unordered pairs; X+Y = a+b and X*Y = a*b as integers; a -> X(a,b) is a bijection only for b = 0 and a -> Y(a,b) only for b = p-1; X(a,b) = p-1-Y(p-1-a, p-1-b).
Status: BLOCKED(definition of "non-mutuality" and of the T13 claim not in this repo or the uploads). The computed facts are printed and the exact missing source is DAG N9b.D1. I do not choose a reading of the word.

### N9b.2a T30 single-lane model: 1,051,050 attempts, A = 11 misses 750,750
Window: every x in [0,30030), every lane of S6, every other canonical value: 1,051,050 faults (exhaustive).
Gates: 2a.1 attempts per lane 30,030; 60,060; 120,120; 180,180; 300,300; 360,360, total 1,051,050 = 30,030 x 35. 2a.2 A = 11 misses 30,030; 60,060; 120,120; 180,180; 0; 360,360 on lanes 2,3,5,7,11,13, total 750,750 = 30,030 x 25 (every fault on a lane other than 11, none on lane 11). 2a.3 the fault deltas d = r' - x form exactly the 70 classes d = +-(M/p)c, 1 <= c <= p-1, and each class has exactly M - (M/p)c faults. 2a.4 the accepted vectors printed in the repo receipt f05/receipts/exact-controls.log are reproduced for A = 4, 17, 121, 484: (0,20020,48048,77220,136500,166320), (0,0,0,0,0,0), (0,0,0,0,0,9240), (0,0,0,0,0,0).
Mutants that must disagree with the stated numbers: acceptance rule "A divides r'" instead of "A divides r' - x"; only the faults with v below the true residue (half the set).
Recorded: the closed form 750,750 = 30,030 x (1+2+4+6+12) and 1,051,050 = 30,030 x (1+2+4+6+10+12).

### N9b.2b Check moduli A = 17, 19, 23 miss 0; sweep
Window: brute force for A in {17,19,23}; exact histogram sweep for every A in [1,3000]; brute-force cross-check of the histogram for A in [1,40] and {121,323,484}.
Gates: 2b.1 A = 17, 19, 23 miss 0 of 1,051,050. 2b.2 every A in [13,3000] coprime to M misses 0 (count printed). 2b.3 the histogram misses equal the brute-force misses on the cross-check set. 2b.4 the smallest A >= 2 with 0 misses is 17 (the f05 receipt line "First full-window clean detector A=17").
Mutants that must be refuted: "every A >= 13 suffices" (A = 13 misses 690,690) and "coprime alone suffices" (A = 1 misses 1,051,050).
Recorded, not predicted: the zero-miss non-coprime moduli (e.g. 32, 34, 38); the source states coprime and >= 13 as sufficient, not necessary.

### N9b.2c T30b, 8-bit deltas
Window: d in [1,255]; A in {11,17,19,23,323}; all primes in (255,3000].
Gates: 2c.1 invisible deltas: A = 17 gives 15 (17, 34, ..., 255 = 15 x 17), A = 19 gives 13, A = 23 gives 11, A = 11 gives 23, A = 323 gives 0. 2c.2 every prime A in (255,3000] and A = 323 see all 15 blind deltas of 17; A = 19 sees them too.
Mutants that must disagree with the stated 15: delta window [0,255] (16), signed deltas [-127,127] without 0 (14), window [1,254] (14).
Recorded: ordered pairs (x,x') in [0,255]^2 with x != x' and 17 | x'-x: 3,600 (the f05 threshold_count form).

### N9b.2d Shared-factor blindness of a winding-based check (arithmetic form of the doc's bell x2 sentence)
Claim: if a check target b divides the shell modulus (b in {3,5,11}, s = 30,030), the (s mod b)(Y mod b) term of the projection check vanishes and a corrupted winding is invisible.
Window: b in [2,400], every corruption e in [1,b), nine fixed X values {0,1,12345,29999,30029,30030,30031,60059,90089}.
Gates: 2d.1 transduction identity X mod b = ((X mod M) mod b + (M mod b)(K mod b)) mod b holds on all samples. 2d.2 b in {3,5,11}: every nonzero corruption invisible (2+4+10 = 16 of 16). 2d.3 b in {17,19,23}: every nonzero corruption visible (16+18+22 = 56 of 56). 2d.4 for all b in [2,400] a corruption e is invisible iff (b / gcd(M,b)) divides e.
Mutant that must be refuted: the formula without the winding term reproduces X mod b for b not dividing M.

### N9b.2e Dataset and ledger counts behind the blindness claims
Claims: "0/6,144 caught on bell x2"; T46 "6,144/6,144 caught with {17,19} vs 5,835 with 17 alone and 5,712 by window check alone"; T30 "10,510,500 checks".
Status: BLOCKED(definitions not in this repo: the bell x2 dataset, the T46 fault set, the ten check moduli of T30). Arithmetic recorded only: 10,510,500 = 10 x 1,051,050 = 2^2 3 5^3 7^2 11 13; 6,144 = 2^11 x 3; 5,835 = 3 x 5 x 389; 5,712 = 2^4 x 3 x 7 x 17. Nothing is fitted. DAG N9b.D3, N9b.D4.

### N9b.3a Cascade objects, closed forms and Table 3
Window: series to order 90; s in [-20,60] for closed forms; Table 3 rows s in {0,6,9,11,13,15}, j = 2..8 (42 entries as printed in repo scripts/check_core.py), u(17) = (1,-44,-32,-5056,-227266,-10662760).
Gates: 3a.1 A = theta^2 equals the brute-force count r_2(n) and equals the eta-quotient form; t from the eta product equals t from the theta formula q S^4 theta_4^4 / theta_3^8 (two independent constructions). 3a.2 c_{j+1,j} = 4(s-6j) and (L_s^-1)_{i+1,i} = -4(s-6i) for s in [-5,40), i < 12. 3a.3 the exact inverse of L_s (forward substitution) equals [t^n] q^i A^-s at d = 12 for s in {-3,0,9,11,13,15,17,30}. 3a.4 u_2 = -4(s-6) and u_3 = 4(2s^2-47s+213) for every s in [-20,60]; the closed forms printed for u_4, u_5, u_6 in check_core.py agree on the same window; 47^2 - 8*213 = 505 = 5 x 101; u_2(9) = u_2(11) + 8 = -12. 3a.5 all 42 Table 3 entries, the u(17) vector and the rows (1), (-44,1), (-32,-20,1), (-5056,-236,4,1) of L_17^-1 agree.
Mutants that must be refused: u_8(11) = -34,111,822,529 (off by one); the s = 11 row compared with the computed s = 15 row.

### N9b.3b Table VI lines and the cascade identity
Window: s in {7,9,11,15}; n in [1,60].
Gates: 3b.1 Euler numbers E_10 = -50,521 and E_14 = -199,360,981 from the recurrence; N_11 = 50,521/2, N_15 = 199,360,981/2. 3b.2 V(n) = N_s (r_2s(n) - [q^n] E_s) is an integer for n in [1,60]. 3b.3 the triangular solve gives k = (728) at s = 7, (24,416; -256) at s = 9, (1,109,416; -944,768) at s = 11, (5,980,796,664; -42,401,497,344; 1,224,439,808) at s = 15 (the numbers printed in the paper). 3b.4 V(n) = sum_{j<=d} c_nj k_j for every n in [1,60] (all residuals zero).
Mutants: k_2 + 1 breaks the identity; dropping the factor (-1)^((s-1)/2) in the Eisenstein part breaks V(1) = k_1.

### N9b.3c Defect series (Theorem 9), transduction and the gcds
Window: (s, e_1) in {(11,6144), (15,7)} (the pairs the paper states), plus the recorded pairs (15,6144), (11,7), s in {9,13} with e_1 = 6144; n in [1,40); slips at every position i <= d.
Gates: 3c.1 for each slip e_i at i <= d and each n in (i,d], solving R_n = 0 gives k_n' - k_n = (L_s^-1)_ni e_i. 3c.2 R_1 = -e_1 (printed: -6,144 and -7), R_2 = ... = R_d = 0, R_n = e_1 sum_{d<j<=n} c_nj u_j for d < n < 40. 3c.3 at s = 11, e_1 = 6,144: gcd(R_3..R_8) = 12,288 = 2 x 6,144 as stated, and gcd(R_3..R_9) = 6,144 = |e_1| (the paper's correction); Theorem 9a: gcd_{d<n<=N} R_n = |e_1| gcd_{d<j<=N} u_j for every N in (d,30). 3c.4 e_1 is recovered as -R_1 exactly for e_1 in {6144, 7, -1, 1,000,003}.
Mutants that must be refuted: the sign claim R_1 = +e_1; a slip in k_2 instead of k_1 (R_1 would be 0, so the law is about k_1); u_3 + 1 in the Theorem 9 prediction.

### N9b.3d Lane blindness and unblinded-lane selection
Window: s in [-40,60], steps n in [2,9], i < n, lanes b in {2,3,5,7,11,13,6,10,15,30,77,143}, e_i in [0,2b); odd primes p < 200 for the step-2 law; every residue s mod p for the step-3 law.
Gates: 3d.1 "lane b sees e_i iff e_i is not 0 mod b/gcd((L_s^-1)_ni, b)" equals the direct test "(L_s^-1)_ni e_i not 0 mod b" on the whole window. 3d.2 step-2 law: odd p | u_2(s) iff s = 6 mod p, for all odd primes below 200; lane 5 is blind at s = 11 (u_2 = -20) and sees at s = 15 (u_2 = -36). 3d.3 step-3 law: blind classes of u_3 are {0,1} mod 3, {3} mod 5, {1,5} mod 7, empty mod 11 and mod 13; lane p is blind at step 3 for some s iff 505 is a square mod p (all primes below 104 except 5); the extra classes {4,10} mod 19 and {37} mod 101 as printed in the paper. 3d.4 unblinded-lane selection with the stated slip e_1 = 6,144: at s = 11 lane 5 is blind to the step-2 offset u_2(11) e_1 = -122,880 and at s = 15 lane 5 sees u_2(15) e_1 = -221,184; lanes 11 and 13 see the step-3 offset at s = 11 and at s = 15; the per-lane seeing sets are printed. 3d.5 nuance on "reading R_1 directly restores full visibility": for the stated e_1 = 6,144 = 2^11 x 3 lanes 2 and 3 do not see R_1 = -6,144 (they divide it) while lanes 5, 7, 11, 13 do; for a slip coprime to all lanes (e_1 = 1) all six lanes see R_1. Recorded as a FRICTION wording, gate = the computed seeing sets.
Mutants that must be refuted: lane 3 blind iff s = 0, 2 mod 3; "lane 11 is blind at step 3 for some s"; step-2 law with s = 5 mod p.

### N9b.3e Lane 2 parity steps
Window: s in [-16,48], n in [2,34], series order 40.
Gates: 3e.1 u_n(s) is odd exactly for n in {9,17,33} (so lane 2 is blind at every step 2 <= n <= 34 except 9, 17, 33), for every s of the window. 3e.2 u_n(s) = u_n(0) mod 4 on the window (the doc cites Theorem 14; the paper numbers it Theorem 10).
Mutant that must be refuted: the exception set {9,17,33,49}.

### N9b.3f Wording check of the lane-2 sentence in 5th_2 section 4.1
Statement as worded: "at s = 11 ... Lane 2 is blind across steps 2...8 because u_n(s) = 0 (mod 4)". Window: s = 11, n in [2,8].
Gate 3f.1: u_n(11) = 0 mod 4 for every n in [2,8]. My exploration before this registration showed u_5(11) = -315,770 = 2 mod 4, so this gate is EXPECTED TO FAIL at n = 5 and is kept to report the exact position. What would hold: u_n(11) is even for n in [2,8] (lane 2 blind, mod 2). The 2-adic valuations are recorded.

### N9b.4a Chain definition, Eulerian numbers, oracles
Window: Eulerian numbers n <= 12; brute-force chain oracle for every (n,M) with M^n <= 20,000 (n=2: M in [2,30]; n=3: [2,27]; n=4: [2,11]; n=5: [2,7]; n=6: [2,5]; n=7: [2,4]; n=8,9: [2,3]; n=10,11,12: M = 2).
Gates: 4a.1 the recurrence A(n,j) = (j+1)A(n-1,j) + (n-j)A(n-1,j-1) equals the count of permutations with j descents for n <= 8; sum_j A(n,j) = n! and A(n,j) = A(n,n-1-j) for n <= 12. 4a.2 the prefix-sum chain equals direct enumeration of all M^n digit tuples on the window above. 4a.3 (36,2): P = [[37/72,35/72],[35/72,37/72]]; the posterior after observing digit 0 at carry 0 is (1/36, 35/36) from T_d(i,j) = mu(Mj+d-i) and from direct enumeration of the 1,296 digit pairs; P(c'=0|c=0) = (M+1)/(2M).
Mutants that must fail: a digit law with digit 0 doubled; the carry rule floor((c+S)/(M+1)); each must break stationarity of the Eulerian vector for every (n,M) in [3,5] x [2,5].

### N9b.4b Eulerian stationary law and eigenvalues M^-r (T15)
Window: n in [2,9], M in [2,10] (72 pairs, containing the 49 pairs n, M in [2,8] of T15), plus n in [2,9] at M = 30,030 by direct counting.
Gates: 4b.1 pi_j = A(n,j)/n! satisfies pi P = pi and sums to 1 on every pair. 4b.2 the characteristic polynomial of P equals prod_{r=0}^{n-1} (x - M^-r) exactly (Faddeev-LeVerrier in Fractions) on every pair. 4b.3 (13,3): eigenvalues {1,1/13,1/169} and pi = (1/6,2/3,1/6); (36,2): {1,1/36} and (1/2,1/2). 4b.4 the 49-pair T15 window passes (subset count printed).
Mutants that must be refuted: eigenvalue set {(M+1)^-r}; pi = binomial(n-1,j)/2^(n-1) for n >= 3.
Not reproducible: the "156 checks" of T15e (definition absent; DAG N9b.D5); the number of checks I run is printed instead.

### N9b.4c Detailed balance for n <= 3, directed flux at n = 4, circulation (T16, T17c)
Window: M in [2,40] and M = 30,030 (direct counting); n in [2,9].
Gates: 4c.1 n = 2, 3: J_ij = 0 for every pair i,j at every M of the window. 4c.2 n = 4: J_01 = J_13 = -(M^2-1)/(144M^3), J_02 = J_23 = +(M^2-1)/(144M^3), J_03 = J_12 = 0 exactly, the net flow is the cycle 0 -> 2 -> 3 -> 1 -> 0, and sum_j J_ij = 0 for every i. 4c.3 n in [5,9]: some J_ij != 0 at every M of the window. 4c.4 total circulation C(M,4) = (M^2-1)/(36M^3) on the window; C(10,n) for n = 2..6 = 0, 0, 11/4000, 231/200000, 119251/60000000 (the table of T17c).
Mutants that must be refuted: J_01 with 143 in place of 144; the "positive currents over i<j only" slip (gives half the circulation, 11/8000 at M = 10, n = 4); the reversed cycle.
Recorded: J_01 at M = 30,030 as an exact fraction; 30,030^2 - 1 = 30,029 x 30,031 is the product of the two star anchors A_low and A_adj (COMPUTED identity; no new claim attached); 30,031 = 59 x 509.

### N9b.4d Polynomial laws for n = 4..12 (T16 to T20)
Window: n in [4,12]; for each unordered pair i<j (282 pairs in all, the "282 exactly interpolated polynomials" of the compendium audit) N_ij(x) = pi_i C_ij(x) - pi_j C_ji(x), C_ij(M) = M^n P_ij(M), interpolated exactly from the n+1 nodes M = 2..n+2 and checked at 6 held-out M = n+3..n+8, at M = 1, and at M = 30,030 by direct counting.
Gates: 4d.1 all held-out, M = 1 and M = 30,030 checks equal. 4d.2 N_ij(0) = 0, so p_ij = N_ij/x is a polynomial; deg p_ij <= n. 4d.3 (x^2 - 1) divides p_ij for every pair (the doc states it for n = 4,5,6 in one place and for every n in another). 4d.4 centrosymmetry N_{n-1-i,n-1-j} = N_ij as polynomials. 4d.5 anti-diagonal N_{i,n-1-i} = 0 identically.
Mutants that must fail: the index-slip law J_{n-1-i,j} = J_ij; a polynomial fitted with n nodes (one too few) must fail the held-out check for at least one pair at every n.
Not claimed: an all-n proof. Each statement is proved here for the single n by exact interpolation plus D9; Open Obligation O10 (all-n symbolic proof) stays open (DAG N9b.D6).

### N9b.4e Reflection law (T20r), reading with -M
Claim: the doc prints M^(n-1) J_{0,j}(M) = (-1)^(n-1) M^(n-1) J_{0,n-1-j} and "35/35 for n = 4..10". The repo checker (A16g) implements p_{0j}(x) = (-1)^(n-1) p_{0,n-1-j}(-x). Window: n in [4,10] and j in [1,n-2] (2+3+4+5+6+7+8 = 35 equations), plus n = 11, 12 (9+10 extra).
Gate 4e.1: all 35 equations hold as polynomial identities with the -M reading; the 19 extra equations of n = 11, 12 are recorded.
Mutant that must fail: the sign (-1)^n in place of (-1)^(n-1).

### N9b.4f Resonance locus (T20)
Claim: the integer zeros M >= 2 of J_{0,n-2} are {2,...,floor((n-1)/2)}, through n = 12. Window: every integer M in [2, B_n], B_n the Cauchy bound of p_{0,n-2} (so no integer root is missed), n in [4,12].
Gates: 4f.1 the root sets are empty for n = 4 and exactly {2..floor((n-1)/2)} for n in [5,12]. 4f.2 the binary resonances of the table: J_03^(5)(2) = J_14^(5)(2) = 0 and J_04^(6)(2) = J_15^(6)(2) = 0.
Mutants that must be refuted: the locus {2..floor(n/2)} (fails at n = 6, 8, 10, 12) and {2..floor((n-2)/2)} (fails at n = 5, 7, 9, 11).
Not tested: n >= 13 (DAG N9b.D7).

### N9b.4g Reflection law, literal reading with the same M on both sides
Statement as printed, read literally: p_{0j}(x) = (-1)^(n-1) p_{0,n-1-j}(x). Window as N9b.4e.
Gate 4g.1: all 35 equations hold. My exploration before this registration showed that this reading holds for 5 of the 35 equations (all in the n = 4 and odd-n cases where the polynomials happen to be symmetric), so this gate is EXPECTED TO FAIL; it is kept to report the exact count and to show that the printed form needs "-M" on the right side. What holds: the -M reading (N9b.4e).

### N9b.4h Dobrushin coefficient closed forms and limits (same source table, extra)
Window: n in [2,6], M in [2,9]; limit by exact leading coefficients.
Gates: 4h.1 delta(P) = (1/2) max_{i,k} sum_j |P_ij - P_kj| equals 1/M (n=2,3), (2M^2-1)/M^3 (n=4), (11M^2-5)/(6M^3) (n=5), (11M^4-15M^2+8)/(4M^5) (n=6). 4h.2 lim M delta = 1, 1, 2, 11/6, 11/4 for n = 2..6 equals A(n-1, floor((n-2)/2))/(n-2)!.
Mutant that must be refuted: (11M^2-4)/(6M^3) at n = 5.

### N9b.4i Ledger tallies and the all-n proof
Claims: T15e "156 checks"; the T16 to T20r tallies; "all-n symbolic proof" of the flux polynomials, reflection law and resonance locus. Status: BLOCKED(definition of the 156 checks of T15e and of the T16 to T20r tallies not in this repo; all-n symbolic proof is Open Obligation O10 in the source itself). Nothing computed here is offered as a substitute.

## 4. Controls common to all nodes

Every positive sweep above names its mutant or control and the script prints that the corrupted object is refused. Every implementation is checked against an independent oracle first and the check is printed (brute force for the T30 model, the r_2(n) count and the eta-quotient form for the series, descent counting for Eulerian numbers, direct digit enumeration for the chain, evaluation at every point for the reduced polynomials, the kernel itself for the operator table).

## 5. Recorded, not predicted

Full degree table at six primes; reduced degree of the kernel D with passthrough; R degrees; zero-miss non-coprime moduli; Table 3 and Table VI numbers as printed against computed; the lane seeing sets at s = 11 and 15 for e_1 = 6,144; 2-adic valuations of u_n(11); the exact fraction J_01 at M = 30,030; the count of equations of the literal reflection reading that hold; the Cauchy bounds used in the root search; runtime per part.

## 6. Testing DAG (hedges and blocked parts; written into result.json)

N9b.D1 BLOCKED T13 and "non-mutuality of (X,Y)": missing source = the notebook ledger entries T12 to T13 (NINE65_v7) or the owner's sentence. Gate: pass = a stated property of (X,Y) reproduced exactly under the stated definition; fail = any exhaustive disagreement.
N9b.D2 BLOCKED DKAM subcritical degree bound beyond the arithmetic "2 < 3": missing source = QmnfNS_Extended.lean (t_infinite_dkam_ns) and the notebook's statement of the bound.
N9b.D3 BLOCKED T30 "10,510,500 checks": missing source = the list of the ten check moduli (or the other factor of 10).
N9b.D4 BLOCKED "0/6,144 caught on bell x2" and T46 (6,144; 5,835; 5,712): missing source = the bell x2 dataset and the T46 fault set.
N9b.D5 BLOCKED T15e "156 checks" and T16 to T20r tallies.
N9b.D6 PENDING all-n proof of the flux laws (O10): next = Faulhaber-sum derivation of N_ij(x) for general n, or extend the exact window beyond n = 12.
N9b.D7 PENDING resonance locus beyond n = 12: next = rational-root search through divisors of the constant term for n = 13 to 16.
N9b.D8 PENDING lane-2 odd-step set beyond n = 34: next = extend the series to order 201 (the repo's check_arith.py covers n <= 200) and compare with the functional equation of the paper.
N9b.D9 PENDING CRAM-run restatement of T30 and T30b with the contract: declare 17, 19 as extension lanes (or as sisters) in the corrected contract and read by transduce; gate = the contract refuses all 1,051,050 single-lane faults that A = 11 misses.

## 7. Pre-registration exploration (disclosed)

Before writing this file I ran three scratch scripts, kept in S/tests/N9b/_explore/ and not part of the registered run: explore_degrees.py (degree table of the 12 operators; the stated degrees match for p in B5, differences at p = 2, the kernel D with passthrough has degree p), explore_holte.py (n = 4..12 laws all held for the -M reflection reading, the same-M reading held 5 of 35, root sets as stated), explore_cascade.py (Table 3 42 of 42, k vectors, Theorem 9 at (11,6144) and (15,7), gcd 12,288 and 6,144, u_5(11) = 2 mod 4), explore_t30.py (closed-form histogram, 750,750, A = 4 vector). I also derived the T30 counts analytically (delta classes d = +-(M/p)c). The registered gates therefore carry no surprise for those items; what the registered run adds is the exhaustive windows, the independent oracles and the mutants that must fail. Not explored before registration: N9b.1c kernel comparison, N9b.2 brute force, the lane-law windows, the M = 30,030 direct counts, the Dobrushin forms, the eigenvalue checks.

## 8. Output discipline

out.txt prints, in order: header with the run kind, the search record with file sha256, then one block per criterion with every gate line "GATE <id> PASS|FAIL <text>", the mutant refusals, the recorded items, a summary table of the 26 criteria and their status, and the exit status (0 when no criterion FAILs, 1 when any does). No gate is silently skipped: if a window is cut it says so and prints the share covered.
