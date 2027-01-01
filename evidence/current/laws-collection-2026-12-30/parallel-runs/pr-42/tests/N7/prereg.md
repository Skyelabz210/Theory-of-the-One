# N7 PREREG: Phase 7, fifth operator (transduction) across lanes, rungs and trays

Test id: N7. Run kind: **CRAM run** (run.py loads S6, M = 30,030 and sisters through the corrected contract module (AGENTS.md reference
module) by way of S/tests/cram_preflight.py; `preflight(...)` is called first for every named configuration and runs the four controls T05,
T08b, O8, T03f before any data; every per-target configuration additionally runs `run_controls`). Some nodes (N7.2.2 to N7.2.6) are pure
exact-integer arithmetic inside that same CRAM run; each prints which it is. Written BEFORE any N7 result was seen. Only exploratory
timing and shape probes (in `_explore/`, not results) preceded it. Source of the claims: the nine-phase agenda, Phase 7, in
`uploads_txt/2b252e83-5th_operator_dec_30.txt` (lines 406-419), the law names in its section 4, the hot-lift definition in
`uploads_txt/d55a71ce-5th_2.txt` section 5.3 (register rid U05-fifth2-offbyone:0110) and `docs/WINDING_ENGINE.md` (star-orientation table,
rid docs-root-01:0366). The test ids T01..T49 (T06, T06i, T07s, T03a-e, T29, T-X-*, T-ODC, T31) refer to a ledger that is not in this
repository (FRICTION, said once here); each STATEMENT is tested instead.

## 0. Machine, exactness, determinism
Python integers and `math.gcd/lcm` only. No floats, no `random` module, no Garner / mixed radix / DynCRT, no Fermat inverses (modular
inverses use `pow(a, -1, m)`), no stored K / epoch / rollover, no `X += step` accumulation (the oracle `x` is a loop index, never state).
At most 2 processes (the main process plus one worker, deterministic static split). Pseudo-random numbers: integer LCG
`s <- (6364136223846793005*s + 1442695040888963407) mod 2^64`, output `s >> 16` (48-bit integers). Seeds are fixed per use and printed.
No early stop and no time-based cap: every window below runs in full; each window prints its start, end, count and share.

## 1. Definitions used by every node
* h_b = b / gcd(M, b). Transduction law (rid U03-fifth-operator:0033): X mod b = ((r mod b) + (M mod b)(K mod h_b)) mod b, r = X mod M,
  K = X // M (floor winding, signed X).
* Schedule C1 = (260, 365, 584, 819, 242). C2 = C1 + (60061). C3 = C1 + (60061, 391, 184) (named in the brief; preflight and repairs).
  For a target b outside C1's reach the repair configuration is C1 + (sister_for(b)) (the sister named by the contract's own refusal).
* R_sched = lcm(A / gcd(M, A)) over the five schedule sisters (source: 9,636; L_sched = M * R_sched = 289,369,080). `cfg.R` is the
  contract's printed value: it also folds in the implicit readings 30,031 = M + 1 and 30,029 = M - 1 that every State holds
  (so cfg.R(C1) is expected to be 9,636 * 30,031 * 30,029; recorded).
* Three readability notions, all computed: RD1 = the contract's rule (ONE reading with h_b | A/gcd(M, A); `Config.covering`; no join of K
  classes); RD2 = the source's joint rule h_b | R_sched; RD3 = h_b | cfg.R (joint over every reading the State holds).
* Structure classes of a target by the primes of h_b: A = in-basis (h_b = 1, b divides M); B = shared-factor composite (h_b > 1, every
  prime of h_b in S6); C = exterior (h_b > 1, no prime of h_b in S6); D = mixed. Status classes: single-readable (RD1), joint-only
  (RD3 true, RD1 false), unreadable (RD3 false).
* Targets T426 = 1..420 plus 484, 1955, 2920, 11960, 37960, 60061 (the source says 426+; the count printed must be 426).
* Oracle for every comparison: the written integer x and Python's `x % b` / `x // M` (verification only; never fed to the contract).

## 2. Nodes

