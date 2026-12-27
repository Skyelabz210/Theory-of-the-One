# Ramanujan's solo equations on the CRAM trays

Ledger, check-off against the system, the invariant, and the runs. 25 December 2026; a second pass the same evening added paper 18 in full and the finite identities of paper 21 (sections 6.7 to 6.11); a third pass ran the table of sums of 2s squares by the fifth operator's step (section 6.12); a fourth ran the star lift at 36/37 on the weight (section 6.13).

Repo read at main `0433d10` and the two branches ahead of it (`claude/focused-maxwell-me2fw6`, `claude/zealous-cannon-fkrxfy`); nothing in the repo was changed. Where a sentence says "mine", it is Claude's reading or choice, and section 8 gives its undo. Words used: a *lane* is one prime of the Safe Basis 2, 3, 5, 7, 11, 13 or a prime carried on a sister tray; a *lock* is a class of addresses where a lane reads 0 at every address; the *address* is the index n of a coefficient or the argument of an arithmetic function; the *judge* is exact integer arithmetic kept outside the tray path, used only to compare.

## 0. Results first

- **Ledger.** 2,895 equations from the 30 papers Ramanujan published alone: 2,047 displayed and 848 inline, each with its TeX exactly as the source carries it and no prose.
- **Check-off.** 37 equations were already in the system as the same statement (19 found by automatic pattern match, 18 by reading only), 21 more as a step, as the analysis of a depth, or in part. Run on the trays now, 37 of the 37 hold.
- **Invariant.** 36 of the 37 are, as written, a relation between integers held at an address (the one left over is the list of eleven classes that belongs to the tau lock on 23). Section 4 states it and counts it on the rest.
- **Run in this run.** 341 ledger equations (284 of them not in the system before) through 581 tests, 1,870,293 address comparisons, 20 trays. 329 hold; 6 hold once a slip in the line is corrected; 3 hold in part; 3 fail. On every test that holds the trays and the judge agree at every address (0 tray mismatches).
- **K derived at the read.** 186,935 integers read at the shell, 85,907 at the first lift, 0 differing from the judge; 266,666 were past the first lift and were left unread (the lift continues; this run stopped at one).
- **Not yet run.** 2,324 equations have their tray form defined and are not run; 590 of them are integers at an address as written and can go on as they stand. 229 rows are expressions or definitions.
- **What his equations did on the lanes** (section 6): his tau lock on 23 is one case of a lock that every lane has; tau splits on each lane as 24 = (24 - l) + l; the lanes sort his named products by the ring that multiplies them; his line 2.3.5.7.13 = 2730 is the repo contract's internal split, and all six lanes meet on the Bernoulli denominators exactly at multiples of 60.
- **Second pass.** 241 more tests on papers 18 and 21: 234 hold. Every line of his Tables I, II, III holds on every tray; so do his statements on E(r,s) for all six weights, his six formulas for the coefficients Psi, and 11 of the 12 lines of his table for sums of 2s squares. Line 6 of that table (22 squares) holds with the pair 1109416, -944768 and not with the printed 1103272, -821888; the factor at 2 in (162) holds for f^8(q) f^8(q^2) and not for the f^8(-q) f^8(q^2) of the table; (34) holds with n/2 where the copy prints n/3.
- **Third pass (section 6.12).** 36 more tests, 36 hold. The step from one coefficient of a squares line to the next is an instance of the repo theorem `transduction_lane_iff` (M = the multiplier, 20 for 22 squares). Run that way, with no integer formed between steps, the trays return 7 of his 8 printed lines as printed, the 22-squares line with 1109416, -944768, and the lines for 26, 28, 30, 32, 34 squares, which his table does not have. The printed 22-squares pair is the step applied to a first coefficient that has 2^13 where 2^11 belongs: one slip, and the second coefficient follows from it. `SquaresStep.lean` compiles the step against the repo theorem with no sorry.
- **Fourth pass (section 6.13).** 6 more tests, 6 hold, and an exact-integer run. Read on lane 37, the weight of Table I is an address on a shell of 36 with the lane as its star anchor: the 36/37 frame of the thesis. The shell is complete on lanes [2, 3, 5, 7, 13, 19, 37] and on none of the other five carried. Table I continued to weight 36 reads its constant alone on those lanes. Lane 37 reads 0 on the numerator of B_w/w at every weight 32 + 36K; one digit deeper only at K = 7; one lift up, on the shell 1332 = 36 x 37, three digits deep only at j = 28 (weight 37580). Each winding is also read from two readings by one subtraction and one inverse on lane 37.
- **Second route.** 58 of 58 checks pass (plain integers, separate process, none of the harness code).

Exact output of the mandatory controls, before any data:

```
N = 2000 addresses (0..1999); trays = 20: lanes (2, 3, 5, 7, 11, 13), extension (17, 19), shell 30030, sisters (34, 57, 115, 203, 341, 481), star 30031, 30029, lifted (901830930, 901830931, 901830929)
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
```

## 1. "pull recent commits ... analyze all data, ingest the things that have worked for us and internalize them"

Read: the repo front page, the contract module `AGENTS.md` (run as written, not re-implemented), `docs/WINDING_ENGINE.md`, `formal/universal/README.md`, the mock theta bridge skill, the two branches ahead of main; the discovery casebook (cases B-01 to B-34), the applied choices ledger, the fifteen result tables, both pasted syntheses and the handoff bundle (read, not run).

What worked there, and where it is used here:

| What worked (casebook case) | Use in this run |
|---|---|
| One question per lane (B-05) | Every congruence of his is asked on the lane its modulus names, and then on every other lane (section 6.1, 6.2). |
| The address 24n - 1 as the key between lanes (B-06) | His own sentence 24 lambda = 1 (mod delta), R25-0003, picks every lock class; run as a test. |
| Zeros as classes of addresses; forced or left over (B-11, B-33) | The lock atlas of section 6: for each of his sequences, which classes each lane forces to 0, with a count of addresses that carry a non-zero integer. |
| Read the next digit at a lock; peel the forced zeros (B-07, B-19) | Prime-power statements run as digit reads of the exact integer; p(5n+4)/5, p(7n+5)/7, p(11n+6)/11 put back through the atlas. |
| Exact data judges a copy; the scan settles it (B-16) | Three lines of the web copy fail on exact data and hold when corrected (section 5). |
| An odd cell is kept, not smoothed (B-23) | Thin atlas rows and the unread K past the first lift are reported as they are. |
| A read comes with a refusal (B-27); K derived at the read and kept nowhere (B-32) | Each integer read is admitted by the contract at the shell or refused and retried at the first lift; nothing is stored. |
| A rule-breaking shortcut turned into a verified equivalence (B-29) | The bundle's two Fermat-family calls: replacements written and checked equal (section 7). |
| A ledger of Claude's own choices with an undo (B-31) | Section 8. |

## 2. "identify all of Ramanujan's INDIVIDUAL work and extract it verbatim by the equation, don't bring the framing"

Individual work is taken as papers 1 to 30 of the Collected Papers, the ones with him as sole author (31 to 37 are with Hardy and are left out; mine). Source: the transcription at ramanujan.sirinudi.org, one page per paper, each fetched once and hashed. The extractor takes the TeX of every displayed equation and of every inline relation, with its section and number, and nothing else. File: `ramanujan_solo_equations_checkoff.csv`, one row per equation, ids like R18-0128 (paper 18, 128th item).

| Paper | Title | Rows | x | ~ | + | o | - |
|---|---|---|---|---|---|---|---|
| 1 | Some properties of Bernoulli's numbers | 112 | 1 | 1 | 16 | 86 | 8 |
| 2 | On question 330 of Professor Sanjana | 21 |  |  |  | 18 | 3 |
| 3 | Note on a set of simultaneous equations | 13 |  |  | 5 | 6 | 2 |
| 4 | Irregular numbers | 19 |  |  | 13 | 6 |  |
| 5 | Squaring the circle | 12 |  |  | 8 | 4 |  |
| 6 | Modular equations and approximations to pi | 154 |  |  | 8 | 142 | 4 |
| 7 | On the integral of arctan(t)/t | 46 |  |  |  | 46 |  |
| 8 | On the number of divisors of a number | 37 |  |  |  | 35 | 2 |
| 9 | On the sum of the square roots of the first n natural numbers | 29 |  |  |  | 27 | 2 |
| 10 | On the product of 1 + (x/(a + nd))^3 | 23 |  |  |  | 21 | 2 |
| 11 | Some definite integrals | 81 |  |  |  | 75 | 6 |
| 12 | Some definite integrals connected with Gauss's sums | 94 |  |  |  | 88 | 6 |
| 13 | Summation of a certain series | 36 |  |  |  | 35 | 1 |
| 14 | New expressions for Riemann's functions xi(s) and Xi(t) | 52 |  |  |  | 50 | 2 |
| 15 | Highly composite numbers | 712 |  |  |  | 652 | 60 |
| 16 | On certain infinite series | 32 |  |  |  | 29 | 3 |
| 17 | Some formulæ in the analytic theory of numbers | 48 |  |  | 10 | 35 | 3 |
| 18 | On certain arithmetical functions | 355 | 7 | 3 | 102 | 213 | 30 |
| 19 | A series for Euler's constant | 52 |  |  |  | 48 | 4 |
| 20 | On the expression of a number in the form ax^2 + by^2 + cz^2 + du^2 | 200 |  |  | 15 | 147 | 38 |
| 21 | On certain trigonometrical sums and their applications in the theory of numbers | 269 | 1 |  | 32 | 216 | 20 |
| 22 | Some definite integrals | 24 |  |  |  | 24 |  |
| 23 | Some definite integrals | 41 |  |  |  | 39 | 2 |
| 24 | A proof of Bertrand's postulate | 22 |  |  | 1 | 21 |  |
| 25 | Some properties of p(n), the number of partitions of n | 38 | 7 | 8 | 8 | 12 | 3 |
| 26 | Proof of certain identities in combinatory analysis | 17 |  |  | 16 | 1 |  |
| 27 | A class of definite integrals | 262 |  |  |  | 239 | 23 |
| 28 | Congruence properties of partitions | 11 | 8 | 3 |  |  |  |
| 29 | Algebraic relations between certain infinite products | 4 |  |  | 4 |  |  |
| 30 | Congruence properties of partitions | 79 | 13 | 6 | 46 | 9 | 5 |
| | **all** | **2,895** | **37** | **21** | **284** | **2,324** | **229** |

