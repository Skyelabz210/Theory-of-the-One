# Status report: working-laws register and CRAM harness (22 Dec 2026)

## 1. The job
Complete the Claude Doc "Working laws: mock theta closure structure and the star lattice"
(rev 80; doc id 3811a9b6-03de-41aa-aba9-a93b40f71c5a; local copy WORKING_LAWS_rev80.md).
- 37 laws (Parts I-V), observations P1-P9, nodes D1-D9, registered predictions in rounds 1-5.
- Method: a subagent swarm tests the register on exact data.
- The Doc is not edited until you approve its content.

## 2. Where the session is (honest assessment)
Over the last several turns the work became harness engineering: the contract kernels v3_1 to v3_3,
controls, the pre-flight and signed handling. That was needed so that residue runs follow your contract,
but it has not moved the register.
- No register law, observation or node has changed status since the swarm reported.
- The Doc is unedited (rev 80).
- The research items you opened (remainder after the closure law, composites and coprimality, the shared
  denominator family) have only partial first results. They are listed in section 5.

## 3. Register work done (swarm plus my spot checks)
All exact integers. Two prime lanes, P1 = 2147145001 and P2 = 2147024881, must agree.
Windows: 1,400,001 coefficients for all 17 series; 4M for 14 non-chi series.

| Item | Result | Status |
|---|---|---|
| Closure law Q:F(l^2 n + r) = +-Q:G(n + t), all families | 444 relations at the uniform 1.4M window (register's 434 reproduces only with chi on the 480k window) | holds in window; the window convention is your call |
| Presence = l inert in Q(sqrt d): d = 10 (A), 5 (B, C), 7 (G) | holds at every prime tested | hypothesis with data |
| Composites (your coprimality point) | all-inert composites close like primes: A 14/14, G 20/20; split-factor composites: A 0/10, G 1/11 (m = 265) | first scan only |
| Twist rule (PM2) | 444/444 laws, 464/464 TWIST predictions (hash 67933156...) | holds |
| M_phi0 -> M_phi1 | 35/35 primes, incl. the 8 where C1 excludes plain phi | holds |
| chi defect 4D_chi = D_f + 3D_theta | 66/66 | holds; explains T6 |
| f + 2psi closes at 36 of 60 absent pair types (where (-2/l) = -1) | controls 0/240 | FITTED (found post hoc) |
| Garvan l = 5 order-7 relations | 0 mismatches, K = 56,000 each (I re-ran) | proved in literature; repo has smoke checks only |
| Order-3 remainder D(n) | 0 below the clock (l^2+5)/6; then a fixed periodic pattern until a 2nd break at (2l^2+1)/3 (l = 13, 17, 29, 37) | order 3 only |
| Shared denominator chi0 / F0 | rebuilt both from one integer table; equal to the data for degrees 0..300 | verified |
| D8 star-lattice footprint | 36 of 102 tests below 1/2040, but random n = 1 mod 12 subsets show the same; star set vs all n = 1 mod 12 gives 0 | proposed P8 OPEN, not lattice-specific |
| D8-1 residue consistency | see section 4 | done |

## 4. CRAM harness work (all in cram_harness/)
| File | sha256 (start) | Role |
|---|---|---|
| contract.py | 5d732c74... | my harness: gates, lazy K, pairwise transduce, signed defect check |
| preflight.py | 3c702701... | fail-closed pre-flight, 50/50 checks, exit 0 |
| v3_1/cram_contract_v3_1.py | 7b4e6418... | your upload, untouched |
| v3_1/cram_contract_v3_2.py | 8457b0e8... | v3_1 + all-gates collection + gate-tag controls (your approved active kernel) |
| v3_1/cram_contract_v3_3.py | d7b758f3... | v3_2 + signed window (E in {0,-1}) + transduce fail-closed + controls from cfg.R. NOT yet approved |
| d8_run/d8_conformant.py, .out | 3c171f1b..., 6a2a9b5e... | D8-1 on authentic signed values |

D8-1 result (v3_3; sisters 3570 and 2717, star 30031; rows loaded independently from n = 0):
23,800,017 rows admitted (4,209,017 negative). 0 mismatches on each check: S6 shell vs the
mod-30030 regen, per prime, signed round trip, transduce 323 and 509. Wall time 262 s.

Open defect in v3_3: on the D8 config it admits 184 of 30,030 single corruptions of the 30031 reading
(v3_2 admits 92). Adding carried rail 37 lowers this to 4, and rails 37 and 73 lower it to 0.

## 5. Not started or unfinished (the research you asked for)
1. Remainder study for orders 5 and 7: same-function pairs (f1, psi1, F1, chi1, phi1, G2), the third
   clock near (3l)^2 on the 4M data, and max|D| against n-range.
2. Composite moduli with a split factor; how laws compose (m = 265 for G is the lead).
3. Numerator-family scan sum q^(a n^2 + b n) D_n over small (a, b): which discriminant tracks which numerator.
4. Is the declared carried prime bright on the star lattice? (23 bright; 17 and 19 dark.)
5. Consolidated table of swarm outcomes scoped by window and convention, then the Doc edit
   (audit's 24 patches plus accepted register patches) after your approval.

## 6. Decisions waiting on you
- Make v3_3 the active kernel, given its weaker check on the star reading?
- chi window convention: mixed (register's 434 / 62 / 331) or uniform 1.4M (442 / 70)?
- Undefined register counts: "60 of 60", "142 order-3", "29 of 29", R4-7, "210 of 210".
- Is node 5b's E_k the Q_k condition of the Watson review's node 5?