### N7.0  Preflight, controls and implementation oracles (CRAM run)
Claim: the contract's four negative controls run and pass on C1, C2, C3 and on every repair configuration; my local helper functions agree
with an independent oracle before they are used.
Gate. PASS: `preflight` completes for C1, C2, C3 (prints "all four controls ran and passed: ['T05','T08b','O8','T03f']" three times) and
`run_controls` returns for every per-target repair configuration (count passed = count built, printed); (i) my local generic transduction
function `gtrans(P, r, A, s, b)` equals `State.transduce` on 10,000 LCG states (seed 700001) for every single-readable target of C1
(0 disagreements); (ii) independent brute-force fibre oracle: for A in {260, 819, 242}, the map x -> (x mod M, x mod A) is injective on
[0, L) with L = M * A/gcd(M, A) and periodic with period L, and for each of the 426 targets "x mod b is a function of the two readings"
(checked over [0, L) by comparing x and x + L) holds exactly when h_b divides A/gcd(M, A) (0 disagreements over 3 x 426 pairs).
FAIL: any control missing or failing, any disagreement.
Recorded, not predicted: the printed setup (sisters, guarded lanes, d, reduced moduli, R) per configuration.

### N7.1.1  Classification and readability algebra over the 426 targets (C1 and C2)
Claim (brief and source Phase 7.1): with the schedule {260, 365, 584, 819, 242}, R = 9,636, each target is in-basis, shared-factor
composite, exterior, or unreadable, as the arithmetic of h_b says.
Gate. PASS requires all of: (g1) the target count printed is 426; (g2) R_sched = 9,636 and L_sched = 289,369,080 by two routes (lcm of
reduced moduli; product of maximal prime powers 2^2 * 3 * 11 * 73) and cfg.R(C1) = 9,636 * 30,031 * 30,029 with the three factors
pairwise coprime; (g3) RD1 is contained in RD3 and RD2 is contained in RD3 for every target in C1 and C2 (0 exceptions); (g4) for every
target and each R in {R_sched, cfg.R(C1), cfg.R(C2)}: (M*R) % b == 0 exactly when R % h_b == 0 (0 exceptions); (g5) named examples as the
brief states them: 242 is single-readable (covered by 242, class B); 484 is class B and NOT single-readable in C1; 34 (class C, h = 17) is
refused in C1 and single-readable in C2 through 60061; 391 (h = 391 = 17*23) is unreadable in C1 and in C2; 1955 (h = 391) and 11960
(h = 92 = 4*23) are unreadable in C1; 2920 and 37960 (h = 292) are single-readable through 584; 60061 is single-readable in C2 only;
(g6) the class A/B/C/D counts sum to 426 for C1.
FAIL: any identity or example violated (reported with the target).
Recorded, not predicted (prior estimates from the exploration, printed for comparison and NOT gates): class counts A 41, B 111, C 219,
D 55; C1 single-readable 95, RD2 count 96, RD3 count 103, joint-only 8 = {36, 72, 180, 236, 252, 360, 396, 484}; readable only through
the implicit reading 30,031: {59, 118, 177, 295, 354, 413}; unreadable 323 (RD3) and 330 (RD2); C2 adds {17, 34, 51, 85, 102, 119, 170,
187, 221, 238, 255, 357, 374, 60061}. The full per-target table (b, gcd, h, class, status, covering reading, lanes in S6 needed, primes
outside S6 needed) is printed. The source's ledger counts (T06i 93,601, T07 3,888) are printed as "source states, ledger not in this
repository" and are not reproduced.

### N7.1.2  State.transduce is exact on every single-readable target (C1)
Claim (source T06/T06i/T07): for every signed written state, transduction from the shell reading and ONE sister's winding class equals
X mod b, for every target the contract calls readable, at every rung (including |x| past the first star lift).
Method: `State.ingest(cfg, x, "N7", 0)` then `st.transduce(b)` against `x % b`; also `st.K_overlap(a)[0] == (x // M) % (a // gcd(M, a))`.
Windows (each printed with count and share of its claimed total):
 (a) full signed period per schedule sister A, centred on 0: [-L/2, L/2) with L = M * A/gcd(M, A): A=260 L=60,060; 819 L=90,090;
     242 L=330,330; 365 L=2,192,190; 584 L=8,768,760 (11,441,430 states in all; 100% of each period). For each covered target the
     assertion b | L is checked first. Translation control: for 5,000 LCG offsets per sister (seed 700002) the transduction at x and at
     x + j*L, j in {1, -1, 7, 10^6}, are equal (so a full period is all signed x).
 (b) dense signed window [-65,000, 65,000) for all 95 single-readable targets (130,000 states);
 (c) K-slices: x = g0 + M*K for g0 in {0, 12,345, 30,029} and every K in [-15,014, 15,014] (rung 0 completely), and, for the targets read
     by 30,031 and 60061 (C2), every K in [0, 60,061) (so every winding class mod 60,061 and mod 30,031 occurs);
 (d) g-slices: every g in [0, M) at K in {0, -1, 15,014, -15,014, 15,015, -15,015, 30,030, 30,031}: 8 * 30,030 = 240,240 states, mixing
     rung 0 and rung 1;
 (e) lift windows of 6,000 consecutive states each, centred on: +15,015*M and -(15,014*M + 1) (first lift), +P_1 and -P_1 with
     P_1 = M(M+1) = 901,830,930 (first rung-1 wrap), and the rung-1 window edges +450,915,465*P_1 and -(450,915,464*P_1 + 1)
     (second lift);
 (f) LCG samples, seed 700003: 40,000 states with mutants and 200,000 states positive-only, bit length uniform in 1..200
     (magnitudes up to about 1.6e60, so rungs 0 to 3), random sign; the share beyond the first lift is printed.
