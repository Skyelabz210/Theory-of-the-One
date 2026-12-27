# natalEngine — eight open nodes of the natal run, on his exact engine

Agent `natalEngine` (one of the parallel agents on Anthony Diaz's CRAM program). Nodes taken: N1, N2, N3, N4, N5, N8, N10, N12 (the other nodes of the natal run belong to `natalInstant`).
"The chart" means the chart of the first run; none of its birth values are in this file. Its numbers are in `hold/REPORT_natal_values.md` (not pushed). Every public log is on three synthetic charts S1, S2, S3 (`synthetic_charts.json`), which are nobody's birth data.
The pass and fail text of every node was written before its run (section "Test nodes"); statuses were filled in after. Nothing is BLOCKED on compute: the slowest job was 88 s.

## Results first

Words used (first use): **sign read** = the winding K of one integer on the active star pair, one subtraction (`K_signed`) after admission; no integer is formed. **cell** = the cell [k, k+1) of a ring of N cells that holds an angle (N = 360 is 1 degree; 21,600 is 1 arcminute; 1,296,000 is 1 arcsecond; 1.296e9 is 0.001 arcsecond; 1.296e12 is 0.000001 arcsecond). **cusp** = a house boundary on the ecliptic (six are read: houses 10, 11, 12, 1, 2, 3; the other six are the opposite points). **judge** = the same expressions on plain exact integers, recording every sign read. **engine** = the same expressions on the contract state (every tray moved by the same map, K derived at the read). **notch** (g, n, P) = lattice 2^g finer, series degree n, pi to P decimals; the judge raises it by (+2, +2, +3) until every sign read decides. **rung** r = the star-pair size: rung 3 is about 2^119, 4 about 2^238, 5 about 2^476, 6 about 2^952, 7 about 2^1904, 8 about 2^3808 (cost accounting; the tower goes on). **wrong** = the engine cell differs from the comparator by one or more cells where the comparator value is farther from the shared cell edge than the comparator's own tolerance; **off by one** = differs by exactly one cell and the comparator value is within its tolerance of the shared edge; counted apart. **baseline (IEEE 754)** = floating point comparators, in functions named `baseline_ieee754_*` only: (a) an own port of the house definitions, (b) the app's own house code run by node on the same clocks. Control names (instance contract): T05 = an incompatible pair of states is refused; T08b = a step on a single tray is refused; O8 = a reading with a foreign tag spliced in is refused; T03f = the star-pair defect check catches an off-by-one error (8486 of 8486 caught).

| node | status | result | grade / axis / comparator | where |
|---|---|---|---|---|
| N1 other quadrant systems (Koch, Campanus, Alcabitius, Topocentric, Morinus, Meridian, with Regiomontanus and Placidus) | **PASS** | 8 systems x 6 cusps x {1 degree, 1 arcsecond} on S1, S2, S3: **96 equal / 0 off by one / 0 wrong per chart (288 / 0 / 0 in all) against each** of baseline (IEEE 754) own float port and baseline (IEEE 754) app code; engine = judge on every sign read of every run; four controls hold. The chart: 96 / 0 / 0 against each, and 48 / 0 / 0 on the all-nodes route. S1, eight systems in one run: 48 / 0 / 0 at 1 degree, 1 arcminute, 1 arcsecond, 0.001 arcsecond. | MEASURED; axis: cell equality and sign-read cost; comparators: judge, baseline (IEEE 754) x2 | `log_n1_systems_synthetic.txt`, `log_n1_scaling_synthetic.txt`, `hold/log_n1_systems_chart.txt` |
| N2 bracket cost of one cusp: integer-arctangent candidate, two edge reads | **PASS** | **29 sign reads for the 10 cusps** of Regiomontanus + Placidus at every one of 5 resolutions: 2 reads per closed-form cusp, 4 per Placidus cusp (2 own + its root bracket's 2), plus 1 shared polar read; 0 fallbacks; 10 of 10 certified on the first candidate; bisection route 196 / 343 / 483 / 707 / 913 reads. Eight systems at 1 arcsecond: 93 reads for 40 cusps (histogram 2 reads: 28 cusps, 4 reads: 12 cusps), 0 fallbacks. Ten perturbed candidates all end at the judge's cell. | MEASURED; conditions: S1, S2, S3, the chart; comparator: judge/bisection cells | `log_n2_hint_synthetic.txt`, `hold/log_n2_hint_chart.txt` |
| N3 rational half-angle brackets | **PASS** (cusp layer and the chart's every read); **exception measured on S1** (see N3b) | cusp-layer largest sign-read integer 236 / 428 / 368 / 405 / 559 bits at the five resolutions (series route 1,230 / 4,219 / 4,400 / 5,081 / 7,064). The chart at 1 arcsecond: every sign-read integer of the all-nodes run at most **844 bits** (first run: 3,304). Perturbed witnesses refused every time they moved. | MEASURED; comparator: series route; judge | `log_n3_rational_brackets_synthetic.txt`, `hold/log_n3_rational_brackets_chart.txt` |
| N4 lifting bound | **PASS** | the chart: clock layer rung **4 -> 3**; nutation layer rung 5 and cusp layer rung 7 unchanged; cells equal; 0 sign differences; shadow checks pass in all four variants. Mechanism measured: in the four charts run, the rung-4 clock layer under the first run's bound appears exactly for the two whose shifted instant is negative (before J2000.0: S2 and the chart); S1 and S3 are on rung 3 under the first run's bound already. | MEASURED; 3 synthetic + chart, 4 variants each | `log_n4_bound_synthetic.txt`, `hold/log_n4_bound_chart.txt` |
| N5 declared sister D x L | **PASS** | boundary reads (K.X) before the cusps **8 -> 0** at all five resolutions on S1 and on S2, S3, the chart at 1 arcsecond; cells equal the first route; (t, e) intervals identical; four controls hold with the two extra sisters; cost: sign reads 29 -> 31 (two interval-product reads of the nutation sums), tray steps +20. | MEASURED | `log_n5_native_clocks_synthetic.txt`, `hold/log_n5_native_clocks_chart.txt` |
| N8 polar bracket (0, 60 degrees) | **PASS** | 36 runs below the circle (obliquity 23.44 degrees, circle at 66.56 degrees; both hemispheres; 17 latitudes; 2 sidereal angles): engine = judge, no wrong cell against either baseline. **32 of 32** runs at or above the circle refused by the engine's own read; the first run's route (end reads only) still returned cells in 14 of those 32. | MEASURED; baseline (IEEE 754) x2 | `log_n8_polar.txt` |
| N10 compiled build (C on GMP) | **PASS** | C replay of the recorded tray steps: **3.4x to 7.1x tray steps per second** against the contract in Python on S1 (3.1x to 6.6x on the chart); 0 reads differ in C and 0 in Python replay; the four controls and the oracle hold in C (18,861 checks, 0 disagree). | MEASURED (timings are wall clock on a shared 2-core machine at nice 10) | `log_n10_compiled_synthetic.txt`, `hold/log_n10_compiled_chart.txt`, `c/natal_replay.c` |
| N12 winding class beside the lane, cusp traced back to the instant | **PASS** | lap read through the declared sister QQ x 2^20: engine = judge = floor(TH / QQ) mod 2^20; one cusp cell plus the lap returns **1 candidate instant** at 1 arcsecond and the engine check passes; address of the recovered instant equals the address of the instant (S1, S2, and the chart for 3 systems). Without the lap, instants sharing the cell (exact count on 81 days): S1 Regiomontanus h1: 356 at 1 arcminute, 7 at 1 arcsecond. | MEASURED; scaled counts ARITHMETIC | `log_n12_trace_synthetic.txt`, `hold/log_n12_trace_chart.txt` |

All eight nodes together (chart S1, first run's route against N4 + N2 + N3 + N5; `log_combined_synthetic.txt`; cell "all nodes together against the first run's route at five resolutions"):

```
  resolution                notch  reads (first run)  max bits  cusp rung  clock rung  tray steps  engine ms  X reads  reads cusp+cert (all nodes)  max bits cusp/cert  cusp rung  clock rung  tray steps  engine ms  X reads  cells equal  controls
  1 degree              (2, 7, 9)                196     1,235          6           3       8,226        169        8                        29+84             236/504          6           3       3,810        172        0          yes       yes
  1 arcminute         (8, 13, 17)                343     4,231          8           3      25,708        546        8                        29+92           428/1,394          7           3       6,438        280        0          yes       yes
  1 arcsecond         (9, 13, 16)                483     4,417          8           3      35,596        853        8                        29+92           368/1,093          7           3       5,634        216        0          yes       yes
  0.001 arcsecond     (9, 13, 17)                707     5,108          8           3      50,257      1,249        8                        29+94           405/1,261          7           3       5,712        293        0          yes       yes
  0.000001 arcsecond  (9, 15, 20)                913     7,101          8           3      75,895      2,071        8                        29+94           559/2,198          8           3       7,344        771        0          yes       yes
```

The chart, Regiomontanus + Placidus + all other systems, 1 arcsecond (cell "the chart's twelve cusps in eight systems on all nodes together against the first run's route"; numbers only, the cusps are in `hold/`): cells of the all-nodes route equal the first run's route: True; engine = judge on every sign read: True; baseline (IEEE 754) own float port 48 / 0 / 0, app code 48 / 0 / 0; first run's route: notch (7, 11, 13), 1,436 reads, 80,834 tray steps, largest sign-read integer 4,131 bits, rung 8, 8 boundary reads; all nodes: notch (7, 11, 13), **301 reads** (93 cusp + 206 certificate + 2 clock), **9,294 tray steps, largest integer 844 bits, rung 6, 0 boundary reads**.

Timing columns (`ms`) are wall clock on a machine shared by about a dozen agents (load average about 5.5 at the start); compare within a row, not across logs. Reads, bits, steps and rungs are exact and repeat.

## Scaling tables (exact), chart S1

### N1 — all eight systems in one run (48 cusps; shared Midheaven and Ascendant read once)

Cell "N1 eight systems on three synthetic charts, scaling table and the chart, baseline labels, logs rewritten":

```
  resolution 1 degree (N = 360)        notch (8, 13, 18)    reads    657   max bits 5,251  rung 8  steps  43,318  ms 2,680   baseline float port 48/0/0   baseline app code 48/0/0
  resolution 1 arcminute (N = 21,600)  notch (12, 17, 23)   reads  1,090  max bits 8,979  rung 9  steps  91,165  ms 5,255   48/0/0   48/0/0
  resolution 1 arcsecond               notch (9, 13, 16)    reads  1,495  max bits 5,522  rung 8  steps  95,164  ms 4,508   48/0/0   48/0/0
  resolution 0.001 arcsecond           notch (9, 13, 17)    reads  2,233  max bits 6,385  rung 8  steps 139,016  ms 7,075   48/0/0   48/0/0
```

Per system at 1 arcsecond (S1, bisection route; `log_n1_systems_synthetic.txt`): sign reads meridian 186, morinus 186, regiomontanus 191, campanus 189, topocentric 191, koch 220, alcabitius 230, placidus 357 (notches (5, 9, 10) to (9, 13, 16)); every row 6 / 0 / 0 against both comparators, engine = judge, controls hold.
Findings: **Campanus is a closed form: it needs no extra bracket** (the brief said one more); Koch needs one root bracket (the Midheaven's semi-arc, m = 0), Alcabitius one (m = 3), Placidus four (m = 1, 2, -2, -1). Comparator agreement before the runs (cell "baseline (IEEE 754) spread of the app's code against the own float port for eight systems"; 77 cases, 11 latitudes x 7 sidereal angles): closed forms differ by at most 2.160e-12 degrees (Koch), Placidus by at most 1.702e-07 degrees at latitude -66.5 (the app's own iteration); both are below the tolerances fixed beforehand (1e-9 and 3e-7 degree), so no case was classed off by one.

### N2 — hint plus two edge reads

Cell "N2 hint plus two edge reads at five resolutions, eight systems, perturbed candidates; log written":

```
  resolution                notch  reads bisection  reads hint  cusps  max reads/cusp  min  fallbacks  first-try cells  max bits bis  max bits hint  steps bis  steps hint  ms bis  ms hint  cells equal
  1 degree              (2, 7, 9)              196          29     10               4    2          0            10/10         1,235          1,230      8,226       3,072     170       60          yes
  1 arcminute          (8, 13, 17)              343          29     10               4    2          0            10/10         4,231          4,219     25,708       5,736     597      125          yes
  1 arcsecond          (9, 13, 16)              483          29     10               4    2          0            10/10         4,417          4,400     35,596       5,736     790      138          yes
  0.001 arcsecond      (9, 13, 17)              707          29     10               4    2          0            10/10         5,108          5,081     50,257       5,736   1,281      127          yes
  0.000001 arcsecond  (9, 15, 20)              913          29     10               4    2          0            10/10         7,101          7,064     75,895       6,624   2,145      141          yes
```

Hint route: reads constant at 29; tray steps 3,072 -> 6,624 (grows with the notch, not with the number of cells); bisection reads 196 -> 913 (about 2 per doubling of the ring). The 29 = 6 closed-form cusps x 2 + 4 Placidus cusps x 2 + 4 root brackets x 2 (the 6-line histogram: 2 reads for 6 cusps, 4 reads for 4 cusps) + 1 polar read. S2 and S3 give the same histogram at 1 arcsecond; eight systems at 1 arcsecond: 1,495 -> 93 reads, 95,164 -> 13,716 tray steps, 2,325 -> 304 ms, 0 fallbacks.
Negative test, candidate moved (chart S1, 1 arcsecond; every row: cells = judge, engine = judge):

```
  candidate +1 cell / -1 cell        59 reads   0 fallbacks            candidate +2 / -2 cells        89 reads   candidate +3 cells   119 reads
  candidate in another quadrant (+N/4)   475 reads  10 fallbacks      candidate on the opposite point (+N/2)  475 reads  10 fallbacks
  root bracket moved +1 cell     191 reads  4 fallbacks              root bracket moved -5 cells   195 reads  4 fallbacks     both (+2 cells, root +1)  251 reads  4 fallbacks
```

A moved candidate costs 30 more reads per cell of error across the 10 cusps (3 per cusp: the edge reads refuse it and the next candidate is read), never a wrong cell.

### N3 — rational half-angle brackets

Cell "N3 rational half-angle brackets at five resolutions, bits by layer, perturbed witnesses; log written" (hint route; "cusp" = reads of the cusp cross products; "certificate" = the reads that certify each rational, counted apart):

```
  resolution                 notch  series reads  series max bits  RB cusp reads  RB cusp max bits  RB certificate reads  certificate max bits  fixed angles  steps series  steps RB  ms series  ms RB  RB rung  cells equal
  1 degree              (4, 9, 12)            29            1,230             29               236                    84                   504            42         3,072     3,790         98    254        5          yes
  1 arcminute         (10, 15, 20)            29            4,219             29               428                    92                 1,394            46         5,736     6,418        334    732        6          yes
  1 arcsecond          (9, 13, 16)            29            4,400             29               368                    92                 1,093            46         5,736     5,614        360    426        6          yes
  0.001 arcsecond      (9, 13, 17)            29            5,081             29               405                    94                 1,261            47         5,736     5,692        315    577        6          yes
  0.000001 arcsecond  (11, 17, 23)            29            7,064             29               559                    94                 2,198            47         6,624     7,324        277    962        7          yes
```

Bisection route at 1 arcsecond: cusp reads 486 (largest 383 bits, series 4,417), certificate reads 682 (largest 1,096 bits, 341 fixed angles), cells equal.
Perturbed witness (a certified rational moved outside its bound): t1 12 of 12 refused by the judge and 4 of 4 on the engine; t2 11 of 11 moved witnesses refused (judge), 3 of 3 (engine); 1 angle of 12 (and 1 of 4) was unchanged by the poison because its bound is exactly 0 (not a violation, counted apart); 0 accepted.
**Cost: the certificate reads are as large as the notch makes them.** A certificate integer is a sum over the series over the common denominator D = B^n n! (B = 10^P x L). Cell "bit length of the series denominator at the notches of N3": D has 1,105 bits at notch (9, 13, 16) and 801 bits at notch (7, 11, 13); the largest certificate integers measured are 1,093 and 817 bits. On S1 at 1 arcsecond the judge needed notch (9, 13, 16), so the full-run largest integers are 1,093 (certificate) and 1,122 (nutation-sum clock read), both above 1,000; the cusp layer is 368. On the chart the notch is (7, 11, 13) and the largest integer of the whole run is 844. That is test N3b (below).

### N4 — lifting bound

Cell "N4 four lifting variants on three synthetic charts and the chart, logs rewritten" (S1, S2, S3 and the chart; `log_n4_bound_synthetic.txt`, `hold/log_n4_bound_chart.txt`; the rewrite is line for line the log written before). Variants: first run (operand keeps its lifted state, bound (|k|+1)P); balanced bound (if 2g >= P then kb = k + 1 and r = P - g, else kb = k and r = g; bound r + 1 if kb = 0 else (|kb| + 1)P — the winding counted from the signed shell reading); and both without the operand keeping its lifted state:

```
S2 (instant before J2000.0)                                    clock rung  nutation rung  cusp rung  tray steps   lifts  cells = first run  sign diffs  shadow check
  first run: operand keeps its lifted state, bound (|k|+1)P           4              5          7      28,665   8,684               True           0        passes
  balanced bound, operand keeps its lifted state                      3              5          7      28,665   8,670               True           0        passes
  first-run bound, operand not changed by a lift                      3              5          7      28,665  23,463               True           0        passes
  balanced bound, operand not changed by a lift                       3              5          7      28,665  23,469               True           0        passes
S1 and S3 (instants after J2000.0): clock rung 3 in all four variants (S1: 35,596 steps, 11,154 lifts; S3: 28,775 steps, 8,755 / 8,753 lifts).
```

Mechanism: a small negative value has winding -1 on every rung, and the first run's bound turns that into 2P; with the operands keeping their lifted state the product bound passes 2^238 and the clock layer sits on rung 4. The balanced bound counts the sign (k = -1 with a small remainder gives r = g) and the product stays inside rung 3. The tray steps are identical in all variants of one chart; only lifts differ. Shadow check: after every step the boundary read equals the plain integer (clock layer, all variants, all four charts).

### N5 — declared sister D x L

Cell "N5 native clocks on three synthetic charts, setup report with sisters and controls; log written" (S1; hint route; first route = boundary reads between the layers):

```
  resolution          notch         X reads  sign reads  rung  tray steps  engine ms        X reads  sign reads  rung  tray steps  engine ms   cells equal  controls
  1 degree        (2, 7, 9)        8   29   6   3,072   228      0   31   6   3,092   176     yes  yes
  1 arcminute     (8, 13, 17)      8   29   8   5,736   368      0   31   8   5,756   326     yes  yes
  1 arcsecond     (9, 13, 16)      8   29   8   5,736   318      0   31   8   5,756   347     yes  yes
  0.001 arcsecond (9, 13, 17)      8   29   8   5,736   305      0   31   8   5,756   420     yes  yes
  0.000001 arcsec (9, 15, 20)      8   29   8   6,624   468      0   31   8   6,644   555     yes  yes
  S2 1 arcsecond  (7, 11, 13)      8   29   7   4,848   256      0   31   7   4,868   291     yes  yes
  S3 1 arcsecond  (7, 11, 13)      8   29   7   4,906   363      0   31   7   4,926   368     yes  yes
```

The brief's "about 8 to 11" boundary reads: the first route in this library has 8. Cost: 2 more sign reads (the interval product rule of the nutation sums, phase "clock", 525 to 2,236 bits depending on the resolution) and 20 more tray steps; benefit: the boundary read is out of the run.

### N8 — polar bracket

`log_n8_polar.txt` (cell "N8 polar scan with baseline labels, cost on the approach to the circle, root counts above it; log rewritten"):

```
SUMMARY: 36 runs below the circle, every one with engine = judge and no wrong cell against the baseline (IEEE 754) float port or app code: True; 32 runs at or above the circle, refused by the engine's own read: 32 of 32; the unchecked first-run route still returned cells in 14 of them
  66.56 minus (degrees)        notch  raises  sign reads  max bits  rung  engine ms
  1                      (7, 11, 13)       1         331     3,201     7        455
  0.1                    (7, 11, 13)       1         335     3,201     7        434
  0.01                   (7, 11, 13)       1         358     3,201     7        491
  0.001                  (7, 11, 13)       1         374     3,303     7        487
  0.0001                 (7, 11, 13)       1         384     3,405     7        490
  0.00001                (7, 11, 13)       1         389     3,551     7        548
```

The rule is one sign read of cos(eps + |phi|) = cos eps cos|phi| - sin eps sin|phi| (> 0 iff tan eps tan|phi| < 1), made before any bracket. At exactly 66.56 degrees the read is undecided on every lattice tried and the engine refuses (the app's limit is exclusive and returns cusps there). Above the circle the baseline (IEEE 754) root count of the four semi-arc equations on (0, 60 degrees) (20,000-point grid, `log_n8_polar.txt`) is 1 root each at 66.5601 to 66.57 for most angles, then 0, 1, 2 or 3 roots with the end signs failing from 66.57 to 89 (for example north 80 degrees, sidereal angle 1058/5: 0 / 0 / 1 / 3 roots, 0 of 4 end signs): existence and uniqueness fail above the circle, which is why the refusal is the right answer. Scope of the claim, measured: the refusal rule is a sufficient guard; in the sliver 66.5601 to 66.57 degrees the bracket still holds one root for the sampled angles and the engine refuses anyway.

### N10 — compiled replay

Cell "N10 compiled replay of the recorded tray steps against the interpreted contract, six tapes; log written" (S1; Regiomontanus + Placidus):

```
  route                    resolution        notch  rung  tray steps  reads replayed   C ms  Python replay ms  C steps/s  Python steps/s  speed-up  C reads differing  Python-replay reads differing
  hint route                 1 degree    (2, 7, 9)     6       3,072              50   15.5              53.0    197,874          58,010      3.4x                  0                              0
  hint route              1 arcsecond  (9, 13, 16)     8       5,736              50   31.1             133.9    184,485          42,852      4.3x                  0                              0
  hint route       0.000001 arcsecond  (9, 15, 20)     8       6,624              50   37.8             173.0    175,220          38,284      4.6x                  0                              0
  bisection route            1 degree    (2, 7, 9)     6       8,226             217   38.0             191.0    216,212          43,076      5.0x                  0                              0
  bisection route         1 arcsecond  (9, 13, 16)     8      35,596             504  205.4             966.1    173,280          36,843      4.7x                  0                              0
  bisection route  0.000001 arcsecond  (9, 15, 20)     8      75,895             934  518.7           3,666.0    146,330          20,702      7.1x                  0                              0
control distinct primary tuples 30030 | T05 incompatible pair refused 1 | T08b single-tray step refused 1 | O8 foreign splice refused 1 (4 splices) | T03f off-by-one caught 8486/8486 | oracle transduction and boundary read: 18861 checks, 0 disagree
```

Compiled side: ingest, add / sub / mul / add-constant / multiply-constant / negate on every tray, lifts, admission (tag, lane and sister locks), sign reads, cell reads through a declared sister with `mpz_invert` of M/d mod the sister (the contract's `pow(M // d, -1, a)`), and the four controls plus the oracle. Python side that stays: the plain-integer bound that decides the lift count, and the series construction. Steps per second in C range from 146,330 to 216,212 across the six tapes; the Python replay ranges from 20,702 to 58,010 (the slowest tape is the longest, 75,895 steps, with the largest notch).

### N12 — lap and instant

Claude's framing: the lap W = floor(TH / QQ) mod 2^20 is the winding class of the sidereal angle over the turn QQ, carried beside the lane by reading the declared sister QQ x 2^20 (d = 30): W = (transduce(S) - transduce(q)) // q, no inverse beyond the contract's `pow(M // d, -1, a)` inside `transduce`.

Cell "N12 trace rerun with exact per-day counts on the synthetic charts and the chart; logs rewritten" (S1, Regiomontanus h1, 1 arcsecond):

```
  forward on the engine: sister QQ x 2^20 declared (d = gcd(M, A) = 30 as for QQ x L); lap read: engine 4561 = judge 4561 (True); controls hold: True; sign reads 2; the lap costs 2 transductions and one integer division, no inverse
  lap equals floor(TH / QQ) mod 2^20 on plain integers: True
  window of the lap: 86,164 integer seconds (one sidereal day)
  bisection inside the window: 19 forward evaluations; candidate instants with the observed cell: 1
  engine check of the candidates (cell and lap): 1 pass; recovered instant equals the instant: True
  address of the recovered instant (shell reading mod 2,730, lane 11, 11-sheet): (2099, 2, 2); address of the instant: (2099, 2, 2); equal: True
  cells on the ring  days scanned  instants with this cell  per day (exact fraction, decimals truncated)  scaled to 200 years (73,050 days), floor: ARITHMETIC
  21,600                       81                      356                               356/81 = 4.3950                                               321,059
  1,296,000                    81                        7                                 7/81 = 0.0864                                                 6,312
```

S1 Placidus h11: same lap, 1 candidate, address equal (11 sign reads); S2 Regiomontanus h1: lap 1047051 = judge, 1 candidate, address (2601, 5, 0) equal. With the lap read the search is one day of 86,164 seconds, 18 or 19 forward evaluations, and a 1-arcsecond cell holds 1 integer instant in it; without it the cell is shared by the counts above. On the chart the same holds for Regiomontanus h1, Placidus h11 and Koch h10 (`hold/log_n12_trace_chart.txt`).

## Setup report (instance contract; cell "N5 native clocks on three synthetic charts, setup report with sisters and controls; log written")

Contract: `theory-of-the-one/AGENTS.md` loaded as written by `exec`; SHA-256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea. Four negative controls ran with `ct.run_controls(cfg)` before every engine run (each run's record carries them).

```
  primary Safe Basis (2, 3, 5, 7, 11, 13), M = 30,030, intact; extension lanes (17, 19)
  sister 34: d = gcd(M, A) = 2, lanes guarded [2]
  sister 57: d = gcd(M, A) = 3, lanes guarded [3]
  sister 115: d = gcd(M, A) = 5, lanes guarded [5]
  sister 203: d = gcd(M, A) = 7, lanes guarded [7]
  sister 341: d = gcd(M, A) = 11, lanes guarded [11]
  sister 481: d = gcd(M, A) = 13, lanes guarded [13]
  sister 1652990976000000: d = gcd(M, A) = 2,730, lanes guarded [2, 3, 5, 7, 13]
  sister 168-bit modulus: d = gcd(M, A) = 30, lanes guarded [2, 3, 5]
  sister 1306-bit modulus: d = gcd(M, A) = 30,030, lanes guarded [2, 3, 5, 7, 11, 13]
  sister 2411-bit modulus: d = gcd(M, A) = 30,030, lanes guarded [2, 3, 5, 7, 11, 13]
  starting offset: the instant X (UT seconds since Julian Day 0.0), source tag 'chart instant X ...: public synthetic chart S1'; declared dependent registers: 73 (calendar), 487 (clocks)
  K reads and transductions that run: K_signed at every sign read; transduce through q x L (cell) and through q; lap through S (N12)
  controls: distinct primary tuples 30030; T05 incompatible pair refused True; T08b single-tray step refused True; O8 foreign splice refused True; T03f off-by-one caught 8486/8486; oracle (transduction, boundary read) agree
```

The 168-bit sister is QQ x L (the cell sister, d = 30); the 1306- and 2411-bit sisters are QU x L and QUD x L, the two declared for N5 (not present on the first route); N12 adds one more, QQ x 2^20 (d = 30). No lane modulus is a prime power; Safe Basis M = 30,030 is unbroken; the extension lanes 17 and 19 sit on top. Every step is one map applied to every tray of a state (lanes, shell, adjacent, low, sisters, star pair); the star pair lifts P -> P(P+1) as a map on all trays before a step that needs room; K is derived at each read by one subtraction on the active pair and is not stored; the shadow check (boundary read equals the plain integer after every step) passes.

## Claude's choices (each with how to undo)

1. **Public synthetic charts S1, S2, S3** carry every public log; the chart's runs are in `hold/`. Undo: `nn.chart_of('HOLD')` runs the same drivers on the chart.
2. **Balanced lifting bound** for N4 (the default `bound_mode='balanced'` in the new drivers); undo: `bound_mode='n1'` is the first run's bound, kept and measured side by side.
3. **Sticky lifting** (an operand that was lifted keeps its lifted state, as the first run does); undo: `sticky=False` (4 variants measured in N4).
4. **Certified rational witnesses used as brackets** (N3): each simplest rational t1 <= tan(r/2) <= t2 is certified by an engine sign read, so a witness is a bound proved by a read, not a rounded value; your "no rounding" rule is read as "no unproved approximation". Undo: `prov='series'` is the alternating-partial-sum route with pi between two integers.
5. **Hint then certify** (N2): the candidate cell comes from an integer arctangent on plain integers, trusted for nothing: only the two edge reads decide, and a refused candidate moves at most 4 times before bisection. Undo: `hint=False`.
6. **Polar rule** (N8): one read of cos(eps + |phi|) before the brackets; undo: `check_polar=False` (the first run's route).
7. **Lap modulus 2^20** (N12): the lap is read through the sister QQ x 2^20 (about +-1,435 years of sidereal turns); undo: another power of two in `LW`. The lap window and the monotone bisection inside it use plain integers as a hint; every candidate is verified on the engine (cell and lap).
8. **N10 scope**: the compiled side replays the recorded tray steps of an engine run with its controls; the plain-integer bound computation and the series construction stay in Python. Undo: extend `c/natal_replay.c` to derive each lift count from the shell reading.
9. **Comparator tolerances fixed before the runs**: closed forms 1e-9 degree, the app's Placidus iteration 3e-7 degree. They were never needed: no run produced an off-by-one case.
10. **Cost numbers of the chart appear in this file** (reads, bits, steps, rungs, rung changes) because the gates are stated on them; every natal value (cusps, instant, lap, address) is only in `hold/`. Undo: move the lines named "the chart" to `hold/REPORT_natal_values.md`.
11. **Notch escalation** by the judge (+2, +2, +3 per raise), the first run's rule.

## Friction as tests

| node | claim | test | pass | fail | status |
|---|---|---|---|---|---|
| N3b | Every sign-read integer of the all-nodes run, certificate and clock reads included, stays under 1,000 bits at 1 arcsecond whatever notch the data needs. | S1 (needs notch (9, 13, 16)); the chart (notch (7, 11, 13)); largest integer per phase | every phase under 1,000 bits | any phase at 1,000 bits or more | **FAIL on S1** (certificate 1,093, clock 1,122); PASS on the chart (844). A new design is the next test: bracket each rational with a series of fewer terms by halving the argument before the series, or decouple the certificate precision from the lattice. PENDING |
| N1-Campanus | The brief: Campanus needs one more bracket (as Koch does). | Campanus as a closed form of sine and cosine, 3 synthetic charts and the chart, N = 360 and 1,296,000 | cells equal both baselines with no extra bracket | any wrong cell | **PASS** (6 / 0 / 0 in every run): no extra bracket needed |
| N4a | The first run's rung-4 clock layer is caused by the bound alone. | 4 variants x 4 charts | clock rung 3 whenever the bound is balanced | rung 4 under the balanced bound | **PASS**, scope refined: in the four charts run, rung 4 appeared only with a negative shifted instant and an operand that keeps its lifted state |
| N8a | The first run's end reads alone (f(0) > 0 > f(60 degrees)) guard the Placidus bracket. | the same scan without the polar read | refused wherever the circle is crossed | a cell returned at or above the circle | **FAIL**: 14 of 32 runs at or above the circle returned cells; the new read refuses 32 of 32. PASS for the new read |
| N5a | Native clocks add no sign reads. | sign reads with and without the declared sisters | equal counts | more reads | **FAIL by 2** (29 -> 31); the two reads are the interval product rule of the nutation sums |
| N10a | The plain-integer bound computation can leave the compiled side. | compiled replay of the tape | tape replays with 0 differing reads | any difference | **PASS** as scoped (the bound stays in Python); the full-C engine is PENDING |

## Rule conflicts noticed

- The brief's N1 text says Koch and Campanus each need one more bracket; Campanus needs none (closed form, verified against both baselines).
- "No rounding" against rational witnesses: read as bracketing proved by engine sign reads (choice 4).
- Timings in N10 and the `ms` columns use wall-clock floats; they measure, they do not compare values, and they are outside the exact path. No float is on the exact path: `natal_lib.py`, `natal_systems.py` and the driver functions contain no float literal or `float()` call; every float use sits in a function named `baseline_ieee754_*` (syntax-tree scan of the delivered files, cell "scan of the delivered code for float use outside the baseline functions": 0 float calls, `round` calls or float literals outside; the 7 true divisions outside are `Fraction` arithmetic on the latitude, lattice angles and rational tangents).
- The first draft of this file (the table written before the runs) put the app's largest Placidus spread at latitude 66.5 degrees; the measured largest is 1.702e-07 degree at latitude -66.5 (southern hemisphere), corrected in the tolerance line below.

## Test nodes (written before the runs; pass and fail text unchanged, statuses updated)

| node | claim (plain words) | test | pass | fail | status |
|---|---|---|---|---|---|
| N1 | The six other quadrant systems (Koch, Campanus, Alcabitius, Topocentric, Morinus, Meridian) read their cusp cells on the same engine by sign reads. | Same sign-read route; Koch and Campanus need one more bracket each. Three synthetic charts and the chart, N = 360 and 1,296,000. | engine cells equal judge cells on every cusp; no cell **wrong** against the app's code and the own float port; off-by-one cases listed; four controls hold; engine signs equal judge signs | any engine/judge difference; any wrong cell | **PASS** (Campanus needed no extra bracket; see N1-Campanus) |
| N2 | A candidate cell from an integer arctangent, certified by two sign reads at its two edges, gives the same cell as bisection with 2 to 4 sign reads per cusp (bisection: about 30 closed form, about 70 Placidus). | hint mode; reads counted per cusp (a semi-arc cusp counts its root bracket's two reads too); negative test: candidates moved by +-1, +-2 cells and into another quadrant must be refused or corrected, never returned | same cells as bisection; at most 4 reads per cusp; 0 fallbacks to bisection; every perturbed candidate ends at the judge's cell | any wrong cell; more than 4 reads; a perturbed candidate accepted | **PASS** |
| N3 | Bracketing each fixed angle between two rational points of the circle once makes the cusp sign reads short products. | rational-bracket provider (each witness certified by two engine sign reads, counted apart from cusp reads) | same cells; cusp-layer sign-read integers under 1,000 bits at 1 arcsecond (series route: up to 3,304 bits); a perturbed witness is refused every time | any cell differs; 1,000 bits or more (then the measured table and its cause); a perturbed witness accepted | **PASS** on the pass text (cusp layer 368 bits on S1, 312 on the chart; witnesses refused); the "1,000 bits or more, then table and cause" branch is recorded for S1's certificate and clock reads: N3b |
| N4 | The 152-bit clock polynomials sit on rung 4 only because the lifting bound is conservative; rung 3 holds them. | bound the step from the winding as the contract's own step does (counting the winding from the signed shell reading); shadow check (boundary read equals the plain value after every step) | clock layer on rung 3; cusp layer rung and cells unchanged; shadow checks pass | clock layer still on rung 4; a shadow check fails; any cell changes | **PASS** |
| N5 | Declaring the sister D x L between the nutation layer and the cusp layer lets the cell be read through it with no boundary read before the cusps. | native clocks; count boundary reads (X) before the cusps | same cells; 0 boundary reads before the cusps (first run: 8 to 11); controls hold with the extra sisters | boundary reads above 0; any cell differs; a control fails | **PASS** |
| N8 | The Placidus bracket (0, 60 degrees) holds a sign change only below the polar circle. | latitudes up to 66 degrees and past (both hemispheres, near-critical, 67, 70, 80, 89), several sidereal angles | cells inside the baseline below the circle; PolarRefusal (no cell) at and above it; no wrong cell anywhere | a cell returned above the circle; a wrong cell below it | **PASS** (the claim's wording is refined: the rule is a sufficient guard, see N8) |
| N10 | A compiled build (C) of the contract-side computation runs more tray steps per second than the interpreted one. | replay the recorded step tape of the engine run in C (GMP), four controls in C, differential check of every sign | same signs on every read; four controls hold; tray steps per second reported | any sign differs; a control fails | **PASS** |
| N12 | Carrying the winding class beside the lane through a read gives the instant back: a cusp cell traces to the instant's address. | lap count by (transduction mod S - transduction mod q) / q, no inverse; cell + lap -> candidate instants -> forward check | the instant's address recovered uniquely from one cusp's readings, and the forward run returns the same cell; candidate counts with and without the lap reported | not unique, or a recovered instant differs | **PASS** |

Comparator tolerances (fixed before the runs): closed forms 1e-9 degree; the app's Placidus iteration 3e-7 degree (the measured spread of the app against the own port is 1.702e-07 degree at latitude -66.5, cell "baseline (IEEE 754) Placidus spread of the app's iteration against the own float port by latitude").

## Files

Code (generic; no birth data): `natal_lib.py` (contract loader, model, engine, kernels, series and rational providers), `natal_systems.py` (the eight systems, hint, polar rule, the run record), `natal_nodes.py` (drivers of the eight nodes), `natal_baseline_ieee754.py` (baseline (IEEE 754) functions), `c/natal_replay.c` (N10), `app_copy/app_probe.mjs`, `app_copy/houses_probe.mjs`, `app_copy/timescale.js` (copy of the app's house code with the clocks supplied; the original is untouched), `synthetic_charts.json`.
Public logs: `log_n1_systems_synthetic.txt`, `log_n1_scaling_synthetic.txt`, `log_n2_hint_synthetic.txt`, `log_n3_rational_brackets_synthetic.txt`, `log_n4_bound_synthetic.txt`, `log_n5_native_clocks_synthetic.txt`, `log_n8_polar.txt`, `log_n10_compiled_synthetic.txt`, `log_n12_trace_synthetic.txt`, `log_combined_synthetic.txt`, `log_baseline_ieee754_app_vs_port.txt`.
Hold (not pushed): see `MANIFEST.md`.
Run any driver from a cell that starts in `/home/claude/results`: `sys.path.insert(0, '/home/claude/results/natalEngine'); import natal_nodes as nn; text, data = nn.n2_hint(nn.chart_of('S1'))`.