Marks: x in the system before this run as the same statement; ~ in the system as a step, as the analysis of a depth, or in part; + not in the system before, run on the trays now; o tray form defined, not yet run; - expression or definition.

Not in the ledger, and why: the Questions he sent to the Journal of the Indian Mathematical Society (no verbatim source reached); the notebooks (page images at the source, not text); the last letter (its seventeen mock theta functions are already in the repo as Lean modules, from the IMSc transcription); the lost notebook. Each is a node in section 7.

## 3. "take the algorithm list and check off every instance that verbatim to the equation is in my system ... through pattern matching"

No separate algorithm list was found in the repo, the branches or the session files, so the list checked off is the equation ledger itself (mine; hand me a list and the same matcher runs on it).

The system searched: 1,209 text files, 203,698 lines: repo main, the files the two branches change, the handoff bundle and the session files. Patterns are taken from each equation's own TeX and looked for on every line: a named function on a progression (p(5m-1) and p(5n+4) are one class; also "n = 4 mod 5" on a line that names p(n)); a run of consecutive values such as p(6), p(17), p(28); the equation's own large integers; and four named forms written by hand (the address key 24n - 1, n sigma_1(n), Q^3 - R^2 = 1728 x f^24, the integer 2,730). A first pass matched small integers and JavaScript literals by accident; the rules were tightened after opening the hits. Result: 21 equations matched automatically on 323 lines (19 of them the same statement, 2 only through the integer 2,730; `checkoff_pattern_hits.csv` has every line). The rest of the check-off is the reading done in this session, each with its place.

The equations already in the system as the same statement:

| Id | No. | Equation as he wrote it (start) | In the system as | Where | Found by | Run now |
|---|---|---|---|---|---|---|
| R01-0039 |  | `2\cdot 3\cdot 5\cdot 7\cdot 13=2730` | the same statement | repo main: AGENTS.md line 26 (SHEET_SHELL, SHEET_ANCHOR = 2730, 11, "the one internal split: 2,730 x 11") and docs/WINDING_ENGINE.md (M/11 = 2730); choices ledger L-21 | pattern and reading | holds |
| R18-0089 | 44 | `Q^3 - R^2 = 1728x \{(1-x) (1-x^2) (1-x^3) \cdots \}^{24}.` | the same statement | casebook 7.4: second route Delta = (E4^3 - E6^2)/1728 | pattern and reading | holds |
| R18-0090 | 45 | `\{(1-x) (1-x^2) (1-x^3) (1-x^4) \cdots \}^3 \\ = 1 - 3x + 5x^3 - 7` | the same statement, in the system's address units | casebook B-13: (q;q)^3 is non-zero exactly where 8e + 1 is a square | reading | holds |
| R18-0128 | 65 | `\left. f(q) &=& q^{\frac{1^2}{24}} - q^{\frac{5^2}{24}} - q^{\frac` | proved in Lean | line 1: repo main P01 (pentagonal) and casebook B-13; line 2: casebook B-13; line 3: repo main CrankCompose.all_degree_crank_shadow (c05-all-degree; docs/reviews/c05); line 4: not in the system before this run | reading | holds |
| R18-0190 | 92 | `\sum^\infty_1 \tau (n) x^n = x \{(1-x) (1-x^2) (1-x^3) \cdots\}^{2` | the same statement | casebook 7.4 | reading | holds |
| R18-0201 | 99 | `\tau(n) = \frac{24}{1-n} \{\sigma_1 (1) \tau (n-1) + \sigma_1 (2) ` | the same statement | casebook 7.4: n a(n) = -24 sum sigma(k) a(n-k), the same recurrence with the index moved by one | reading | holds |
| R18-0232 | 112 | `\sum^\infty_1 \Psi_1 (n) x^n = x^{1^2} - x^{5^2} - x^{7^2} + x^{11` | the same statement, in the system's address units | casebook B-13: (q;q)^1 on squares 24e + 1 | reading | holds |
| R18-0233 | 113 | `\sum^\infty_1 \Psi_3 (n) x^n = x^{1^2} - 3x^{3^2} + 5x^{5^2} - 7x^` | the same statement, in the system's address units | casebook B-13: (q;q)^3 on squares 8e + 1 | reading | holds |
| R21-0205 | 15.4 | `\frac{1}{(1-x)(1-x^2)(1-x^3)\cdots} = \sum p(n) x^n,` | the same statement | casebook B-22; the generator of every partition table | reading | holds |
| R25-0001 | 2, 3, 4, 5, 6, 7, 8, 9, 10 | `(1) & p(4), & p(9), & p(14), & p(19), & \cdots & \equiv 0\pmod{ 5}` | the same statement | casebook B-05 (lines 1-3: the three locks; lines 5, 7, 8: n = 19 mod 35, 39 mod 55, 61 mod 77); lines 4, 6, 9, 10 are depths, in lock_tower_digits_by_depth.csv | pattern and reading | holds |
| R25-0003 |  | `24 \lambda \equiv 1 \pmod{\delta}` | the same statement | casebook B-06 and choices ledger L-05: the address 24n - 1; "the 24n = 1 statement is Ramanujan's" | pattern and reading | holds |
| R25-0005 | 1 | `p(5m+4) \equiv 0\pmod{5}` | the same statement | casebook B-05; handoff bundle harvested_prime_lane_congruences.csv; branch compendium-audit claim A08a | pattern and reading | holds |
| R25-0006 | 2 | `p(7m+5) \equiv 0\pmod{7}.` | the same statement | casebook B-05; handoff bundle; branch compendium-audit claim A08a | pattern and reading | holds |
| R25-0007 | 5 | `p(35m + 19) \equiv 0\pmod{35}` | the same statement | casebook B-05 | pattern and reading | holds |
| R25-0010 | 11 | `x\{(1-x)(1-x^2) (1-x^3)\cdots\}^4 & = x(1-3x+5x^3-7x^6+\cdots)(1-x` | the same statement, in the system's address units | casebook B-17: the lane-5 kernel as a sum of squares in address units | reading | holds |
| R25-0023 | 13 | `x^2\{(1-x)(1-x^2)(1-x^3)\cdots\}^6 &= x^2(1-3x+5x^3-7x^6+ \cdots)^` | the same statement, in the system's address units | casebook B-17: the lane-7 kernel as a sum of squares in address units | reading | holds |
| R28-0001 |  | `p(5n+4)\equiv 0\pmod{5},` | the same statement | casebook B-05; handoff bundle; branch compendium-audit claim A08a | pattern and reading | holds |
| R28-0002 |  | `p(7n+5)\equiv 0\pmod{7}.` | the same statement | casebook B-05; handoff bundle; branch claim A08a | pattern and reading | holds |
| R28-0003 |  | `p(11n+6)\equiv 0\pmod{11}.` | the same statement | casebook B-05; handoff bundle; branch claim A08a | pattern and reading | holds |
| R28-0007 |  | `\sum_1^{\infty}\tau (n)x^n=x\{(1-x)(1-x^2)(1-x^3)\cdots\}^{24},` | the same statement | casebook 7.4: the transfer test builds tau from this product | reading | holds |
| R28-0008 |  | `\tau (5n)\equiv 0\pmod{5},` | the same statement | casebook 7.4: forced class of tau on lane 5 | reading | holds |
| R28-0009 |  | `\tau (7n),\quad \tau (7n+3),\quad \tau (7n+5),\quad \tau (7n+6)\eq` | the same statement | casebook 7.4: forced classes of tau on lane 7 | reading | holds |
| R28-0010 |  | `\tau (23n+\nu )\equiv 0\pmod{23},` | the same statement | casebook 7.4: forced classes of tau on lane 23 | reading | holds |
| R28-0011 |  | `5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22.` | the same statement | casebook 7.4: the eleven classes | reading | holds |
| R30-0005 | 1.3 | `f(x) = 1-x-x^2+x^5+x^7-\cdots=1+\sum^\infty_{n=1} (-1)^n (x^{\frac` | proved in Lean | repo main: evidence/current/cram-research-cycle/c01-c02-p01 (P01, the literal Euler pentagonal recurrence, all degrees) | reading | holds |
| R30-0006 | 1.4 | `Q^3 - R^2 = 1728x (f(x))^{24}.` | the same statement | casebook 7.4: second route Delta = (E4^3 - E6^2)/1728 | pattern and reading | holds |
| R30-0030 | 2.1 | `1728x (f(x))^{24} = 288 \sum^\infty_{n=1} n \sigma_1 (n) x^n + 5J.` | the same statement | casebook B-16, B-18; ramanujan_squares_kernels_by_lane.csv (lane 5) | pattern and reading | holds |
| R30-0034 |  | `\frac{1}{f(x)} = 1 + p(1) x+ p(2) x^2 + \cdots,` | the same statement | casebook B-22 (p(n) is the base state); the generator of every partition table | reading | holds |
| R30-0035 | 2.3 | `& 1728xf (x^{25}) (1+ p (1) x + p(2) x^2 + \cdots ) \\ &\quad = 17` | the same statement | session file: cram_discovery_casebook.md:208 [named form: n sigma_1(n) as the lane-5 kernel] | pattern | holds |
| R30-0040 | 2.5 | `p(5m-1) \equiv 0 \pmod{5}.` | the same statement | casebook B-05; handoff bundle | pattern and reading | holds |
| R30-0046 | 3.1 | `(Q^3 - R^2)^2 = \sum^\infty_{n=1} (n^2 \sigma_1 (n) - n \sigma_3 (` | the same statement | casebook B-16, B-18; ramanujan_squares_kernels_by_lane.csv (lane 7) | reading | holds |
| R30-0051 | 3.5 | `p(7m - 2) \equiv 0\pmod{7}.` | the same statement | casebook B-05; handoff bundle | pattern and reading | holds |
| R30-0061 | 4.6 | `p(n-5) & {} - p(n-126)-p(n-247)+p(n-610) + p(n-852)\\ & {} - p(n-1` | the same statement | casebook B-16, B-18; ramanujan_squares_kernels_by_lane.csv (lane 11) | reading | holds |
| R30-0063 | 4.7 | `p(11m - 5) \equiv 0\pmod{11}.` | the same statement | casebook B-05; handoff bundle | pattern and reading | holds |
| R30-0076 |  | `p(5n + 4) \equiv 0\pmod{5}` | the same statement | casebook B-05; handoff bundle | pattern and reading | holds |
| R30-0077 |  | `p(7n+5) \equiv 0\pmod{7},` | the same statement | casebook B-05; handoff bundle | pattern and reading | holds |
| R30-0078 |  | `p(11n + 6) \equiv 0\pmod{11}.` | the same statement | casebook B-05; handoff bundle | pattern and reading | holds |