The 30,031-read targets {59, 118, 177, 295, 354, 413} have period P_1 = 901,830,930; windows (b) to (f) cover a stated share of it
(printed), with (c) covering all K classes and (d) all g classes; this is not a full period and is reported as such.
Gate. PASS: 0 mismatches for every target in every window above, every full-period sweep completed, and the translation control equal.
FAIL: any mismatch (reported with b, x, both values). A mismatch is a finding at that target and window, not a refutation of the law.
Recorded, not predicted: states per window, per-sister timing, count of targets per covering reading, share of 30,031-period covered.

### N7.1.3  Mutants: omitted K and under-resolved K (must fail, with exact closed-form counts)
Claim (source Phase 7.1): for every target with h_b > 1 the transduction needs the whole winding class K mod h_b: the omitted-K mutant
(q = 0) and the under-resolved mutant (q' = K mod (h_b/p) for a prime p | h_b) disagree with the oracle on a counted set.
Method: for every single-readable target of C1 with h_b > 1 (54 expected), recompute the transduction with the mutated q (my own
implementation, State.K_overlap supplies K mod a; the contract file is not edited), over windows (b), (c), (e) and the 40,000
mutant samples of (f) of N7.1.2. Closed forms derived before running (gcd(h, M/g) = 1 where g = gcd(M, b), so M*K' = 0 mod b iff
h | K'): omitted K is wrong exactly when K mod h_b != 0; under-resolved by p is wrong exactly when p does not divide K // (h_b/p).
Gate. PASS: for every (target, mutant) the observed disagreement count is non-zero in the union of windows AND equals the closed-form
predicted count AND agrees state by state (0 states where observed and predicted differ). FAIL: any mutant that never disagrees (the
test would be unable to fail) or any predicted/observed difference.
Control (what a missing readability gate lets through, "expected to be admitted"): for each of the targets the contract refuses
(331 expected), bypass the gate by reading K from the best single reading (largest gcd(h_b, a)) and show it is silently wrong on a counted
set: non-zero count for every such target and equal to the closed form "wrong iff b does not divide M * a * (K // a)". Window: the
K-slice at g0 = 12,345 (K in [-15,014, 15,014], 30,029 states) plus 20,000 LCG samples (seed 700011, bit lengths 1..200). PASS needs
all refused targets to show a non-zero count and 0 predicted/observed differences.
Recorded, not predicted: totals of wrong states per mutant class, the smallest and largest per-target wrong count.

### N7.1.4  Unreadable and joint-only targets: refusal, collision witnesses, repair
Claim (source Phase 7.1 and T06i iff): a target with h_b not dividing R is not readable; the explicit collision (X, X + M*R) has equal
readings on every sister and different X mod b; a target the contract refuses but the joint rule admits has no collision.
Gate. PASS requires: (a) `transduce(b)` raises ContractViolation naming "gate 3 readability" for every target without a single covering
reading, and the count of refusals equals T426 minus the single-readable count; (b) for every target with h_b not dividing cfg.R (RD3
false) the pair (X, X + M*cfg.R), X in {0, 12,345, -98,765}, has identical shell, lane, sister, 30,031 and 30,029 readings (checked on
the two ingested States) and different X mod b (printed per target, one line each); for every target with h_b not dividing R_sched
the pair (0, L_sched) has identical shell, lane and five-sister readings and different X mod b (printed per target); the count of
unreadable targets is printed for both definitions; (c) for every joint-only target (RD3 true, RD1 false) (M*R) % b == 0, so no such
collision exists, and the contract still refuses; (d) brute-force joint determination (independent oracle): for b in {36, 180, 252, 396}
the map (x mod M, x mod 260, x mod 819) -> x mod b is single-valued over a full period of 180,180 states while each of the two single
sisters alone gives conflicts (count > 0), and for b = 484 the map (x mod M, x mod 260, x mod 242) -> x mod 484 is single-valued over
660,660 states while each single sister alone gives conflicts; (e) repair control (must be ADMITTED): for every refused target the
configuration C1 + (sister_for(b)) passes the coverage gate and `run_controls`, makes b single-readable, and transduces exactly over
3,000 signed states (LCG seed 700004, bit lengths 1..120) plus the dense window [-1,500, 1,500): 0 mismatches for every refused target;
the full-period sweeps for the repair sisters of the joint-only targets with period at most 700,000 (36, 72, 484), and a stride-10 sweep
of the period of sister 236 (3,543,540; share 10%) are printed.
FAIL: a refusal missing, a witness with unequal readings or equal X mod b, a collision found for a joint-only target, a repair that is
refused or inexact. Note for the reader: the source's R = 9,636 and the contract's cfg.R differ because every State always holds the
30,031 and 30,029 readings; both are reported, neither is dropped.
Recorded, not predicted: the unreadable counts (prior estimate 330 under R_sched, 323 under cfg.R, 331 refused), the distinct repair
sisters and their number.

### N7.1.5  Exterior target through a declared sister: 34 and 60061 (C2)
Claim (brief): 34 needs 17 | R, is not readable by the schedule, and is readable with sister 60061 = 17 * 3533 added.
Gate. PASS: in C1 every target with h_b dividing 60061 is refused (count printed); in C2 each is single-readable with covering reading
60061; transduction is exact (0 mismatches) in windows (b) (c) (e) (f) of N7.1.2 re-run for these targets in C2 (the 40,000 mutant
samples included); omitted-K and under-resolved mutants disagree with counts equal to the closed forms; the readings of C2 pass
`preflight` and the O8 foreign-splice control on the 60061 reading (part of run_controls) is shown refused. The period of the 60061
reading is M * 60,061 = 1,803,661,830: only the windows above (all K classes mod 60,061 at three g values and all g at eight K values)
are run and the share is printed; not a full period.
FAIL: any mismatch, any mutant that never disagrees.

### N7.1.6  What each schedule sister guards (NEGATIVE CONTROL, never a candidate basis)
Claim (brief connections): sister -> targets it makes readable; dropping a sister shows what it guards.
Method: for each of the five schedule sisters and for 30,031: the set of targets it covers (first covering reading) and, for the five
sisters, a drop-one negative control: the Config built without it either is refused by the coverage gate (message printed) or accepted
with the list of targets that lose all single readings.
Gate. PASS: for each drop, the set of targets that lose readability equals the set computed independently from reduced moduli (targets
whose only covering readings are that sister); the coverage gate refuses exactly the drops that leave a lane unhooked
(prediction: dropping 819 or 242 is refused because lane 3, 7 resp. 11 would be unguarded; a refused drop is a control, not a basis).
FAIL: a lost-target set that differs from the independent computation.
Recorded, not predicted: all printed sets.

### N7.2.1  Tower rungs, digit counts, per-rung K reads, rung binding (T03a-T03e)
Claim: with P_0 = M, A_t = P_t + 1, P_(t+1) = P_t * A_t for t = 0..5, A_5 has 144 digits (doc: 5 digits at A_0 = 30,031 to 144 digits at
A_5); each rung is a star anchor of M with c_t = P_t/M and e = +1 and K mod A_t is read as e*c_t*(r - s) mod A_t; the contract binds the
rung that holds x.
Gate. PASS requires: (a) digit counts printed for P_t and A_t, t = 0..5, with A_0 5 digits and A_5 exactly 144 digits (doc numbers
printed beside); A_t = c_t*M + 1 with c_t integral and gcd(P_t, A_t) = 1 for every t; (b) `State.K_star(Reading(A_t, x), c_t, +1)` equals
(x // M) % A_t on: the dense window [-65,000, 65,000), 2,000 LCG states per rung (seed 700005, bit lengths 1..200), and the edges
x = j*M*A_t + {-1, 0, 1} for j in {-3..3}, for each t = 0..5; (c) rung binding: for t = 0..5 at x = (P_t//2)*P_t - 1 (top inside),
x = (P_t//2)*P_t (first lifted), x = (-(P_t//2) + 1)*P_t (bottom inside) and x = (-(P_t//2) + 1)*P_t - 1 (first lifted) the ingested pair
has moduli (P_t, A_t) for the "inside" states and (P_(t+1), A_(t+1)) for the "lifted" states, the star readings (P, P+1, P-1) equal the oracle
x mod each, and `boundary_X()` equals x; (d) the held star readings of ingested states equal the oracle for t = 1..5.
Mutants (must fail): sign flip e = -1 and c replaced by 1 are refused with "gate 5" (count printed, every attempt for t >= 1 for the c
mutant); the same formulas with the gate bypassed (my own copy of the formula, c = 1 and e = -1) disagree with the oracle on a counted
set for every t >= 1 (e = -1: every t including 0); reading rung t with the shell of another rung disagrees on a counted set; dropping the
star (State.but(star=())) from a lifted state makes `boundary_X()` disagree with x exactly when |K_0| >= 15,016 (and agree for
|K_0| <= 15,015, because the pair (M, M+1) still reads K_0 = +/-15,015 as its signed class while the contract lifts one winding earlier,
at |K_0| = 15,015): counts of disagreeing and agreeing lifted states are printed, with the exact |K_0| split.
FAIL: a digit count that differs from the doc, any K read or binding mismatch, a mutant that never disagrees.
Recorded, not predicted: the exact digit counts for t = 0..6, the first and second lift thresholds in decimal.

### N7.2.2  Epoch derivation as printed, nonnegative K_0 (V1)
Claim (source Phase 7.2): E = (K_0 mod A_1 - K_0 mod A_0)/A_0 with A_0 = 30,031 and A_1 = 901,830,931 is the next rung's winding, i.e.
E = K_0 // A_0 = X // P_1 (repo claim A24: (X mod P_1 - X mod A_1) mod A_1; contract forbids a STORED epoch, deriving it at the read is
allowed). V1 means Euclidean residues exactly as printed.
Gate. PASS: for every tested K_0 in [0, A_1): the numerator is divisible by A_0 and the quotient equals K_0 // A_0 and equals the
independent oracle X // P_1 for x = K_0*M + (K_0 mod 7919) (any shell value), and equals (X mod P_1 - X mod A_1) mod A_1.
Windows: [0, 300,000) dense; j*A_0 + {-1, 0, 1} for every j in [0, M] that is below A_1 (the three points of j = M above A_1 - 1 are
tested as "outside"); 100,000 LCG samples in [0, A_1) (seed 700006); the edge points A_1 - 3 .. A_1 - 1 (inside). Outside points
A_1, A_1 + 1 and 2*A_1 + {0, 5} are printed with the prediction m = K_0 // A_1 >= 1 (non-integral numerator for m not divisible by A_0).
Mutants (must fail): divisor A_1 instead of A_0; sign swapped (K_0 mod A_0 - K_0 mod A_1); E = 0 identically: each disagrees on a counted
set (non-zero). FAIL: any mismatch inside the window.
Prediction recorded in advance (derived): V1 is integral exactly when A_0 divides m = K_0 // A_1, and equals K_0 // A_0 exactly when m = 0.

### N7.2.3  Epoch derivation as printed, signed K_0 (V1 with negative K_0): predicted to FAIL as printed
Claim: "test the identity as stated on signed K_0".
Gate. PASS would require integral and correct E for all negative K_0 in [-100,000, 0) and at -(A_1 - 1)/2; FAIL (the prediction, since the
numerator then equals A_0*(K_0 // A_0) + A_1 and A_0 does not divide A_1 because gcd = 1) means a non-integral quotient for every
negative K_0 in (-A_1, 0). The count of integral quotients among 100,000 negative points and among 100,000 LCG points in (-A_1, 0)
is printed (predicted 0). If FAIL: what holds is V1 on K_0 >= 0 (N7.2.2); what is not observed is any signed-class convention under
which the printed formula is integral for negative K_0; next test N7.2.4 (outer residue read as the signed class, which is the
convention the contract's `K_signed` already uses). The failure is a statement about the printed convention, not about the tower.
Recorded (not gated): V3 (both residues signed) over the same points: whether it equals the nearest-integer quotient
floor((K_0 + 15,015)/A_0); counts.

### N7.2.4  Epoch derivation with the signed outer class (V2), and the contract's own rung-1 winding
Claim (corrected statement): with the outer class read signed (the contract's `_signed(c, n)`, c up to n/2 else c - n) and the inner class
Euclidean, E = (signed_{A_1}(K_0 mod A_1) - K_0 mod A_0)/A_0 = K_0 // A_0 exactly for |K_0| <= (A_1 - 1)/2 = 450,915,465, with a sharp
loss just beyond.
Gate. PASS: integral and equal to K_0 // A_0 for every tested K_0 in [-450,915,465, 450,915,465] and equal to the independent oracle
X // P_1; and the sharp edge: at K_0 = +/-450,915,466 and beyond the result is not K_0 // A_0 (predicted: signed class wraps, quotient
non-integral or different; counts printed). Windows: [-300,000, 300,000) dense; j*A_0 + {-1, 0, 1} for j in [-M, M] (60,061 values of j);
+/-(450,915,465 + {-2..2}); 100,000 LCG K_0 in (-4*A_1, 4*A_1) (seed 700007) with the predicted inside/outside flag compared per point.
Contract cross-check (CRAM): for 60,000 ingested states with |K_0| >= 15,015 (pair lifted, LCG seed 700008, |x| below the second lift)
`State.K_signed()` (derived at the read, nothing stored) equals X // P_1 equals the V2 value computed from the same K_0; and for 20,000
states inside rung 0 the rung-1 winding is 0 for x >= 0 and -1 for x < 0 (V2 gives the same).
Mutants (must fail): the outer class read Euclidean (V1) on the same negative points fails (non-zero count, = N7.2.3); outer class mod
A_0 instead of A_1 disagrees on a counted set. FAIL: any inside-window mismatch.

### N7.2.5  Hot lift (36, 37) -> (72, 73) through an authentic mod-584 observation
Claim (source Section 5.3, rid U05-fifth2-offbyone:0110): the Fifth Operator lifts (36, 37) to (72, 73) with an authentic mod-584
observation: r_72 is r_36 or r_36 + 36, matched modulo 8; a_73 = (X mod 584) mod 73; verified over all 5,256 states.
Gate. PASS requires: (a) exhaustive over x in [0, 5,256): lifted (r_72, a_73) equals (x mod 72, x mod 73) for all 5,256 and the boundary
read x = r_72 + 72*((r_72 - a_73) mod 73) equals x; (b) the same rule over the full signed period of the observation tuple
(r_36, a_37, o_584), lcm(1332, 584) = 194,472 states, window [-97,236, 97,236); (c) mid-flight lift: for start states x_0 in {0, 1,000,
1,300, 1,331} the (36, 37) tray is stepped by +1 (residues only) until the next step would leave [0, 1,332), the lift is applied with the
authentic observation, the (72, 73) tray is then stepped to x = 5,255 and the boundary read equals x at every step (oracle x is the loop
index); (d) the generic transduction `gtrans` with shell 36 and sister 37 reads target 74 exactly, with shell 72 and sister 73 reads target
584 exactly, over the full periods (1,332 and 5,256 states, signed windows [-666, 666) and [-2,628, 2,628)) and agrees with `State.transduce`
when the shell is M (N7.0).
Mutants (must fail, predicted exactly: match modulo 4 and "always r_36" pick r_36 and are wrong exactly when x mod 72 >= 36, i.e. 2,628 of 5,256
and 97,236 of 194,472): match mod 4; no matching (always r_36); observation mod 292 only (loses the mod-8 bit); observation mod 73 only; an
observation taken from another source (SameSource tag differs) is refused by the lift (count of refusals) and, if the tag is ignored,
wrong on a counted set; the sign-flipped frame (72, 71) with target 584 is refused by the gate (h = 73 does not divide 71) and, bypassed,
disagrees on a counted set.
FAIL: any state of (a)-(d) inexact, a mutant with count 0 or different from the prediction. Not claimed: that this is the repository's
own code for the lift (the code is not in this repository, FRICTION); the DEFINITION from the source text is what is tested.

### N7.2.6  Star-orientation table of docs/WINDING_ENGINE.md (collisions and sign uniqueness)
Claim (rid docs-root-01:0366 and neighbours): shells 36, 72, 144 reach targets 74, 584, 1,001 with observations (36, 37), (72, 73),
(144, 143, 77); flipping a sign gives the collisions (0, 1,260), (0, 5,112), (0, 1,607,760) which agree on the observations and differ by 2
mod 74, 440 mod 584 and 154 mod 1,001; (+, +, -) is the only sign choice that supplies all three targets with local observations or
pooled; (+, +, +) also works when the primary is queried.
Gate. PASS: the three collision pairs agree on the stated observation moduli and give exactly the differences 2, 440, 154; for the eight
sign choices the readability (target divides the lcm of its observations) equals (True, True, True) only for (+, +, -) locally and
pooled, and (+, +, +) is also readable when M is added to the pool; for the chosen signs each target divides its lcm (1,332; 5,256; 144,144).
FAIL: any number differs from the table.
Recorded: the lcm of every frame and sign choice; the number of sign choices that pass (predicted 1 local, 1 pooled, 2 pooled with M).

### N7.2.7  Counter-free clock (T29): dK = 1 strictly at r = M - 1 -> 0
Claim: with `State.step_add(1)` the winding derived at the read advances by exactly 1 (mod the pair's A) at the wrap r = M - 1 -> 0 and at
no other step; nothing is stored.
Method: every step by `step_add(v, event)`, the before and after Reading values read directly: r = State.g.val, rung-0 winding
K0 = signed((g - adj) mod 30,031) derived at the read from the two held readings (valid at every rung), and the active pair's
`K_signed()`. Windows (all start states are written integers, the oracle x is the loop index):
 up (+1) steps, 2*M + 10 = 60,070 steps each: U1 x_0 = M - 3; U2 x_0 = -M - 3; U3 x_0 = 7*M + 12,345; U4 x_0 = 15,014*M - 3 (crosses the
 first contract lift at 15,015*M); U5 x_0 = P_1 - M - 3 (crosses the first rung-1 wrap at M(M+1) = P_1, where K0 and the rung-1 winding
 both tick); U6 x_0 = -P_1 - M - 3;
 up, 400 steps: U7 x_0 = 450,915,465*P_1 - 200 (crosses the top edge of rung 1, second lift);
 down (-1) steps (the mirrored law, same gate with the tick at r_before = 0 and dK = -1): D1 x_0 = -15,014*M + (M + 3), 60,070 steps
 (crosses the negative first lift at x = -(15,014*M + 1)); D2 x_0 = -450,915,464*P_1 + 200, 400 steps (negative second lift).
At every step the boundary read `boundary_X()` is compared with the oracle x.
Gate. PASS: in every window, dK0 mod 30,031 is 1 (down: 30,030) exactly at the steps with r_before = M - 1 (down: r_before = 0) and 0
elsewhere (0 exceptions; counts of ticks and of steps printed; the predicted tick count is the number of multiples of M crossed); the
active pair's winding ticks exactly at r_active = P - 1 -> 0 of its own pair (down: 0 -> P - 1), with lift steps recorded separately
and the post-lift active winding equal to the oracle x // P_new; every boundary read equals x; all held readings equal the oracle; the
observed lift steps are exactly the predicted ones: U4 the step from x = 15,015*M - 1 to 15,015*M; U7 the step from x = 450,915,465*P_1 - 1;
D1 the step from x = -15,014*M to -(15,014*M + 1); D2 the step from x = -450,915,464*P_1; U1, U2, U3, U5, U6 no lift event (the state is
already lifted at ingest when |K_0| >= 15,015); the contract never un-lifts a stepped state (printed).
Structural controls: `vars(State)` contains no K, epoch, counter, carry, tick or roll field (printed list); a subclass that stores a K
cache is flagged by the same check (must fail); a one-tray step mutant (every tray moves except one sister) is refused at the step's
`admit` with gate "T05" (the contract's T08b, count shown); a tick predicted at r = M - 2 instead of M - 1 mismatches at every wrap
(count = 2 per wrap, non-zero).
FAIL: any dK outside the prediction. Recorded, not predicted: the number of steps, ticks and lift events per window (the source's
T29 count 58,830 is a ledger number and is only printed beside). FRICTION (declared in advance): the brief's "first lift boundary M(M+1)"
is the unsigned StarLift window end P_1 = 901,830,930; the contract's signed pair lifts earlier, at |K_0| = 15,015; both are tested.

### N7.3.1  Name search: RETAIN_K, invert_transduction, E-X1..E-X6, exact_divide_state (E-DIV-1..5), T-ODC, T-X-*
Claim: the brief asks to run those names where present in the repository.
Method: `git grep` / `grep -rIl` (read only) over the replay clone S/replay/repo and the repository checkout for each name (RETAIN_K,
invert_transduction, PROJECTIVE_BLIND, FHEWorker, E-X1..E-X7, exact_divide_state, E-DIV-, T-ODC, T-X-, nnp_arrow_scale, project_with_lift,
check_continuum_lift_fpd); the table of file counts is printed.
Gate. PASS (as a search report): every name has a file count printed for both trees; each name with count 0 is marked
BLOCKED(not in this repo) with a DAG node (not a failure of the law); each name with count > 0 gets run or reported in N7.3.2. FAIL: n/a
(a search cannot fail; the status of each name is the result). Prior estimate from the exploration: only the FPD checker and its review
are present; all other names are absent from the repository and exist only in the uploads and register.

### N7.3.2  Present items replayed read-only (FPD T31, winding engine, generalized K target transport)
Claim: the repository's own checkers connected to Phase 7 (FPD for T31; the winding-engine star-orientation replay; the generalized
K/target transport replay) pass.
Method: run `python3 -B -I tools/check_continuum_lift_fpd.py`, `tools/check_winding_engine.py`, `tools/check_generalized_k_target_transport.py`
with cwd = the replay clone (never the real repository), capture rc and the decisive lines.
Gate. PASS: rc 0 for each and the decisive lines printed (counts compared with the doc: 1,080 signed star-frame queries; the transport
check's 508 target moduli and 143 individually readable are printed beside, not compared with, my 426-target counts: the target lists
differ). FAIL: rc not 0 (reported with the line). Not claimed: that these scripts are the ledger tests T-X-* or T-ODC.

### N7.3.3  100-hop associativity of transduction through derived sister views (RETAIN_K / invert_transduction analogue)
Claim (brief): transduction through a chain of 100 targets, each read from the previous reading's sister view, agrees with the oracle and
is path independent.
Method: chain of exactly 100 distinct targets chosen deterministically: the first 30 integers b >= 2 (ascending, b <= 3,000,000, not a schedule
modulus) with h_b = 292, then the first 31 with h_b = 146, then the first 39 with h_b = 73 (so each h divides the previous one). Hop 1 reads K from the
original sister 584 (`K_overlap`); hop i > 1 reads K ONLY from the shell reading and the previous hop's derived reading (inversion
step: K mod h_(i-1) from the derived value; then the transduction step to target b_i). Each derived reading is added to a State as a sister
view and the State must be admitted by `State.admit()` (independent defect check, which reconstructs X through the other star orientation
and so verifies every derived view) with the first j views added for j in {1, 10, 50, 100} on 600 states, and with all 100 on 3,000 states.
States: 12,000 signed states: dense [-5,000, 5,000), the six lift windows of N7.1.2(e) at 100 states each, LCG seed 700009 samples with
bit length 1..200. Checks per state: all 100 hop values equal the oracle; equal the direct read from the original sisters; random
alternative parents (any earlier hop whose h is a multiple of h_i; LCG seed 700010) give the same value; permuting targets inside each
h-block (LCG shuffle) gives the same values; the State with all 100 views plus the schedule passes `admit()` (checked on 3,000 states).
Mutants (must fail): a derived view corrupted by +1 at hop j in {1, 50, 99} is refused by `admit()` (T05 or T03f) in every tested state and
propagates wrong downstream values on a counted set; a parent whose h does not divide h_i (target with h = 292 read from a view with
h = 73) is refused by the divisibility gate and, bypassed, is wrong on a counted set.
Gate. PASS: 0 disagreements on all checks, all mutants refused / wrong with non-zero counts. FAIL: any disagreement. Recorded, not
predicted: the chain list (printed), states per window, number of admits.

### N7.3.4  Contract analogues of the fault gates (HYPOTHESIS mapping, not the named gates)
Claim: the contract refuses the failure shapes that E-X1..E-X6 describe in the source, where an analogue exists: float injection ->
`State.ingest(cfg, <float>)`, refused at gate 2; unflagged capacity down-projection -> an unreadable target is refused at gate 3 readability
rather than projected; omitted K -> N7.1.3. The mapping is a hypothesis; the named gates remain BLOCKED in N7.3.1.
Analogues tried (source text, rid U05-fifth2-offbyone:0085: missing K raises E-X1, invalid or aliasing moduli raise E-X2, phase-lock
failures raise E-X4; the source names float injection among its fault gates): (1) float injection (E-X6 analogue): `State.ingest` is
given a value of type float, which exists only inside this refusal test (built by integer true division `12 / 4`, no float literal), is
refused with "gate 2", and is never used in arithmetic; (2) aliasing capacity (E-X2 analogue): an unreadable target is refused with
"gate 3 readability" for 20 targets (the 20 smallest refused); (3) phase-lock failure (E-X4 analogue): a sister value shifted by +1 is refused
by "(T05)" when its d > 1 and by "(T03f)" when d = 1, for every schedule sister. E-X1 (missing K) has no contract analogue: the contract
reads K on every transduction, so omission is only possible by a mutant (N7.1.3).
Gate. PASS: each analogue is refused with the expected gate name (counts printed). FAIL: an analogue admitted.

## 3. Hedges that become DAG nodes in result.json (declared in advance)
D-LEDGER (T-ids and their counts not in the repository), D-JOINT (source joint rule vs the contract's single-reading rule; repair =
sister_for), D-EPOCH (convention of the printed epoch formula), D-HOT (hot-lift code not in the repository, definition tested), D-NAMES
(RETAIN_K, invert_transduction, E-X1..E-X6, exact_divide_state, E-DIV-1..5, T-ODC, T-X-*), D-REGISTER (register shard U03 stops at
source line 385: Phase 5 to 9 text has no records), D-FIRSTLIFT (brief's M(M+1) vs the contract's 15,015*M), and one node per criterion that
ends FAIL or BLOCKED.

## 4. Amendments
If a claim or gate must change after results are seen, this file is NOT edited; a new test id N7b gets its own prereg and states why. A
bug found in run.py (my own script) is fixed in run.py and re-run under this same prereg.