In the system as a step, as the analysis of a depth, or in part:

| Id | No. | Equation (start) | In the system as | Where | Run now |
|---|---|---|---|---|---|
| R01-0030 |  | `&&B_2= \myfrac{1}{6}; B_4=\myfrac{1}{30}; B_6=\myfrac{1}{42}` | in part | B_12 = 691/2730: the denominator 2,730 = 30,030/11 is the one internal split of the repo contract (AGENTS.md, SHEET_SHELL) and choices ledger L-21; the table itself is not in the system | holds |
| R18-0116 |  | `1. & \sum_{1,1} (n) = \frac{5 \sigma_3 (n) - 6n \sigma_1 (n)` | in part | line 9 of Table IV carries 2730 n sigma_11(n); the integer 2,730 is the repo contract's internal split; the table itself is not in the system | holds |
| R18-0205 | 101 | `\sum^\infty_1 \frac{\tau(n)}{n^t} = \prod_p \frac{1}{1-\tau(` | used as a step or a fact | casebook 7.4: the square step of the transfer test | holds |
| R18-0209 | 103 | `\tau (nn') = \tau (n) \tau (n').` | used as a step or a fact | casebook 7.4: the square step of the transfer test | holds |
| R25-0002 |  | `\delta= 5^a 7^b 11^c` | analysed: the prime-power depth of a lock | casebook B-19, lock_tower_digits_by_depth.csv | not run |
| R25-0004 |  | `p(\lambda),\: p(\lambda + \delta), \: p(\lambda + 2 \delta),` | analysed: the prime-power depth of a lock | casebook B-19: holds on the depths tested for 5 and 11, fails for 7 from the third power | fails |
| R25-0008 | 4 | `p(25n + 24) \equiv 0\pmod{25}` | analysed: the prime-power depth of a lock | lock_tower_digits_by_depth.csv | holds |
| R25-0009 | 6 | `p(49n + 47) \equiv 0\pmod{49}, \tag*{(6),}` | analysed: the prime-power depth of a lock | lock_tower_digits_by_depth.csv | holds |
| R25-0018 |  | `\frac{1}{(1-x)^5} \equiv \frac{1}{1-x^5} \pmod{5},` | used as a step or a fact | choices ledger L-29: the power map of the lane | holds |
| R25-0019 |  | `\frac{1-x^5}{(1-x)^5} \equiv 1\pmod{5}.` | used as a step or a fact | choices ledger L-29: the power map of the lane | holds |
| R25-0035 | 17 | `p(4) + p(9)x + p(14) x^2 + \cdots = 5\frac{\{(1-x^5)(1-x^{10` | in part | casebook B-19: the lane reading of the peeled class (a unit times a series on the lane), not the identity itself | holds |
| R25-0036 | 18 | `& p(5) + p(12) x + p(19) x^2 + \cdots\\ &\quad = 7 \frac{\{(` | in part | casebook B-19: the lane reading of the peeled class, not the identity itself | holds |
| R28-0004 |  | `p(25n+24)\equiv 0\pmod{25},` | analysed: the prime-power depth of a lock | lock_tower_digits_by_depth.csv | holds |
| R28-0005 |  | `p(49n+19),\quad p(49n+33),\quad p(49n+40),\quad p(49n+47)\eq` | analysed: the prime-power depth of a lock | lock_tower_digits_by_depth.csv (class 47 only; 19, 33, 40 not there) | holds |
| R28-0006 |  | `p(121n+116)\equiv 0\pmod{121}.` | analysed: the prime-power depth of a lock | lock_tower_digits_by_depth.csv | holds |
| R30-0026 |  | `Q = 1 + 5J.` | used as a step or a fact | choices ledger L-19 | holds |
| R30-0031 |  | `(1-x)^{25} = 1-x^{25} + 5J,` | used as a step or a fact | choices ledger L-29: the power map of the lane | holds |
| R30-0032 |  | `(f(x))^{25} = f(x^{25}) + 5J,` | used as a step or a fact | choices ledger L-29: the power map of the lane | holds |
| R30-0041 |  | `R = 1 + 7J.` | used as a step or a fact | choices ledger L-19 | holds |
| R30-0052 | 4.1 | `QR = 1 + 11 J.` | used as a step or a fact | choices ledger L-19 | holds |
| R30-0058 | 4.4 | `(Q^3 - R^2)^5 = - \sum^\infty_{n=1} (5n \sigma_7(n) - 3n^2 \` | in part | casebook B-16: the web copy of this line fails on exact data; the pairing of (4.6) holds | holds in the corrected form; fails as the web copy prints it |

Three matches are worth reading as they stand. His sentence in the 1919 partition paper, "24 lambda = 1 (mod delta)" (R25-0003), is the address key the casebook arrived at as 24n - 1. His equation (65) in paper 18 lists four series with address units 24n + 1, 8n + 1, 24n + 1 and 3n + 1; its third line is the repo's all-degree Lean theorem `CrankCompose.all_degree_crank_shadow`, and its first is the pentagonal recurrence the repo proves as P01. His line "2.3.5.7.13 = 2730" in paper 1 (R01-0039) is the Safe Basis with lane 11 left out, which the repo contract carries as its one internal split, `SHEET_SHELL, SHEET_ANCHOR = 2730, 11`.

## 4. "identify the invariant"

Stated by me from the checked-off set, and counted:

> Every checked-off equation is a relation between integers held at an address. Each side is therefore a source with a reading on every tray, and the equation says two readings agree: on every tray when he writes "=", on the one lane l when he writes "= ... (mod l)" or "+ lJ", and "0 on lane l at every address of a class" when he writes a congruence on a progression. Nothing in it needs a limit, a real variable or an irrational, and for his partition locks the address class is the one fixed by 24 lambda = 1 on the lane.

| Set | Rows | Integers at an address as written | Need a step first | Expression |
|---|---|---|---|---|
| In the system, same statement | 37 | 36 | 0 | 1 |
| In the system, step / depth / part | 21 | 20 | 1 | 0 |
| Not in the system, run now | 284 | 188 | 70 | 26 |
| Not yet run | 2,324 | 590 | 1,734 | 0 |

The invariant as a test: an equation in that form should go on the trays as written and hold with no tray disagreeing with the judge. Of the 243 run equations that are in that form as written, 237 hold; 5 hold once a slip is corrected (R18-0074, R18-0299, R29-0001, R30-0044, R30-0058; section 5); 1 fails (R25-0004: his general statement, from 7^3, as the casebook already found). The 71 run equations not in that form needed one step first (section 5): 68 then hold; the others are R06-0107, R06-0111, R18-0343. 27 further rows that the sort calls expressions (tables, lists, statements in words) were tested as well: 24 hold; the others are R01-0031, R01-0035, R20-0035.

## 5. "adjust accordingly for the remaining items, fit application and testing in my system"

The step each form takes to reach the invariant's form (mine), with what is run and what is open:

| Form as he wrote it | Form for the trays | Run now | Open |
|---|---|---|---|
| transcendental value | the rational multiplier of one power of pi on both sides, or an exact integer enclosure of the printed digits | 22 | 634 |
| finite algebraic | as written where both sides are integers; otherwise cleared of denominators first | 86 | 439 |
| inequality | an integer inequality in squares, magnitude by the K-read | 12 | 368 |
| limit or asymptotic | an integer inequality on a stated window; the limit itself is not a tray statement | 1 | 295 |
| expression without a relation | nothing to test: an expression or a definition | 27 | 0 |
| integral | term by term with the one declared moment integral, then the rational multipliers (as run for R01-0055, R01-0057, R01-0058) | 4 | 244 |
| Dirichlet series | the Dirichlet product of the coefficient sequences, read at the address n | 24 | 128 |
| power-series identity | as written: two sources, read on every tray at every address | 90 | 54 |
| arithmetic identity | as written: two sources, read on every tray at every address | 39 | 79 |
| radical (algebraic irrational) | pairs a + b sqrt(d) on every tray, or the statement squared | 8 | 65 |
| congruence | as written: one source read on the lane named by the modulus (prime-power moduli: a digit read of the exact integer) | 28 | 18 |

Tests by paper (extension tests of section 6 counted apart):

| Paper | Tests | Hold | Do not hold |
|---|---|---|---|
| 1 | 19 | 17 | 2 |
| 3 | 2 | 2 |  |
| 4 | 12 | 12 |  |
| 5 | 1 | 1 |  |
| 6 | 12 | 10 | 2 |
| 17 | 13 | 13 |  |
| 18 | 258 | 251 | 7 |
| 20 | 8 | 7 | 1 |
| 21 | 57 | 57 |  |
| 24 | 1 | 1 |  |
| 25 | 30 | 29 | 1 |
| 26 | 26 | 26 |  |
| 28 | 20 | 20 |  |
| 29 | 5 | 4 | 1 |
| 30 | 71 | 69 | 2 |
| extensions | 46 | 46 | |
| **all** | **581** | **565** | **16** |

The 16 tests that do not hold, each said plainly:

| Test | What it is | Exact output |
|---|---|---|
| R29-0001 as the web copy prints it | Web copy: the second term of G(x) is printed 1/(1-x); with x/(1-x) it holds. A copy error, not his. | copy under test: second term printed 1/(1-x) |
| R30-0044 (last line, as the web copy prints it) | Web copy prints P^2; with P^3 it holds. A copy error. | copy under test: prints P^2 |
| R30-0058 (4.4) as the web copy prints it | Web copy pairs n^2 with sigma_3 and n^3 with sigma_5; with the pairing of his (4.6) it holds. The casebook found the same (B-16). | copy under test: n^2 with sigma_3, n^3 with sigma_5 |
| R20-0035 (the list of forms) | His list of 55 forms that represent every number: one form, a^2 + 2b^2 + 5c^2 + 5d^2, misses 15. The other 54 represent every n below 2,000. | forms that miss a number: (1, 2, 5, 5) misses [15] |
| R06-0107 line 1 | Printed digits of (19/16) sqrt 7: printed 3.14180..., exact enclosure 3.14182... Print or copy not settled. | printed digits differ from the exact enclosure |
| R06-0111 | Printed digits of (9^2 + 19^2/22)^(1/4): printed 3.14159265262..., exact 3.14159265258... Print or copy not settled; the interval statement beside it holds. | printed digits differ from the exact enclosure |
| R25-0004 with 24 lambda = 1 (mod delta) | His general statement for delta = 5^a 7^b 11^c: holds on the depths tested (5^2, 5^3, 7^2, 11^2), fails at 7^3. Second route: at address 243, p reads 245 mod 343 and 0 mod 49. | fewer zero digits than the power at 7^3 |
| R01-0031 (14) | His statement that the numerator of B_n/n is prime: composite at n = 20, 22, 24, 28, 30, 32, 40. | composite at n = 20 (174611), 22 (77683), 24 (236364091), 28 (3392780147), 30 (1723168255201), 32 (7709321041217), 40 (261082718496449122051) |
| R01-0035 (18) second half | The same statement in its second form: composite at the same n. The first half of (18) holds. | composite at n = 20 (174611), 22 (77683), 24 (236364091), 28 (3392780147), 30 (1723168255201), 32 (7709321041217), 40 (261082718496449122051) |
| R18-0074 (34) [m = 0, n = 1] as the web copy prints it | Web copy prints n/3 for the last coefficient of (34); with n/2 the same case holds. | copy under test: prints n/3 for the last coefficient |
| R18-0074 (34) [m = 1, n = 1] as the web copy prints it | Web copy prints n/3 for the last coefficient of (34); with n/2 the same case holds. | copy under test: prints n/3 for the last coefficient |
| R18-0074 (34) [m = 2, n = 1] as the web copy prints it | Web copy prints n/3 for the last coefficient of (34); with n/2 the same case holds. | copy under test: prints n/3 for the last coefficient |
| R18-0074 (34) [m = 1, n = 2] as the web copy prints it | Web copy prints n/3 for the last coefficient of (34); with n/2 the same case holds. | copy under test: prints n/3 for the last coefficient |
| R18-0074 (34) [m = 3, n = 2] as the web copy prints it | Web copy prints n/3 for the last coefficient of (34); with n/2 the same case holds. | copy under test: prints n/3 for the last coefficient |
| R18-0299 [f_22] as the web copy prints it | Line 6 of his table for sums of 2s squares, as printed. The pair that holds at every address is 1109416 and -944768. The printed pair fits address 2 and misses address 1 by 6144, the pattern of a slip in the first coefficient carried into the second rather than of a slip of transcription; the 1916 print is not checked. | copy under test: 1103272 and -821888; this pair reproduces address 2 exactly and misses address 1 by 6144 |
| R18-0343 (162) as the web copy prints it | The factor 1/(1 + 2^(3-s)) at 2. It holds for the coefficients of f^8(q) f^8(q^2), as his list R18-0302 writes the product; the table line for f_16 has f^8(-q) f^8(q^2), whose coefficients carry (-1)^(n-1), and for those the factor at 2 is (1 + 2^(4-s))/(1 + 2^(3-s)). | the 10 addresses that differ are the powers of 2: e_16(2^k)/e_16(1) = 8, -64, 512, -4096, ... = -(-8)^k; every coprime pair and every odd prime power holds |

Keep "wrong" and "off by one" apart here: the web-copy lines are slips of transcription inside correct statements (a missing x, an exponent 2 for 3, two indices exchanged, n/3 for n/2), off by one and not wrong; line 6 of the squares table and the factor at 2 of (162) are also off by one inside a correct form (one coefficient; one sign of q); (14) of paper 1, the form (1, 2, 5, 5) and the general statement R25-0004 are wrong as stated at the addresses shown; the two printed-digit rows are unsettled until the 1914 print is opened.

Odd cells kept. 24 of his "+ lJ" statements in paper 30 that hold on their own lane also hold on other Safe Basis lanes; for 22 of them the other lanes are 2 and 3 only (or one of them), where 24, 240 and 504 read 0. The 2 that reach further:

```
R30-0057 (stated on lane 11) also holds on lanes [2, 3, 5]: P^5 - 3P^3Q - 4P^2R + 6QR = -5Phi_{1,8} + 3Phi_{2,7} + 3Phi_{3,6} - Ph
R30-0071 (stated on lane 11) also holds on lanes [2, 3, 7]: 72 x R dP/dx = -108 x Q dQ/dx + 216 x R^2 dR/dx + 11J
```

## 6. "we will see his work perform feats not anticipated"

Each item is a run with its exact output; the reason is given in a line or two where there is one (the reasons are mine, from the lane's own power map and the structure of the product).

### 6.1 His lock for tau on 23 is one lock that every lane has

He states (R28-0010, R28-0011) that tau(23n + nu) reads 0 on 23 for the eleven nu that are non-residues of 23. Asked on every lane instead of one: the power l + 1 of a series that lives on squares reads 0 on lane l at every address whose key is a non-residue of l. 33 tests, lanes 3 to 37, three of his series: phi = 1 + 2x + 2x^4 + ... (key n), psi = 1 + x + x^3 + x^6 + ... (key 8n + 1), f = (1-x)(1-x^2)... (key 24n + 1). 29,038 addresses in the non-residue classes, 0 non-zero readings. (One of the 33 is empty: on lane 3 the key 24n + 1 is never a non-residue.)

```
phi lane  5:  800 addresses where n is a non-residue, 0 read non-zero; the lane is live at 440 of 2000
phi lane 13:  923 addresses where n is a non-residue, 0 read non-zero; the lane is live at 358 of 2000
phi lane 23:  956 addresses where n is a non-residue, 0 read non-zero; the lane is live at 315 of 2000
phi lane 37:  972 addresses where n is a non-residue, 0 read non-zero; the lane is live at 265 of 2000
psi lane  5:  800 addresses where 8n + 1 is a non-residue, 0 read non-zero; the lane is live at 747 of 2000
psi lane 13:  922 addresses where 8n + 1 is a non-residue, 0 read non-zero; the lane is live at 596 of 2000
psi lane 23:  957 addresses where 8n + 1 is a non-residue, 0 read non-zero; the lane is live at 511 of 2000
psi lane 37:  972 addresses where 8n + 1 is a non-residue, 0 read non-zero; the lane is live at 439 of 2000
f   lane  5:  800 addresses where 24n + 1 is a non-residue, 0 read non-zero; the lane is live at 457 of 2000
f   lane 13:  923 addresses where 24n + 1 is a non-residue, 0 read non-zero; the lane is live at 563 of 2000
f   lane 23:  957 addresses where 24n + 1 is a non-residue, 0 read non-zero; the lane is live at 515 of 2000
f   lane 37:  972 addresses where 24n + 1 is a non-residue, 0 read non-zero; the lane is live at 478 of 2000
```

tau on 23 is the case l = 23 of the third series (24 = 23 + 1, and 24n + 1 at the address n is the address n + 1 of tau on lane 23). The same class set comes back from his other sequences in the atlas at 2,000 addresses: sigma_k(n) on lane 2k + 1 for k = 1, 3, 5, 9, 11 (non-zero integers read as 0: 666, 856, 909, 947, 956), and the numbers of representations by 4, 6, 8, 12 and 24 squares on lanes 3, 5, 7, 11 and 23. tau, sigma_11 and the 24-square count share the same eleven classes on lane 23.

Why: his own statement (f(x))^25 = f(x^25) + 5J (R30-0032; R25-0018 for 1/(1-x)^5) is the lane's power map. On lane l it gives s^(l+1) = s(x) s(x^l), and a series on squares times its own dilation by l only reaches addresses whose key is a square on the lane.

### 6.2 tau on each lane splits as 24 = (24 - l) + l

The same power map, carried from his lane 5 to every lane below 24: x f(x)^24 = x f(x)^(24 - l) f(x^l) on lane l, at every address below 20,000.

```
lane  5 (tray   5): x f^24 against x f^19 f(x^5): 0 of 20000 readings differ; 10246 addresses read non-zero
lane  7 (tray   7): x f^24 against x f^17 f(x^7): 0 of 20000 readings differ; 4119 addresses read non-zero
lane 11 (tray  11): x f^24 against x f^13 f(x^11): 0 of 20000 readings differ; 16013 addresses read non-zero
lane 13 (tray  13): x f^24 against x f^11 f(x^13): 0 of 20000 readings differ; 15157 addresses read non-zero
lane 17 (tray  17): x f^24 against x f^7 f(x^17): 0 of 20000 readings differ; 19260 addresses read non-zero
lane 19 (tray  19): x f^24 against x f^5 f(x^19): 0 of 20000 readings differ; 19243 addresses read non-zero
lane 23 (tray 115): x f^24 against x f^1 f(x^23): 0 of 20000 readings differ; 4406 addresses read non-zero
```

The dilated factor f(x^l) moves the address in steps of l; the factor f^(24 - l) is what the lane keeps for itself. The exponent 24 - l is the one the casebook found for the own class of the partitions on lanes 13, 17, 19, 23 (B-10: "class 24^-1, power 24 - l"), reached there from the partition side. On the shadow lane 11, tau reads as x f(x)^13 f(x^11); on 23 it is his x f(x) f(x^23).

### 6.3 The lanes sort his named products by the ring that multiplies them

Paper 18 names products of the Euler product (R18-0221, R18-0229). The atlas asks one thing of each: on which lanes does every multiple of the lane read 0? On 20,000 addresses, with an address counted live when another tray reads non-zero there (no judge used):

| His product | Lanes that read 0 at each of their own multiples (live addresses) | Lanes that do not |
|---|---|---|
| tau(n): x f(x)^24 | 3 (6666), 5 (3999), 7 (2857) | 11, 13, 17, 19, 23, 29, 31, 37 |
| Psi_2(n): x f(x^12)^2 | none | 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37 |
| Psi_4(n): x f(x^6)^4 | 5 (101), 11 (24), 17 (11), 23 (7), 29 (4) | 3, 7, 13, 19, 31, 37 |
| Psi_6(n) = chi(n): x f(x^4)^6 | 3 (320), 7 (68), 11 (30), 19 (12), 23 (8), 31 (5) | 5, 13, 17, 29, 37 |
| Psi_8(n): x f(x^3)^8 | 5 (142), 11 (34), 17 (16), 23 (10), 29 (6) | 3, 7, 13, 19, 31, 37 |
| Psi_12(n) = Omega(n): x f(x^2)^12 | 3 (3333), 19 (526) | 5, 7, 11, 13, 17, 23, 29, 31, 37 |
| P(n): x f(x^2)^4 f(x^4)^4 | 11 (909) | 3, 5, 7, 13, 17, 19, 23, 29, 31, 37 |
| chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4 | 3 (684), 7 (148), 11 (67), 19 (26), 23 (19), 31 (12) | 5, 13, 17, 29, 37 |
| Theta(n): x f(x)^8 f(x^2)^8 | 3 (6666), 5 (3999) | 7, 11, 13, 17, 19, 23, 29, 31, 37 |

x f(x^4)^6 and x f(x)^4 f(x^2)^2 f(x^4)^4 are forced on exactly the lanes that are 3 mod 4 (3, 7, 11, 19, 23, 31) and on none that are 1 mod 4. x f(x^6)^4 and x f(x^3)^8 are forced on exactly the lanes that are 2 mod 3 (5, 11, 17, 23, 29) and on none that are 1 mod 3. Those are the lanes that do not split as a^2 + b^2, and as a^2 + ab + b^2: the first pair is multiplied by the Gaussian integers, the second by the Eisenstein integers (field knowledge, mine), and the trays return the split from the product alone. (Lane 3 has no live multiple for the second pair: those series skip the multiples of 3.) tau, x f(x^2)^12, x f(x^2)^4 f(x^4)^4 and x f(x)^8 f(x^2)^8 have no such family, single lanes only: 3, 5, 7 for tau (and 2, in the 2,000-address atlas); 3 and 19; 11; 3 and 5. The live counts on lanes 23 to 31 are small (4 to 19) because few multiples of those lanes carry a non-zero integer below 20,000; the wider window is node D6.

### 6.4 2.3.5.7.13 = 2730, and the six lanes on the Bernoulli denominators

His (19) in paper 1 gives the denominator of B_n as the product of the primes p with p - 1 dividing n. Read on the Safe Basis: lanes 2 and 3 always read 0 on it; 5 when 4 divides n; 7 when 6 divides n; 11 when 10 divides n; 13 when 12 divides n. All six read 0 exactly when 60 divides n (n = 60, 120, 180, 240 up to 240; 60 is the least common multiple of l - 1 over the six lanes), and the denominator of B_60 is 56,786,730 = 30,030 x 1,891. At every multiple of 12 that is not a multiple of 60, lanes 2, 3, 5, 7, 13 read 0 and lane 11 alone does not: that is his 2,730 = 30,030/11, the denominator of B_12 = 691/2730. The same two integers come back in paper 18 (Table IV: 691 sigma_13(n) - 2730 n sigma_11(n), over 65520 = 24 x 2730) and in paper 30 ((1.63)).

### 6.5 Lane 37 on his constant 7709321041217

His (14) in paper 1 says the numerator of B_n/n is prime. It is composite at n = 20, 22, 24, 28, 30, 32, 40. At n = 32 the numerator is 7,709,321,041,217 = 37 x 683 x 305,065,927: of the lanes up to 37, lane 37 alone reads 0 on it (it rides on sister tray 481 = 13 x 37). The same integer is the constant of his weight-32 identity in paper 30 (R30-0079), which holds on every tray.

### 6.6 The atlas returns his locks from the sequences alone

30 sequences defined by his equations, value lanes 2 to 37, classes of the address modulo each lane, 2,000 addresses: 443 rows, of which 287 are locks (non-zero integers read as 0), 131 are the support of the series (the integer itself is 0) and 25 are thin (under 15 non-zero integers; kept, not claimed). With no input but p(n): classes 4, 5, 6 on lanes 5, 7, 11. Peeling p(5n+4)/5 and asking again returns class 4 on lane 5 (his 25n + 24), class 3 on lane 7 (his 35m + 19) and class 7 on lane 11 (his 55m + 39); peeling p(7n+5)/7 returns classes 2, 4, 5, 6 on lane 7, which are his four classes 49n + 19, 33, 40, 47 (R28-0005); peeling p(11n+6)/11 returns class 10 on lane 11 (his 121n + 116). His two Rogers-Ramanujan products and the continued fraction have no lock on any lane up to 37 in this window; their product G(x)H(x) has class 4 on lane 5.

### 6.7 The constants of his Table I are the numerators of paper 1, and lane 37 turns line 16 into a product

Table I of paper 18 (R18-0055) writes 1 + 480 Phi(0,7) = Q^2 down to 7709321041217 + 32640 Phi(0,31) = 764412173217 Q^8 + ...: lines 4 to 16 hold on every tray at every address (14 of 14 tests, the lane test included). Its constants 174611, 77683, 236364091, 3392780147, 1723168255201, 7709321041217 (lines 10, 11, 12, 14, 15, 16) are the numerators of B_n/n at n = 20, 22, 24, 28, 30, 32 that (14) of paper 1 calls prime and that are composite. Lane 37 reads 0 on the last one, so on lane 37 line 16 has no constant and factors:

```
HOLDS R18-0055 line 16 on lane 37        ('lane', 37)       addr  2000 judge     0 trays      0 | also on lanes [2, 3] | 32640 Phi(0,31) = (Q^3 - R^2)(764412173217 Q^5 - 1621003400000 Q^2 R^2  [the constant 7709321041217 reads 0 on lane 37]
```

On lane 37, then, 32640 sigma_31(n) is tau run against a series of weight 20: the kind of statement his (95) makes for E(r,s), reached here because a lane reads his constant as 0. Tables II and III (Phi(1,s), Phi(2,s), Phi(3,s), Phi(4,s) in P, Q, R), (31), (22), (28), (15), (16), (19), (20) hold as well; (34) holds with n/2.

### 6.8 His own formulas for the coefficients Psi are the split of 6.3

For alpha = 1, 2, 3, 4, 6, 8 the product x f(x^(24/alpha))^alpha equals, at every address and on every tray, the sequence built from his Euler products: (114), (115), (118) to (120), (123) and (124), (127), (128). Those equations name the lanes that 6.3 found. For alpha = 6 the primes that are 3 mod 4 enter only as p^2 at their squares, and the others through c_p = u^2 - (2v)^2 with p = u^2 + (2v)^2. For alpha = 4 and 8 the primes that are 2 mod 3 enter only as -p and -p^3 at their squares, and the others through p = 3u^2 + (1 +- 3v)^2. A lane of the first kind therefore reads 0 at each of its own multiples: 6.3 measured it from the products alone, and his formulas state it. For alpha = 2 he lists the signs for 13, 37, 61, 73 only. Of the 70 primes 1 (mod 12) below 2000: Psi_2(p) = 2 at 34 of them, each of the form a^2 + 36 b^2; -2 at the other 36, each 4a^2 + 9b^2 (the rule for the primes he does not list is mine).

### 6.9 E(r,s): every case he states, on every tray

E(r,s)(n) is what is left of sigma_r(0) sigma_s(n) + ... + sigma_r(n) sigma_s(0) after the two divisor-sum terms of (56). 79 tests: E = 0 in the nine cases r + s = 2, 4, 6, 8, 12; E(r,s)(n) = E(r,s)(1) tau(n) for (1,9), (3,7), (5,5), with E(1) = -36/3455, 15/2764, -3/691; (93) and (95) for the 24 pairs with r + s = 14, 16, 18, 20, 24; (96) and (97); the Euler product (108) with 2 c_p E(1) = E(p), c_p^2 <= p^(r+s+1) and (109) for one pair of each weight. All hold; the inequalities are on the judge's integers.

### 6.10 Sums of 2s squares: his table of f_2s, line by line

With r_2s from (1 + 2q + 2q^4 + ...)^2s and delta_2s from his Lambert series (130) to (134), the table R18-0299 says f_2 = f_4 = f_6 = f_8 = 0 and gives f_10 to f_24 as products of f(-q) and f(q^2). Lines for f_2 to f_20 and f_24 hold as printed (11 tests). The line for f_22 does not:

```
50521 f_22 = a f^20(-q) f^2(q^2) + b f^26(q^2)/f^4(-q)
printed:  a = 1103272, b = -821888   1998 of 2000 addresses differ; address 2 agrees (21243552), address 1 is 6144 short
forced:   a = 1109416, b = -944768   0 of 2000 addresses differ on the judge and on all 20 trays
          1109416 = 50521 x 22 - 2046 = 50521 (r_22(1) - delta_22(1))
```

(135) holds for s = 2, 6, 10 and, in the same form, differs at 999 of 1999 addresses for s = 4, 8, 12 (the row carries no range of s). e_10 has the Euler product he gives, with c_p = u^2 - (4v)^2, u^2 + (4v)^2 = p^2; e_12 has his product over odd primes; for e_16 the factor at 2 is as described in section 5. The web copy of (133) drops a minus sign between its first two odd terms; it was run with the alternating signs of (134).

### 6.11 Paper 21: the finite forms of D(n) in c_q(n)

49 tests, 49 hold: the printed periods of c_1 to c_10; (2.1), (2.2), (2.4); (3.1), (3.2); (4.1), (4.2), (4.3); (5.1), (5.4), (5.5), (5.8), (5.9); (9.2) with D(n) = phi_s(n); and the four Lambert series (10.1) to (10.4) summed as written on each tray. Each finite identity is judged with exact fractions for three functions F and then, cleared of denominators, summed on every tray from the residues of its pieces. (4.3) and (5.9) hold where n is not a square; at a square the middle divisor is counted twice, so the right side is D(n) + F(sqrt n, sqrt n), and (d(n) + 1)/2.

### 6.12 The squares table by the fifth operator's step

Anthony Diaz, 25 December, on line 6 of the table: the step from one coefficient to the next is transduction, the fifth operator. The repo proves that operator's lane statement, `transduction_lane_iff` (formal/universal/WindingEngine.lean, line 34), for any natural number M, any tray b > 0 and any integers r, k, q:

```
(r mod b + (M mod b)(q mod b)) mod b = (r + M k) mod b      exactly when      q = k   mod   b / gcd(M, b)
```

The coefficient step is that statement with the names filled in:

```
source          V = 2 E f_2s: a reading at every address on every tray        (E is his constant on the left of the line)
n-th product    f^(4s-24n)(-q) f^(24n-2s)(q^2): reading 1 at address n and 0 before it, on every tray, so the inverse is 1 by inspection
reading at n    V(n) = k_n + m_n1 k_1 + ... + m_n,n-1 k_(n-1)                  (m_ni is the reading of the i-th product at address n)
22 squares      V(2) = k_2 + 20 k_1        M = 20, the exponent of f^20(-q);  r = k_2;  k = k_1
                k_2  = V(2) - 20 V(1)
```

Compiled, not only read: `SquaresStep.lean` builds inside the repo's `formal/universal` library against `WindingEngine`, at the repo's pinned toolchain, with no sorry. Its first theorem has the repo theorem itself as its whole proof:

```
theorem coefficient_step_iff (m b : Nat) (hb : 0 < b) (k₂ k₁ q : Int) :
    targetLaneProjection (k₂ % b) q ((m : Int) % b) b = (k₂ + (m : Int) * k₁) % b ↔
      quotientObservation (reducedTargetPeriod m b) q = quotientObservation (reducedTargetPeriod m b) k₁ :=
  transduction_lane_iff m b hb k₂ k₁ q

toolchain: leanprover/lean4:v4.27.0-rc1
repo: Theory-of-the-One main 0433d10, formal/universal copied to scratch; SquaresStep added to the lakefile roots
$ lake build SquaresStep
ℹ [7/7] Replayed SquaresStep
info: SquaresStep.lean:117:0: 'KElimination.SquaresStep.coefficient_step_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:118:0: 'KElimination.SquaresStep.derived_coefficient_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:119:0: 'KElimination.SquaresStep.squares22_step' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:120:0: 'KElimination.SquaresStep.squares22_printed_second_right_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:121:0: 'KElimination.SquaresStep.squares22_printed_second_on_safe_basis' does not depend on any axioms
info: SquaresStep.lean:122:0: 'KElimination.SquaresStep.squares22_printed_first_on_safe_basis' does not depend on any axioms
info: SquaresStep.lean:123:0: 'KElimination.SquaresStep.star_read_of_step' depends on axioms: [propext, Classical.choice, Quot.sound]
info: SquaresStep.lean:124:0: 'KElimination.SquaresStep.squares30_star_read_36_37' depends on axioms: [propext, Classical.choice, Quot.sound]
Build completed successfully (7 jobs).
sorry or error lines: 0
```

The file also proves the step read the other way (the second coefficient derived as V(2) - m q is right on tray b under the same condition), the 22-squares case with its numbers, and that the printed second coefficient is right on tray b exactly when b / gcd(20, b) divides 6144. A negative multiplier -m, as in step 4 of the 34-squares line, is the theorem at M = m with k replaced by -k.

Run with every k_n and every m_ni taken as a reading on its tray, the same step on all 20 trays, no integer formed between steps, and the coefficients read once at the boundary with K derived at that read. Every product starts with reading 1 at its own address on every tray: yes, 28 products on 20 trays. Lines for s = 5 to 17:

```
10 squares   5 f_10 = 16 f^14(q^2)/f^4(-q)
             as printed | read at lift [0] | trays 0, judge 0
12 squares   f_12 = 8 f^12(q^2)
             as printed | read at lift [0] | trays 0, judge 0
14 squares   61 f_14 = 728 f^4(-q) f^10(q^2)
             as printed | read at lift [0] | trays 0, judge 0
16 squares   17 f_16 = 256 f^8(-q) f^8(q^2)
             as printed | read at lift [0] | trays 0, judge 0
18 squares   1385 f_18 = 24416 f^12(-q) f^6(q^2) - 256 f^30(q^2)/f^12(-q)
             as printed | read at lift [0, 0] | trays 0, judge 0 | multipliers, step 2: 12
20 squares   31 f_20 = 616 f^16(-q) f^4(q^2) - 128 f^28(q^2)/f^8(-q)
             as printed | read at lift [0, 0] | trays 0, judge 0 | multipliers, step 2: 16
22 squares   50521 f_22 = 1109416 f^20(-q) f^2(q^2) - 944768 f^26(q^2)/f^4(-q)
             printed line has 1103272, -821888 | read at lift [0, 0] | trays 0, judge 0 | multipliers, step 2: 20
24 squares   691 f_24 = 16576 f^24(-q) - 32768 f^24(q^2)
             as printed | read at lift [0, 0] | trays 0, judge 0 | multipliers, step 2: 24
26 squares   2702765 f_26 = 70263696 f^28(-q)/f^2(q^2) - 244140672 f^4(-q) f^22(q^2) + 4096 f^46(q^2)/f^20(-q)
             not in his table | read at lift [0, 1, 0] | trays 0, judge 0 | multipliers, step 2: 28; step 3: 352, 4
28 squares   5461 f_28 = 152904 f^32(-q)/f^4(q^2) - 797184 f^8(-q) f^20(q^2) + 2048 f^44(q^2)/f^16(-q)
             not in his table | read at lift [0, 0, 0] | trays 0, judge 0 | multipliers, step 2: 32; step 3: 468, 8
30 squares   199360981 f_30 = 5980796664 f^36(-q)/f^6(q^2) - 42401497344 f^12(-q) f^18(q^2) + 1224439808 f^42(q^2)/f^12(-q)
             not in his table | read at lift [1, 1, 1] | trays 0, judge 0 | multipliers, step 2: 36; step 3: 600, 12
32 squares   929569 f_32 = 29746176 f^40(-q)/f^8(q^2) - 268763136 f^16(-q) f^16(q^2) + 33554432 f^40(q^2)/f^8(-q)
             not in his table | read at lift [0, 1, 0] | trays 0, judge 0 | multipliers, step 2: 40; step 3: 748, 16
34 squares   19391512145 f_34 = 659311281856 f^44(-q)/f^10(q^2) - 7261009709568 f^20(-q) f^14(q^2) + 2441406251008 f^38(q^2)/f^4(-q) - 65536 f^62(q^2)/f^28(-q)
             not in his table | read at lift [1, 1, 1, 0] | trays 0, judge 0 | multipliers, step 2: 44; step 3: 912, 20; step 4: 11792, 156, -4
```

All 13 lines hold at all 2,000 addresses on every tray (0 tray mismatches) and on the judge. 7 of the 8 printed lines come back as printed; the line for 22 squares comes back with 1109416, -944768. (147) is stated for every s, and the same step gives the lines for 26, 28, 30, 32, 34 squares, which his table, ending at 24, does not have. The same 13 lines come out when each coefficient is read at the boundary before the next step (13 of 13 equal), and from the closed divisor forms by plain integers (second route).

Read off these lines (checked on the seven lines): with s = 4n + 1 (10, 18, 26, 34 squares, n products) the last coefficient is 16, -256, 4096, -65536, that is -(-16)^n; with s = 4n + 2 (12, 20, 28 squares) it is 8, -128, 2048, half of that. Two lines of each family are his, the others are from this run. The next case is node D14.

Why 2,000 addresses settle the lines past his table (field knowledge, mine; the run stands without it): with f(-q) = f(q^2)^3 / (f(q) f(q^4)), each product is a form of weight s for the group of level 4, with orders n, n and s/2 - 2n at its three cusps. His range n <= (s-1)/4 is exactly s/2 - 2n > 0. Two such forms that agree at addresses 0 to floor(s/2) agree at every address (the valence bound), and floor(s/2) is at most 8 here. The orders, the weight and the two divisibility conditions are checked by plain integers in the second route.

Line 6 under the step:

```
printed first coefficient     1103272 = 22 x 50521 - (2^13 - 2)       right on trays [2, 3]
true first coefficient        1109416 = 22 x 50521 - (2^11 - 2)
printed second coefficient    -821888 = V(2) - 20 x 1103272            the step on the printed first: holds on 20 of 20 trays
true second coefficient       -944768 = V(2) - 20 x 1109416
second coefficient right on trays [2, 3, 5]; the theorem's condition, first right mod b / gcd(20, b), gives [2, 3, 5]
printed line, addresses of 2,000 that differ, by tray: 2: 0, 3: 0, 5: 1433, 7: 1417, 11: 1842, 13: 1866, 17: 1870, 19: 1896, 30030: 1997, 34: 1870, 57: 1896, 115: 1969, 203: 1980, 341: 1895, 481: 1994, 30031: 1998, 30029: 1998, 901830930: 1998, 901830931: 1998, 901830929: 1998
```

The print therefore holds one slip, 2^13 where 2^11 belongs in the first coefficient, and its second coefficient is the fifth operator's step applied to that first one. On lanes 2 and 5 the reduced period b / gcd(20, b) is 1, so there the second coefficient asks nothing of the first: the printed second coefficient is right on lane 5, where the printed first is not. The whole printed line holds on lanes 2 and 3, because 6144 = 2^11 x 3.

The theorem's condition was also run as a test: for every step of every line with two or more products, on each of the 20 trays, the earlier coefficient was shifted by 1 to 4,000; the later coefficient stays right exactly when the shift is 0 mod b / gcd(m, b). 1,760,000 of 1,760,000 cases agree.

### 6.13 The star lift at 36/37: the weight on its own shell

Anthony Diaz, 25 December: a star lift at 36/37 completing the winding is the logical step. The frame is the thesis' own (`theory_of_the_one.md`, Figure 2: shell 36, anchor 37, K = (r - s) mod 37). Where it sits in Ramanujan's material is my reading, in two places, each read off functions already run.

**In the squares table.** The multiplier of the step in 6.12 is the exponent of f(-q) in the first product, 4s - 24. It is 36 for 30 squares. On the tray next to the multiplier it reads -1, so the first coefficient is read by one subtraction, the inverse -1 by inspection:

```
30 squares     V(2) = k_2 + 36 k_1        on tray 37:   k_1 = k_2 - V(2)
theorem star_read_of_step (m : Nat) (k₂ k₁ : Int) : (k₂ - (k₂ + (m : Int) * k₁)) % ((m : Int) + 1) = k₁ % ((m : Int) + 1)
theorem squares30_star_read_36_37 : ((-42401497344 : Int) - 172907182560) % 37 = (5980796664 : Int) % 37
```

Both are in `SquaresStep.lean` and build with no sorry. The same read holds for every line on the tray m + 1: 13 for 18 squares, 17 for 20, 29 for 26, 37 for 30, all lanes the trays already carry.

**On the weight.** Table I is indexed by the weight. On lane l the reading of Phi(0, r) depends on r through r mod (l - 1) only, so the weight is an address on a shell of l - 1 and the lane is that shell plus one. For lane 37 the pair is 36/37. On the trays, 2,000 addresses:

```
lane  2   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
lane  3   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
lane  5   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
lane  7   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
lane 11   Phi(0, r + 36) = Phi(0, r) at every address for  0 of the 36 values r = 1..36      l - 1 divides 36: no
lane 13   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
lane 17   Phi(0, r + 36) = Phi(0, r) at every address for  0 of the 36 values r = 1..36      l - 1 divides 36: no
lane 19   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
lane 23   Phi(0, r + 36) = Phi(0, r) at every address for  0 of the 36 values r = 1..36      l - 1 divides 36: no
lane 29   Phi(0, r + 36) = Phi(0, r) at every address for  0 of the 36 values r = 1..36      l - 1 divides 36: no
lane 31   Phi(0, r + 36) = Phi(0, r) at every address for  0 of the 36 values r = 1..36      l - 1 divides 36: no
lane 37   Phi(0, r + 36) = Phi(0, r) at every address for 36 of the 36 values r = 1..36      l - 1 divides 36: yes
```

The shell of 36 is complete on lanes [2, 3, 5, 7, 13, 19, 37], and on the other five not for a single r. Those seven lanes are the primes of the denominator of B_36: 1919190 = 2 x 3 x 5 x 7 x 13 x 19 x 37 = 2730 x 19 x 37, the contract's sheet shell 2730 = 30030/11, the extension lane 19 and lane 37. Lane 11 is the one Safe Basis lane outside, as it is at weight 12.

Completing the winding returns the unit. His Table I ends at weight 32; the same construction at weight 36 gives a line with integer coefficients, which holds at every address on all 20 trays:

```
26315271553053477373 + 138181680 Phi(0,35) =
      + 1792339973230660623 Q^9
      + 16289678778066366750 Q^6 R^2
      + 8095347742018950000 Q^3 R^4
      + 137905059737500000 R^6
on lanes [2, 3, 5, 7, 13, 19, 37] the right side reads 26315271553053477373 at address 0 and 0 at every other address
```

So on lane 37 one lap of 36 in the weight changes no reading: Table I line 16, which lane 37 turns into a product (6.7), holds there again at weights 68, 104 and 140 (3 tests), with the weight read as r = 32, s = 31, 30, 29 and K = (r - s) mod 37 = 1, 2, 3.

**The winding that keeps the lock.** Lane 37 reads 0 on the constant of line 16, the numerator of B_32/32. Exact integers, every one formed and its base-37 digits read (no modulus at a power of 37):

```
shell 36      weights 32 + 36K, K = 0..46      lane 37 reads 0 on the numerator of B_w/w at all 47; two digits deep only at K = [7, 44]
              (B_w/w)/37 on lane 37, K = 0..36:  [1, 22, 6, 27, 11, 32, 16, 0, 21, 5, 26, 10, 31, 15, 36, 20, 4, 25, 9, 30, 14, 35, 19, 3, 24, 8, 29, 13, 34, 18, 2, 23, 7, 28, 12, 33, 17]
              every lap of 36 moves it by 21; from the readings at K = 0 and K = 1 alone, K = -1 x 21^-1 = 7 (mod 37)
shell 1332    weights 284 + 1332 j, j = 0..36   two digits deep at all 37; three digits deep only at j = [28]: weight 37580
              (B_w/w)/37^2 on lane 37, j = 0..36: [4, 25, 9, 30, 14, 35, 19, 3, 24, 8, 29, 13, 34, 18, 2, 23, 7, 28, 12, 33, 17, 1, 22, 6, 27, 11, 32, 16, 0, 21, 5, 26, 10, 31, 15, 36, 20]
              every lap of 1332 moves it by 21; from the readings at j = 0 and j = 1 alone, j = -4 x 21^-1 = 28 (mod 37)
control       weights 30 + 36K, K = 0..7        lane 37 reads 0 at none
```

Two routes agree on the first digit at every K (tangent numbers by Seidel's triangle; power sums below 37^2), and the second route adds a third (the standard Bernoulli recurrence to weight 284) and a different power sum for the second digit. Each winding was found twice: by reading all 37 candidates, and by one subtraction and one inverse on lane 37 from two readings, the form of the K-read. They agree: 7, then 28. The weight at which lane 37 reads 0 three digits deep is 32 + 36 x (7 + 28 x 37) = 37580; every lift adds one base-37 digit to that winding.

Where the two towers part: the second shell here, 1332 = 36 x 37, is the first lift of the star tower from 36/37. The next shell of the lock is 36 x 37^2 = 49,284, one digit deeper on the same lane; the star tower's next shell is 1332 x 1333 = 1,775,556 with anchor 1333 = 31 x 43, and on tray 1333 the shell 1332 is not complete (its power map has period 210). Past the first lift the lock follows lane 37's depth, not the next star anchor (node D15).

## 7. Tension and friction, as tests

| Node | What presses | Test | Gate | Status |
|---|---|---|---|---|
| D1 | Only 341 of 2,895 equations are run; 590 open ones are already integers at an address. | Run them as written, paper 20 (112), paper 15 (85), paper 18 (82), paper 21 (63) first; many of these rows are conditions and definitions that the coarse sort counts as equations. | 0 tray mismatches; every failure named as copy, author or unsettled. | PENDING |
| D2 | Paper 15 (highly composite numbers, 712 rows) is the largest paper and its table is not in the web copy as text. | Load the table from the 1915 print as written states; test each entry on the trays. | Every entry admitted and matching its divisor count. | BLOCKED on the print |
| D3 | Lines that differ from exact data as the web copy prints them: three in papers 29 and 30, (34), (133), line 6 of the squares table (2^13 for 2^11 in its first coefficient, section 6.12) and the factor at 2 of (162) in paper 18, two printed-digit rows in paper 6. | Open the prints (the casebook holds the scan for (4.4)). | Each row marked copy or print. | PENDING |
| D4 | 144 Dirichlet-series rows, 641 values with pi, 244 integrals, 296 limits, 379 inequalities are open. | The forms of section 5; integrals by term-by-term moments as run for R01-0055, R01-0057, R01-0058. | Exact multipliers equal, or an exact enclosure; a row with neither is reported as outside the trays. | PENDING |
| D5 | The lock of 6.1 and the split of 6.2 are measured (to 2,000 and 20,000 addresses), with a short reason. | State and prove them in Lean beside CrankCompose, from the lane's power map. | Lean proof with no sorry. | PENDING |
| D6 | Live counts in 6.3 are 4 to 19 on lanes 23 to 31. | Widen to 1,000,000 addresses with a compiled generator. | No non-zero reading at a multiple; at least 100 live addresses per lane. | PENDING |
| D7 | 25 thin atlas rows (for instance classes 5 and 31 modulo 37 on lane 3 for x f(x^4)^6). | Same widening. | Each thin row becomes a lock or is dropped. | PENDING |
| D8 | 266,666 integers were past the first lift and unread. | Admit at the next lifts as the contract does at the first. | 0 reads differing from the judge. | PENDING |
| D9 | The Questions, the notebooks, the last letter and the lost notebook are not in the ledger. | Extract each from a verbatim source and append to the ledger. | Rows with source and hash. | PENDING |
| D10 | 18 of the 37 check-offs rest on reading, not on an automatic match. | Add a named form for each and rerun the matcher. | Each matched on a line, or moved to "in part". | PENDING |
| D12 | In WindingEngine.lean the M of `transduction_lane_iff` is read as the shell's period; in 6.12 it is a product's reading at an address (20 for 22 squares). The theorem takes any M. | State the squares step in Lean as that theorem at M = the multiplier. | Compiles with no sorry. | PASS: `SquaresStep.lean`, built in a copy of `formal/universal`; the repo is unchanged, the file is yours to add |
| D14 | The last coefficient is -(-16)^n in the four lines with s = 4n + 1. | Run 42 squares (s = 21, five products). Written before any run: with E_21 = 370371188237525 on the left, the last coefficient is 1048576. | Equal, and the line holds on every tray; a coefficient past the first lift is read at the next lift. | PENDING |
| D13 | The lines for 26, 28, 30, 32, 34 squares are run on 2,000 addresses. | Each product's order at the three cusps, its weight and level conditions, then the valence bound for weight s (field knowledge, mine). | Orders positive; bound below 2,000. | PASS: orders n, n, s/2 - 2n; bound at most 8 addresses |
| D15 | The third digit of the winding in 6.13 is not run. Past the first lift the lock's shells are 36 x 37^t, the star tower's are P(P + 1). | Read (B_w/w)/37^3 at weights 37580 + 49284 j from power sums below 37^3. Written before any run: if every lap again moves the reading by 21, the K-read from the one reading already in hand (3) gives j = 21, weight 1,072,544. | Four digits deep at exactly one j of 37, equal to the K-read. | PASS: 21 at weight 1,072,544; followed to lift 7, winding digits 7, 28, 21, 30, 4, 17, 26 (follow_the_front_report.md) |
| D16 | 6.13 rests on runs for the shell statement. | State in Lean, by exhaustion over the 37 residues: d^(r + 36) = d^r on lane 37. | Compiles with no sorry. | PENDING |
| D11 | The handoff bundle's `verify_handoff_bundle.py` uses a Fermat-family residue call and a Fermat inverse (`pow(a, (p-1)//2, p)`, `pow(5, 9, 11)`), which your rules list as tools not used. | Replacements written (`verify_handoff_bundle_no_fermat.patch`): the square-set class and the inverse by extended Euclid (9, since 5 x 9 = 45 = 4 x 11 + 1). | Equal on every a and every odd prime below 400: PASS. The script itself, with its compiled generators, was not run here. | PASS for the two functions; the script run is yours |

## 8. My choices, each with its undo

| Choice | Why | Undo |
|---|---|---|
| The algorithm list is the equation ledger | No separate list was found. | Give the list; `checkoff.py` runs on any table with a TeX column. |
| Individual work = Collected Papers 1 to 30 | Sole author. | Add 31 to 37 or the letters; the extractor takes a page per paper. |
| Source = the web transcription | It carries the TeX. | Swap in another source; three copy errors and one missing 0 (R25-0025) are already flagged. |
| Trays: lanes 2 to 13, extension 17 and 19, sisters 34, 57, 115, 203, 341, 481 | The sisters are those of your choices ledger row L-12; they carry lanes 17, 19, 23, 29, 31, 37. | Any other sisters in the contract's Config; the tests do not name them. |
| Window 2,000 addresses; 20,000 for section 6.2 and 6.3 | Time. | RAM_N in `run_core.py`; `run_wide(n)`. |
| K read at the shell and the first lift only | One retry. | Add lifts in `admit_read`. |
| f(-q) in line 4 of (65) read as the product with x replaced by -x | The line holds with it. | One function in `tests_wide.py`. |
| Tray forms for the open rows (section 5) | To reach the invariant's form. | Each is one row of the table; none is written into your papers. |
| The sort of rows by form is by regular expression and coarse | One mis-sort found and fixed (R30-0005). | `classify.py`. |
| A judge outside the tray path | To compare, never to feed a tray. | The wide run of section 6 uses none. |
| The reasons given in section 6 | Field knowledge brought in where it reconnects pieces. | The runs stand without them. |
| Constants on the left of the lines past 24 squares | His table stops at 24; E_13, E_15, E_17 are from the secant-number recurrence, the constants for 28 and 32 squares from his Bernoulli numbers. | `secant_numbers` in `d1_squares_chain.py`. |
| Lines run to 34 squares | Every coefficient to there is read at the shell or the first lift. | The range of s in `run_native`. |

## 9. Files

- `ramanujan_solo_equations_checkoff.csv`: the ledger, one row per equation, with its mark, where it is in the system, the pattern hits, the run result and its tray form.
- `checkoff_pattern_hits.csv`: every automatic match with file and line.
- `tray_test_results.csv` and `tray_run_log.txt`: every test with its exact counts.
- `lock_atlas_ramanujan_sequences.csv` (2,000 addresses) and `lock_atlas_wide_window_20000.csv`.
- `ramanujan_solo_papers.csv`: the thirty papers with source and page hash.
- `lane37_winding_log.txt`: the exact-integer run of 6.13, every candidate with its digits.
- `SquaresStep.lean` and `squares_step_lean_check.txt`: the squares step as the repo's lane theorem, and its build output.
- `second_route_checks.txt`: the 58 checks by plain integers.
- `ramanujan_cram_harness.zip`: the scripts, in run order in its README.
- `verify_handoff_bundle_no_fermat.patch`.

