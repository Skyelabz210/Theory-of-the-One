# ramB: nodes D6, D7, D8 and D14 of the friction table (Ramanujan's solo papers on the CRAM trays)

Agent ramB, 2026-12-26. The files read are the earlier report `ramanujan_solo_on_cram_report.md` (friction table in its section 7, the products of
paper 18 in 6.3, the lock atlas in 6.6) and its harness, copied unmodified to /home/claude/agents/ramB/h/. Contract: the repository's `AGENTS.md`, sha256
`8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea`; the three copies I hashed are byte-identical (section 14).

Every number in this report sits behind a verbatim excerpt of what a cell printed (trailing spaces removed). Each excerpt names the cell by its
description and run id and the saved file it comes from. `cells_index.txt` lists the 23 cells that ran before it was written;
`earlier_cells_outputs.txt` holds the recorded outputs of the earlier cells that left no log file of their own; section 14 holds the numbers that the
building of this report computed from the saved files.

Words, on first use. **Lift t** is the star P_t of the contract: P_0 = M = 30,030 and P_t = P_(t-1) (P_(t-1) + 1); the three trays of lift t are P_t,
P_t + 1 and P_t - 1, each running on its own modulus (the code says "rung"; "the first lift" is t = 1). **Judge**: the exact integer, computed outside the
tray path and used only to compare afterwards. **Address** n: the index of a coefficient. **Live address**: an address where a lane reads 0 while another
tray reads non-zero there, so the integer is certified non-zero (no judge is used on the 1,000,000-address window). **Forced pair** (section 6.3 of the
earlier report): a (product, lane) pair whose lane reads 0 at every one of its own multiples and has at least one live address. **Atlas row** (6.6): a
sequence, a value lane, an address modulus and a set of classes of the address on which that lane reads 0; **lock**: at least 15 live addresses in the
2,000-address atlas; **thin**: 1 to 14; **support row**: none, the integer itself is 0 there. Grades: OBSERVED, MEASURED, ARITHMETIC, HYPOTHESIS_ACTIVE,
REJECTED_BY_GATE.

## 1. Results

The four friction-table rows, quoted from section 7 of the earlier report (the pass line is its Gate column, written before any run):

/home/claude/results/ramanujan_solo_on_cram_report.md (table rows D6, D7, D8, D14):

```
| D6 | Live counts in 6.3 are 4 to 19 on lanes 23 to 31. | Widen to 1,000,000 addresses with a compiled generator. | No non-zero reading at a multiple; at least 100 live addresses per lane. | PENDING |
| D7 | 25 thin atlas rows (for instance classes 5 and 31 modulo 37 on lane 3 for x f(x^4)^6). | Same widening. | Each thin row becomes a lock or is dropped. | PENDING |
| D8 | 266,666 integers were past the first lift and unread. | Admit at the next lifts as the contract does at the first. | 0 reads differing from the judge. | PENDING |
| D14 | The last coefficient is -(-16)^n in the four lines with s = 4n + 1. | Run 42 squares (s = 21, five products). Written before any run: with E_21 = 370371188237525 on the left, the last coefficient is 1048576. | Equal, and the line holds on every tray; a coefficient past the first lift is read at the next lift. | PENDING |
```


| Node | Result | Status |
|---|---|---|
| D6 | 30 forced pairs of section 6.3 (9 products x the 11 lanes 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37) at the 1,000,000 addresses 0 to 999,999: 0 non-zero readings at multiples; smallest live count 146 (Psi_4, lane 29); 0 pairs under 100 live; the forced set equals the 20,000-address set. Live counts on lanes 23 to 31: 4 to 19 at 20,000 addresses, 146 to 589 at 1,000,000. | PASS (MEASURED). The first verdict line printed FAIL: my coding slip, section 8. |
| D7 | 23 of the 25 thin rows LOCK (live at least 100, smallest 146, 0 non-zero readings in their classes); 2 rows DROPPED (one series listed under two names, Psi_6 and chi: lane 3, classes 5 and 31 modulo 37; 1,546 non-zero readings in the classes, the first at address 2029). The dropped row is one of 12 rows of the nine products that were in the 2,000-address atlas and are gone at 1,000,000 addresses; the other 11 are the Psi_2 support rows of the same two classes. All 12 are window artifacts (section 4). | PASS (MEASURED) |
| D8 | 266,666 of 266,666 integers past the first lift read by the contract at lifts 2, 3, 4: 143,664 / 110,359 / 12,643 (largest 107 digits); 152 of 152 tests; 0 reads differ from the judge; 0 reads at a lift other than the contract's interval test names; 272.2 s, one process. | PASS (MEASURED) |
| D14 | equal: the left side is E_21 = 370371188237525 and the last coefficient is 1048576; the line holds on 23 trays x 2,000 addresses with 0 non-zero residues; the two coefficients past the first lift (addresses 2 and 3) were read at lift 2. | PASS (MEASURED) |

The D14 line, as read: `370371188237525 f_42(q) = 15555589903878896 f^60(-q) f^-18(q^2) - 295558407110971264 f^36(-q) f^6(q^2) + 760175956054921216 f^12(-q) f^30(q^2) - 24414062500020224 f^-12(-q) f^54(q^2) + 1048576 f^-36(-q) f^78(q^2)`.

Nothing is BLOCKED. Open items: a ruling on the D6 pass line (section 3, last paragraph), two harness keys missing (section 9), and the PENDING nodes of section 12.

## 2. Setup and contract controls

Every cell that forms contract states printed the four controls before any data, with the same result:
`{"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true,
"T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}`. The cells that only read saved files (verdicts, validation, why,
facts, cross-check, corrections) form no state and print no controls; the T03f cell of section 7 ran the contract's own `run_controls` on two configurations.

D6 and D7 setup as printed (primary, each sister with d = gcd(M, A) and the lane it guards, starting offset and source, declared dependent registers, K reads
and transductions, trays):

Cell "ramB: D6 and D7 at 1,000,000 addresses, compiled generator, contract controls first" (run_5wt0j514mv039963jm8a4c87j0, succeeded), saved in ramB/D6_D7_run_log.txt:

```
contract file /home/claude/skyelabz210/theory-of-the-one/AGENTS.md  sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
setup: primary S6 = (2, 3, 5, 7, 11, 13), M = 30030, unbroken; extension lanes (declared, d = gcd(M, A) = 1) (17, 19); star pair 30031 and its other orientation 30029
  sister 34: d = gcd(M, A) = 2, guards lane 2, carries the outside lane 17; coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  sister 57: d = gcd(M, A) = 3, guards lane 3, carries the outside lane 19; coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  sister 115: d = gcd(M, A) = 5, guards lane 5, carries the outside lane 23; coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  sister 203: d = gcd(M, A) = 7, guards lane 7, carries the outside lane 29; coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  sister 341: d = gcd(M, A) = 11, guards lane 11, carries the outside lane 31; coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  sister 481: d = gcd(M, A) = 13, guards lane 13, carries the outside lane 37; coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  starting offset: address 0 of each series, the constant term of the product as Ramanujan defines it (R18-0221, R18-0229); each address n is its own written state, read on every tray by that tray's own arithmetic
  declared dependent register: the outside primes 17, 19 (extension trays 17, 19), 23, 29, 31, 37 (sisters 115, 203, 341, 481 read mod 23, 29, 31, 37)
  K reads / transductions: none needed here (classes are read on lanes, no integer is formed); lane views of the sisters are reductions of the sister reading modulo a divisor of its modulus
  trays of this run: (2, 3, 5, 7, 11, 13, 17, 19, 34, 57, 115, 203, 341, 481, 30031)  (each run on its own modulus by ramB_gen_wide.c; no tray sees another)
```


D8 setup as printed (the D14 tray cell printed the same sister lines; section 6):

Cell "ramB: D8 main run, the 152 tests (266,666 integers past the first lift) read at lifts 2, 3, 4 by the contract on trays that run on their own moduli; contract controls first; stops launching tests …" (run_8p3cp9wk00sn1szf6ks1qhedqt, succeeded), saved in ramB/D8_main_log.txt:

```
contract file /home/claude/skyelabz210/theory-of-the-one/AGENTS.md  sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
setup: primary S6 = (2, 3, 5, 7, 11, 13), M = 30030, unbroken; extension lanes (17, 19); sisters (34, 57, 115, 203, 341, 481) with d = gcd(M, A) = [2, 3, 5, 7, 11, 13] guarding lanes [2, 3, 5, 7, 11, 13]; star pair 30031 and 30029; first lift P_1 = 901830930 with 901830931, 901830929
  starting offset: address 0 of each series; each address is its own written state with source = the test's ledger id and event = the address; K derived at each read by State.boundary_X(), none stored or carried; no transductions
  declared dependent registers: outside primes 17, 19, 23, 29, 31, 37 (extension trays and sisters 115, 203, 341, 481); the lifted trays (P_t, P_t + 1, P_t - 1) each run on their own modulus
registered 347 tests (33.6 s); earlier run: 152 tests with integers past the first lift, 266666 integers
test keys of the earlier run not registered by my copy: 2; mapped to the s = 11 test's left side: 2 ['R18-0299 [f_22] as the web copy prints it', 'R18-0299 [f_22] with 1109416 and -944768, R18-0298']
   judge for a test not in step 1: R18-0299 [f_18], R18-0298 (147), R18-028 | 1581 past the first lift (earlier run 1581)
   judge for a test not in step 1: R18-0299 [f_20], R18-0298 (147), R18-028 | 1244 past the first lift (earlier run 1244)
   judge for a test not in step 1: R18-0299 [f_22] as the web copy prints i | 1972 past the first lift (earlier run 1972)
   judge for a test not in step 1: R18-0299 [f_24], R18-0298 (147), R18-028 | 1924 past the first lift (earlier run 1924)
   judge for a test not in step 1: R18-0281 (135) [s = 10] | 1929 past the first lift (earlier run 1929)
   judge for a test not in step 1: R18-0299 [f_22] with 1109416 and -944768 | 1972 past the first lift (earlier run 1972)
tests by the highest lift the judge's integers need: {2: 71, 3: 71, 4: 10}
judge integers past the first lift per test equal the earlier run's past_rung1 for 152 of 152 tests; judge total 266666; earlier total for these tests 266666
```


K reads and transductions. D6 and D7: none (classes are read on lanes; no integer is formed). D8: K is derived at each read inside `State.boundary_X()`,
none stored or carried, no transductions. D14: 5 coefficient reads and 10 multiplier reads at the shell and the first lift, 2 coefficient reads at lift 2,
K derived at each read, none stored, no transductions (D14 excerpt, section 6).


## 3. D6: the live counts of section 6.3 at 1,000,000 addresses

Pass line, written before the run (the Gate column of the friction table): no non-zero reading at a multiple, and at least 100 live addresses per lane.

Test. A compiled generator (`ramB_gen_wide.c`, integers only, `gcc -O3`) reads the nine named products of paper 18 (R18-0221, R18-0229): tau,
Psi_2, Psi_4, Psi_6 (= chi), Psi_8, Psi_12 (= Omega), P, chi_4, Theta, at the addresses 0 to 999,999 on 15 trays, each on its own modulus: 2, 3, 5, 7, 11,
13, 17, 19, 34, 57, 115, 203, 341, 481, 30031. A tray multiplies its series by Euler's pentagonal series and Jacobi's series for f^3 and reduces once per
step on its own modulus: no Garner, no mixed radix, no CRT, no Fermat inverse. Lane l (the primes 3 to 37) is read on the tray that carries it, reduced
modulo l: 3 to 13 on their primary trays, 17 and 19 on the extension trays, 23 on 115, 29 on 203, 31 on 341, 37 on 481. The 8 pairs of trays with gcd above 1
are checked for the phase lock of T05 (agreement modulo the gcd) over the whole window, on whole arrays and not one State per address (choice 2, section 10).
A reader control, one lane-7 reading raised by 1, is caught.

Cell "ramB: D6 and D7 at 1,000,000 addresses, compiled generator, contract controls first" (run_5wt0j514mv039963jm8a4c87j0, succeeded), saved in ramB/D6_D7_run_log.txt:

```
gcc rc 0
[... 15 lines of the file omitted ...]
generator total 93.6 s for 15 trays x 9 products x 1000000 addresses
product 0 tau(n): x f(x)^24: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 1 Psi_2(n): x f(x^12)^2: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 2 Psi_4(n): x f(x^6)^4: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 3 Psi_6(n) = chi(n): x f(x^4)^6: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
  control (reader): lane 7 reading of Psi_6(n) = chi(n): x f(x^4)^6 raised by 1 at address 8638: non-zero readings at multiples of 7 = 1, first at 8638
product 4 Psi_8(n): x f(x^3)^8: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 5 Psi_12(n) = Omega(n): x f(x^2)^12: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 6 P(n): x f(x^2)^4 f(x^4)^4: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 7 chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
product 8 Theta(n): x f(x)^8 f(x^2)^8: pairwise phase locks (T05, mod gcd of every pair of the 15 trays), 8 pairs with gcd > 1, 1000000 addresses: 0 violations
analysis done at 99.9 s
```


The lanes of every product at 1,000,000 addresses, with the live counts (first line of each product: the lanes that read 0 at each of their own multiples;
second line: the lanes that do not):

Cell "ramB: D6 and D7 at 1,000,000 addresses, compiled generator, contract controls first" (run_5wt0j514mv039963jm8a4c87j0, succeeded), saved in ramB/D6_D7_run_log.txt:

```
tau(n): x f(x)^24
   lanes that read 0 at each of their own multiples (live addresses): 3 (333333), 5 (199999), 7 (142857)
   lanes that do not (first multiple with a non-zero reading, the reading): 11 (n=11, reads 1), 13 (n=13, reads 8), 17 (n=17, reads 10), 19 (n=19, reads 7), 23 (n=23, reads 1), 29 (n=29, reads 24), 31 (n=31, reads 21), 37 (n=37, reads 31)
Psi_2(n): x f(x^12)^2
   lanes that read 0 at each of their own multiples (live addresses): 3 (0)
   lanes that do not (first multiple with a non-zero reading, the reading): 5 (n=25, reads 4), 7 (n=49, reads 1), 11 (n=121, reads 1), 13 (n=13, reads 11), 17 (n=289, reads 16), 19 (n=361, reads 1), 23 (n=529, reads 1), 29 (n=841, reads 28), 31 (n=961, reads 1), 37 (n=37, reads 2)
Psi_4(n): x f(x^6)^4
   lanes that read 0 at each of their own multiples (live addresses): 3 (0), 5 (3962), 11 (888), 17 (390), 23 (224), 29 (146)
   lanes that do not (first multiple with a non-zero reading, the reading): 7 (n=7, reads 3), 13 (n=13, reads 2), 19 (n=19, reads 8), 31 (n=31, reads 27), 37 (n=37, reads 27)
Psi_6(n) = chi(n): x f(x^4)^6
   lanes that read 0 at each of their own multiples (live addresses): 3 (12785), 7 (2557), 11 (1089), 19 (392), 23 (276), 31 (160)
   lanes that do not (first multiple with a non-zero reading, the reading): 5 (n=5, reads 4), 13 (n=13, reads 10), 17 (n=17, reads 4), 29 (n=29, reads 13), 37 (n=37, reads 4)
Psi_8(n): x f(x^3)^8
   lanes that read 0 at each of their own multiples (live addresses): 3 (0), 5 (5430), 11 (1225), 17 (542), 23 (311), 29 (203)
   lanes that do not (first multiple with a non-zero reading, the reading): 7 (n=7, reads 6), 13 (n=13, reads 8), 19 (n=19, reads 18), 31 (n=31, reads 29), 37 (n=37, reads 36)
Psi_12(n) = Omega(n): x f(x^2)^12
   lanes that read 0 at each of their own multiples (live addresses): 3 (166667), 19 (26316)
   lanes that do not (first multiple with a non-zero reading, the reading): 5 (n=5, reads 4), 7 (n=7, reads 3), 11 (n=11, reads 1), 13 (n=13, reads 11), 17 (n=17, reads 16), 23 (n=23, reads 13), 29 (n=29, reads 15), 31 (n=31, reads 9), 37 (n=37, reads 35)
P(n): x f(x^2)^4 f(x^4)^4
   lanes that read 0 at each of their own multiples (live addresses): 11 (45455)
   lanes that do not (first multiple with a non-zero reading, the reading): 3 (n=3, reads 2), 5 (n=5, reads 3), 7 (n=7, reads 3), 13 (n=13, reads 9), 17 (n=17, reads 16), 19 (n=19, reads 6), 23 (n=23, reads 13), 29 (n=29, reads 24), 31 (n=31, reads 26), 37 (n=37, reads 23)
chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4
   lanes that read 0 at each of their own multiples (live addresses): 3 (26550), 7 (5357), 11 (2297), 19 (837), 23 (589), 31 (342)
   lanes that do not (first multiple with a non-zero reading, the reading): 5 (n=5, reads 1), 13 (n=13, reads 9), 17 (n=17, reads 16), 29 (n=29, reads 24), 37 (n=37, reads 16)
Theta(n): x f(x)^8 f(x^2)^8
   lanes that read 0 at each of their own multiples (live addresses): 3 (333333), 5 (199999)
   lanes that do not (first multiple with a non-zero reading, the reading): 7 (n=7, reads 1), 11 (n=11, reads 3), 13 (n=13, reads 4), 17 (n=17, reads 1), 19 (n=19, reads 17), 23 (n=23, reads 11), 29 (n=29, reads 3), 31 (n=31, reads 12), 37 (n=37, reads 20)
```


Verdict under the definition of section 6.3 (forced = zero at every own multiple and at least one live address), recomputed from the saved tables by a later
cell of this session:

Cell "ramB: D6 verdict under the section 6.3 definition, D7 verdicts and atlas comparison (2,000 vs 1,000,000 addresses) from the saved tables" (run_kecyzt53pay4464fdfz8vmncpg, succeeded), saved in ramB/D6_D7_verdicts_log.txt:

```
D6 table rows: 99: 9 products x 11 lanes [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
pairs (product, lane) that read 0 at every own multiple with at least one live address in the 20,000-address table of section 6.3: 30
non-zero readings at a multiple on those pairs at 1,000,000 addresses: 0
smallest live count over those pairs at 1,000,000 addresses: 146 (Psi_4(n), lane 29)
pairs with fewer than 100 live addresses: 0 []
pairs that read 0 at every own multiple with at least one live address at 1,000,000 addresses: 30; equal to the 20,000-address set: True
support rows (zero at every own multiple, no live address: the integer itself is 0 there): 3 [('Psi_2(n)', 3), ('Psi_4(n)', 3), ('Psi_8(n)', 3)]
   lane 23 Psi_4(n)                     live addresses 20,000 -> 1,000,000: 7 -> 224
   lane 29 Psi_4(n)                     live addresses 20,000 -> 1,000,000: 4 -> 146
   lane 23 Psi_6(n) = chi(n)            live addresses 20,000 -> 1,000,000: 8 -> 276
   lane 31 Psi_6(n) = chi(n)            live addresses 20,000 -> 1,000,000: 5 -> 160
   lane 23 Psi_8(n)                     live addresses 20,000 -> 1,000,000: 10 -> 311
   lane 29 Psi_8(n)                     live addresses 20,000 -> 1,000,000: 6 -> 203
   lane 23 chi_4(n)                     live addresses 20,000 -> 1,000,000: 19 -> 589
   lane 31 chi_4(n)                     live addresses 20,000 -> 1,000,000: 12 -> 342
Psi_6(n) = chi(n): x f(x^4)^6: forced lanes [3, 7, 11, 19, 23, 31]; lanes 3 mod 4 among 3..37 [3, 7, 11, 19, 23, 31]; equal: True
chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4: forced lanes [3, 7, 11, 19, 23, 31]; lanes 3 mod 4 among 3..37 [3, 7, 11, 19, 23, 31]; equal: True
Psi_4(n): x f(x^6)^4: forced lanes with a live address [5, 11, 17, 23, 29]; lanes 2 mod 3 among 3..37 [5, 11, 17, 23, 29]; equal: True
Psi_8(n): x f(x^3)^8: forced lanes with a live address [5, 11, 17, 23, 29]; lanes 2 mod 3 among 3..37 [5, 11, 17, 23, 29]; equal: True
D6 verdict: PASS  (pass written before the run: no non-zero reading at a multiple on a forced lane, and at least 100 live addresses per forced lane)
```


Instrument check, before and after the runs. Against exact integers: 405,000 readings (9 products x 15 trays x 3,000 addresses), 0 mismatches against the
harness's exact judge (first excerpt) and again 0 against an independent exact judge (second excerpt: Miller's recurrence for the powers of f and
schoolbook products, each reduced modulo the tray), with a control (one reading raised by 1) caught. Against the earlier wide-window route (numpy) at 20,000
addresses on trays 2, 481 and 30031: 0 mismatches of 180,000 each. Against the earlier 20,000-address run: 99 of 99 forced flags and 30 of 30 live counts
equal under the section 6.3 rule (second excerpt, rule 2). The first version of that last comparison used the raw flags and printed 96 and 33: my slip, section 8.

Cell "ramB: compile C generator, validate against exact judge and earlier route, time a slice" (run_a5abn4hx91qhty6p7ehj0nyy4t, succeeded), saved in ramB/earlier_cells_outputs.txt:

```
gcc rc 0
exact judge (harness Z, packed big integers) vs C generator: N = 3000 ; 15 trays x 9 products; readings compared 405000 ; mismatches 0
earlier wide-window route (numpy) vs C generator: N = 20000 tray 2 mismatches 0 of 180000
earlier wide-window route (numpy) vs C generator: N = 20000 tray 481 mismatches 0 of 180000
earlier wide-window route (numpy) vs C generator: N = 20000 tray 30031 mismatches 0 of 180000
```


Cell "ramB: validation of the compiled generator, second version (part ii under the section 6.3 definition), exact integers at 3000 addresses on 15 trays and the earlier 20,000-address run" (run_8mhddvjswcqv6cnc5jq96dw3bv, succeeded), saved in ramB/D6_D7_generator_validation_log.txt:

```
ramB: validation of the compiled generator ramB_gen_wide.c (second version: part (ii) compares under the section 6.3 definition; the first version of this cell, run_rv86eqnsjyfxkpdp7fqwkh7464, compared raw flags and is kept below as rule 1): (i) 9 products x 15 trays x 3000 addresses against exact integers (J.C.P. Miller recurrence for the powers of f, schoolbook products, each reduced modulo the tray), (ii) the first 20,000 addresses of the 1,000,000-address files against the earlier 20,000-address run (columns live_at_20000 and forced_at_20000 of D6_live_counts_1e6.csv)
gcc rc 0
generated the 15 trays (2, 3, 5, 7, 11, 13, 17, 19, 34, 57, 115, 203, 341, 481, 30031) at 3000 addresses, 0 s
exact integers of the nine products at 3000 addresses built, 0 s; tau(2) = -24, tau(3) = 252, tau(11) = 534612 (exact)
(i) readings compared with the exact integers reduced modulo the tray: 405000; mismatches: 0
control: chi_4 on tray 481 with the reading at address 1234 raised by 1: mismatches 1
(ii) (product, lane) rows compared at 20,000 addresses: 99
   rule 1 (raw: zero at every own multiple; live count at multiples on every row): flags equal 96, live counts equal 33  (the earlier file leaves the live count at 0 on pairs it did not call forced, and does not call a pair with no live address forced)
   rule 2 (section 6.3: forced = zero at every own multiple and at least one live address): flags equal 99 of 99; pairs forced in the earlier run 30, live counts at their own multiples equal on 30; rows that differ: []
total 1 s
```


Why the first verdict line of the D6 and D7 cell says FAIL. Its verdict code counted lane 3 of Psi_2, Psi_4 and Psi_8 as forced pairs (33 forced pairs
instead of 30) and added a criterion that is not in the pass line (forced set equal to the 20,000-address run). Those three pairs read 0 at every multiple of
3 because the integer itself is 0 there: the series skip the multiples of 3 and no tray reads non-zero (0 live addresses). Section 6.3 of the earlier report
already leaves them out ("Lane 3 has no live multiple for the second pair"; its table lists them among the lanes that do not). Off by one: a missing case
inside a correct application, not a wrong technique. The printed line stays in the log:

Cell "ramB: D6 and D7 at 1,000,000 addresses, compiled generator, contract controls first" (run_5wt0j514mv039963jm8a4c87j0, succeeded), saved in ramB/D6_D7_run_log.txt:

```
structure statements of the 20,000-address run, at 1,000,000 addresses:
  Psi_6(n) = chi(n): x f(x^4)^6: forced lanes [3, 7, 11, 19, 23, 31]; lanes 3 mod 4 among 3..37 [3, 7, 11, 19, 23, 31]; equal: True
  chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4: forced lanes [3, 7, 11, 19, 23, 31]; lanes 3 mod 4 among 3..37 [3, 7, 11, 19, 23, 31]; equal: True
  Psi_4(n): x f(x^6)^4: forced lanes [3, 5, 11, 17, 23, 29]; lanes 2 mod 3 among 5..37 [5, 11, 17, 23, 29]; equal: False
  Psi_8(n): x f(x^3)^8: forced lanes [3, 5, 11, 17, 23, 29]; lanes 2 mod 3 among 5..37 [5, 11, 17, 23, 29]; equal: False
rows (product x lane) whose forced/not-forced class at 1,000,000 addresses differs from the 20,000-address run: 3 of 99
smallest live count over the forced (product, lane) pairs at 1,000,000 addresses: 0
forced pairs: 33; forced pairs with fewer than 100 live addresses: 3 [('Psi_2(n): x f(x^12)^2', 3, 0), ('Psi_4(n): x f(x^6)^4', 3, 0), ('Psi_8(n): x f(x^3)^8', 3, 0)]
D6 verdict: FAIL  (pass: no non-zero reading at a multiple on a forced lane, forced set equal to the 20,000-address run, at least 100 live addresses on every forced pair)
```


Reading. MEASURED. Axis: the 9 products of paper 18, the 11 lanes 3 to 37, the addresses 0 to 999,999 of each series. Comparator: the readings of 15 trays,
each on its own modulus (no judge on the 1,000,000 window; a live address needs another tray to read non-zero); the generator is checked against exact
integers at 3,000 addresses and against the earlier route at 20,000. Psi_6 (= chi) and chi_4 are forced on exactly the lanes 3 mod 4 among 3 to 37 (3, 7, 11,
19, 23, 31) and Psi_4 and Psi_8 on exactly the lanes 2 mod 3 among 3 to 37 (5, 11, 17, 23, 29): the same lane sets as at 20,000 addresses. Section 6.3 of the earlier
report reads them as the lanes that do not split as a^2 + b^2 (3 mod 4) and as a^2 + ab + b^2 (2 mod 3), and section 6.8 as the shape of his Euler-product formulas for the
coefficients. The window is a choice of time, not a limit: the statements say nothing about addresses from 1,000,000 on or lanes above 37.

Status: D6 PASS under the section 6.3 definition (the 30 pairs of its table). Under the literal wording of the pass line, "at least 100 live addresses per
lane" read over every lane that reads 0 at its multiples, the three lane-3 pairs of Psi_2, Psi_4 and Psi_8 have 0 live addresses and read FAIL by
construction (the integer is 0 there). I applied the section 6.3 table and ask for a ruling (section 11).

## 4. D7: the 25 thin atlas rows at 1,000,000 addresses

Pass line, written before the run: each thin row becomes a lock or is dropped. Rule used, written before the run: a thin row is a LOCK when its live count at
1,000,000 addresses is at least 100 (it is then also at least 15, the atlas's own bound) and no reading in its classes is non-zero; it is DROPPED when a
non-zero reading appears in its classes. All 25 thin rows of the atlas belong to the nine products. The per-row listing as printed by the D6 and D7 cell,
then the summary of the saved table:

Cell "ramB: D6 and D7 at 1,000,000 addresses, compiled generator, contract controls first" (run_5wt0j514mv039963jm8a4c87j0, succeeded), saved in ramB/D6_D7_run_log.txt:

```
D7: 25 thin rows in the 2,000-address atlas; 25 found among the nine products
  Psi_4(n): x f(x^6)^4                     lane  5 mod  5 classes 0      live  13 ->   3962  non-zero readings     0   => LOCK (live >= 100)
  Psi_4(n): x f(x^6)^4                     lane 11 mod 11 classes 0      live   3 ->    888  non-zero readings     0   => LOCK (live >= 100)
  Psi_4(n): x f(x^6)^4                     lane 17 mod 17 classes 0      live   1 ->    390  non-zero readings     0   => LOCK (live >= 100)
  Psi_4(n): x f(x^6)^4                     lane 23 mod 23 classes 0      live   1 ->    224  non-zero readings     0   => LOCK (live >= 100)
  Psi_4(n): x f(x^6)^4                     lane 29 mod 29 classes 0      live   1 ->    146  non-zero readings     0   => LOCK (live >= 100)
  Psi_6(n): x f(x^4)^6                     lane  3 mod 37 classes 5 31   live  13 ->   5640  non-zero readings  1546 address 2521 reads 2  => DROPPED: a non-zero reading appears
  Psi_6(n): x f(x^4)^6                     lane  7 mod  7 classes 0      live   8 ->   2557  non-zero readings     0   => LOCK (live >= 100)
  Psi_6(n): x f(x^4)^6                     lane 11 mod 11 classes 0      live   4 ->   1089  non-zero readings     0   => LOCK (live >= 100)
  Psi_6(n): x f(x^4)^6                     lane 19 mod 19 classes 0      live   2 ->    392  non-zero readings     0   => LOCK (live >= 100)
  Psi_6(n): x f(x^4)^6                     lane 23 mod 23 classes 0      live   1 ->    276  non-zero readings     0   => LOCK (live >= 100)
  Psi_6(n): x f(x^4)^6                     lane 31 mod 31 classes 0      live   1 ->    160  non-zero readings     0   => LOCK (live >= 100)
  Psi_8(n): x f(x^3)^8                     lane 11 mod 11 classes 0      live   5 ->   1225  non-zero readings     0   => LOCK (live >= 100)
  Psi_8(n): x f(x^3)^8                     lane 17 mod 17 classes 0      live   2 ->    542  non-zero readings     0   => LOCK (live >= 100)
  Psi_8(n): x f(x^3)^8                     lane 23 mod 23 classes 0      live   1 ->    311  non-zero readings     0   => LOCK (live >= 100)
  Psi_8(n): x f(x^3)^8                     lane 29 mod 29 classes 0      live   1 ->    203  non-zero readings     0   => LOCK (live >= 100)
  chi(n): f^6(x^4)                         lane  3 mod 37 classes 5 31   live  13 ->   5640  non-zero readings  1546 address 2521 reads 2  => DROPPED: a non-zero reading appears
  chi(n): f^6(x^4)                         lane  7 mod  7 classes 0      live   8 ->   2557  non-zero readings     0   => LOCK (live >= 100)
  chi(n): f^6(x^4)                         lane 11 mod 11 classes 0      live   4 ->   1089  non-zero readings     0   => LOCK (live >= 100)
  chi(n): f^6(x^4)                         lane 19 mod 19 classes 0      live   2 ->    392  non-zero readings     0   => LOCK (live >= 100)
  chi(n): f^6(x^4)                         lane 23 mod 23 classes 0      live   1 ->    276  non-zero readings     0   => LOCK (live >= 100)
  chi(n): f^6(x^4)                         lane 31 mod 31 classes 0      live   1 ->    160  non-zero readings     0   => LOCK (live >= 100)
  chi_4(n): f^4(x) f^2(x^2) f^4(x^4)       lane 11 mod 11 classes 0      live   9 ->   2297  non-zero readings     0   => LOCK (live >= 100)
  chi_4(n): f^4(x) f^2(x^2) f^4(x^4)       lane 19 mod 19 classes 0      live   4 ->    837  non-zero readings     0   => LOCK (live >= 100)
  chi_4(n): f^4(x) f^2(x^2) f^4(x^4)       lane 23 mod 23 classes 0      live   2 ->    589  non-zero readings     0   => LOCK (live >= 100)
  chi_4(n): f^4(x) f^2(x^2) f^4(x^4)       lane 31 mod 31 classes 0      live   2 ->    342  non-zero readings     0   => LOCK (live >= 100)
D7 verdicts: {"LOCK (live >= 100)": 23, "DROPPED: a non-zero reading appears": 2}
```


Cell "ramB: D6 verdict under the section 6.3 definition, D7 verdicts and atlas comparison (2,000 vs 1,000,000 addresses) from the saved tables" (run_kecyzt53pay4464fdfz8vmncpg, succeeded), saved in ramB/D6_D7_verdicts_log.txt:

```
atlas file lock_atlas_ramanujan_sequences.csv: 443 rows; thin rows 25; of them among the nine products 25
D7 rows listed in D7_thin_rows_1e6.csv: 25; verdicts {'LOCK (live >= 100)': 23, 'DROPPED: a non-zero reading appears': 2}
   lock rows: 23; smallest live count at 1,000,000 addresses 146; non-zero readings in the classes over all lock rows: 0
   dropped: Psi_6(n): x f(x^4)^6, value lane 3, address mod 37 classes 5 31: live at 2,000 13 -> 5640 at 1,000,000; non-zero readings in the classes 1546; first at address address 2521 reads 2
   dropped: chi(n): f^6(x^4), value lane 3, address mod 37 classes 5 31: live at 2,000 13 -> 5640 at 1,000,000; non-zero readings in the classes 1546; first at address address 2521 reads 2
D7 verdict: PASS  (pass written before the run: each thin row becomes a lock or is dropped)
```


Counted by distinct row (Psi_6 and chi(n): f^6(x^4) are one series listed under two names): 19 distinct rows, 18 locks, 1 dropped (section 14).
Two printing slips of mine in the dropped rows: the line says "first at address address 2521 reads 2", a doubled word, and 2521 is the first non-zero reading
of class 5 only; the earliest over both classes is address 2029 (class 31, reads 1), see the why excerpt below. The verdict does not change; the printed lines and
the CSV keep 2521.

Why the rows of the nine products that went are window artifacts. The atlas of the nine products at 2,000 and at 1,000,000 addresses, the rows that went and
the rows that narrowed:

Cell "ramB: D6 verdict under the section 6.3 definition, D7 verdicts and atlas comparison (2,000 vs 1,000,000 addresses) from the saved tables" (run_kecyzt53pay4464fdfz8vmncpg, succeeded), saved in ramB/D6_D7_verdicts_log.txt:

```
atlas rows of the nine products at 2,000 addresses: 242; at 1,000,000: 230; kept as they were 221, narrowed 9, gone 12; rows at 1,000,000 that are not inside a 2,000-address row: 0
gone rows (product, value lane, address mod, classes | reading at 2,000 addresses | live addresses at 2,000):
   Psi_2(n)                           lane  3 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane  5 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane  7 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 11 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 13 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 17 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 19 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 23 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 29 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 31 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_2(n)                           lane 37 mod 37 classes [5, 31] | the integer itself is 0 there (support of the series) | 0
   Psi_6(n) = chi(n)                  lane  3 mod 37 classes [5, 31] | thin: under 15 addresses carry a non-zero integer | 13
narrowed rows (product, value lane, address mod, classes at 2,000 -> classes at 1,000,000):
   Psi_2(n)                           lane  2 mod 29 [2, 3, 8, 9, 10, 11, 12, 14, 15, 17, 18, 19, 21, 23, 26, 27] -> [[2, 3, 8, 10, 11, 12, 14, 15, 17, 18, 19, 21, 26, 27]]
   Psi_2(n)                           lane  2 mod 31 [3, 6, 8, 9, 11, 12, 13, 15, 17, 19, 21, 22, 23, 24, 26, 27, 29, 30] -> [[3, 6, 11, 12, 13, 15, 17, 21, 22, 23, 24, 26, 27, 29, 30]]
   Psi_2(n)                           lane  2 mod 37 [2, 3, 5, 6, 7, 8, 9, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 26, 29, 31, 32, 34, 35] -> [[2, 5, 6, 8, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 29, 31, 32, 35]]
   Psi_4(n)                           lane  2 mod 29 [2, 3, 8, 9, 10, 11, 12, 14, 15, 17, 18, 19, 21, 23, 26, 27] -> [[2, 3, 8, 10, 11, 12, 14, 15, 17, 18, 19, 21, 26, 27]]
   Psi_4(n)                           lane  2 mod 31 [3, 6, 8, 9, 11, 12, 13, 15, 17, 19, 21, 22, 23, 24, 26, 27, 29, 30] -> [[3, 6, 11, 12, 13, 15, 17, 21, 22, 23, 24, 26, 27, 29, 30]]
   Psi_4(n)                           lane  2 mod 37 [2, 3, 5, 6, 7, 8, 9, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 26, 29, 31, 32, 34, 35] -> [[2, 5, 6, 8, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 29, 31, 32, 35]]
   Psi_8(n)                           lane  2 mod 29 [2, 3, 8, 9, 10, 11, 12, 14, 15, 17, 18, 19, 21, 23, 26, 27] -> [[2, 3, 8, 10, 11, 12, 14, 15, 17, 18, 19, 21, 26, 27]]
   Psi_8(n)                           lane  2 mod 31 [3, 6, 8, 9, 11, 12, 13, 15, 17, 19, 21, 22, 23, 24, 26, 27, 29, 30] -> [[3, 6, 11, 12, 13, 15, 17, 21, 22, 23, 24, 26, 27, 29, 30]]
   Psi_8(n)                           lane  2 mod 37 [2, 3, 5, 6, 7, 8, 9, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 26, 29, 31, 32, 34, 35] -> [[2, 5, 6, 8, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 29, 31, 32, 35]]

done
```


Cell "ramB: list the atlas rows of the nine products that are gone or narrowed at 1,000,000 addresses (reads the old atlas CSV and my D7 CSV)" (run_an8p9f8v1je1qpjwk8ecawrgv3, succeeded), saved in ramB/earlier_cells_outputs.txt:

```
distinct (product, value lane, class modulus) rows of the nine products in the 2,000-address atlas: 242
in my 1,000,000-address file: 230
rows at 1,000,000 with no counterpart at 2,000: 0
gone (row at 2,000 addresses, none at 1,000,000): 12
[... 12 lines of the file omitted ...]
narrowed (class set differs): 9  all inside the old class set: True
   product 1 lane 2 mod 29: classes 16 -> 14
   product 1 lane 2 mod 31: classes 18 -> 15
   product 1 lane 2 mod 37: classes 23 -> 18
   product 2 lane 2 mod 29: classes 16 -> 14
   product 2 lane 2 mod 31: classes 18 -> 15
   product 2 lane 2 mod 37: classes 23 -> 18
   product 4 lane 2 mod 29: classes 16 -> 14
   product 4 lane 2 mod 31: classes 18 -> 15
   product 4 lane 2 mod 37: classes 23 -> 18
```


11 of the 12 gone rows are support rows of Psi_2 ("the integer itself is 0 there": classes 5 and 31 modulo 37, one row for each lane 3 to 37)
and 1 is the thin Psi_6 lane-3 row, the row that the D7 test dropped (section 14). The 9 narrowed rows are value lane 2 at the address moduli 29, 31 and 37, for Psi_2,
Psi_4 and Psi_8 (address mod 29: 16 classes to 14, address mod 31: 18 classes to 15, address mod 37: 23 classes to 18); each new class set lies inside the old one (section 14). Why they went:

Cell "ramB: D7 why the Psi_2 support rows and the thin Psi_6 lane-3 row went, second version with the first non-zero lane-3 reading of each class" (run_xk3r29aerfwmysztpqy1px4v2z, succeeded), saved in ramB/D7_why_log.txt:

```
ramB: D7 why the rows went (second version, adds the first non-zero lane-3 reading of each class separately): the 11 Psi_2 rows that said "the integer itself is 0 there" (classes 5 and 31 mod 37) and the thin Psi_6 lane-3 row (classes 5 and 31 mod 37), from the 1,000,000-address tray files of run_5wt0j514mv039963jm8a4c87j0
Psi_2: addresses below 2,000 in classes 5, 31 mod 37: 108; of them with n = 1 mod 12 (the only addresses where x f(x^12)^2 can be non-zero): 8; with a non-zero reading on some tray: 0
Psi_2: addresses below 1,000,000 with a non-zero reading on some tray and n != 1 mod 12: 0
Psi_2: first address in classes 5, 31 mod 37 with a non-zero reading on some tray: 2029 (= 1 + 12 x 169); trays that read non-zero there: [(3, 1), (5, 3), (7, 5), (11, 9), (13, 11), (17, 15), (19, 17), (34, 32), (57, 55), (115, 113), (203, 201), (341, 339), (481, 479), (30031, 30029)]
Psi_2: addresses below 1,000,000 in those classes with a non-zero reading on some tray: 1558
Psi_6, lane 3, classes 5, 31 mod 37: addresses below 2,000 in the classes 108; live there (another tray reads non-zero) 13; lane-3 readings non-zero below 2,000 0
Psi_6, lane 3, class 5 mod 37: first non-zero reading at address 2521, reads 2; non-zero readings below 1,000,000 in this class 777
Psi_6, lane 3, class 31 mod 37: first non-zero reading at address 2029, reads 1; non-zero readings below 1,000,000 in this class 769
Psi_6, lane 3: first non-zero reading in the two classes together at address 2029, reads 1; non-zero readings below 1,000,000 in the classes 1546 of 54054 addresses; live in the classes below 1,000,000 5640
```


So the 2,000-address window held 8 addresses of the two classes where Psi_2 can be non-zero at all (n = 1 mod 12), all 8 carry the integer 0, and the first address of
the classes that carries a non-zero integer, 2029 = 1 + 12 x 169 (a prime, section 14), lies outside the window; every tray that reads non-zero there reads its modulus
minus 2, as the integer -2 does (section 6.8 of the earlier report: Psi_2(p) = 2 or -2 at the primes 1 mod 12). The thin Psi_6 lane-3 row had 13 live addresses in a window
that held 108 addresses of its classes; its first non-zero lane-3 reading is the same address 2029. Both are artifacts of the window, found by the wider run, and not rows of the
series.

Reading. MEASURED; the same axes and comparator as D6 (nine products, 1,000,000 addresses; the atlas rows use the value lanes 2 to 37). Status: D7 PASS. The 23 lock rows are
single-lane isolations of the kind that M1 of the evidence folder describes, on series that M1 does not touch (section 7).

## 5. D8: the 266,666 integers past the first lift, read at the next lifts

Pass line (the gate), written before the run: 0 reads differing from the judge; the judge is the exact-integer comparator and stays outside the tray path. Compute rule
of the brief: a job that needs more than about 25 minutes on one core is not run; a slice is timed and the estimate written.

**Which lifts.** Lift 1 is in the harness (P_1 = 901,830,930, 30 bits). The integers past it are read at lift 2, then 3, 4, ... in turn, each lift's trays being P_t, P_t + 1,
P_t - 1 on their own moduli. The interval each lift holds and the sizes (exact integers):

Cell "ramB: D8 facts: star tower P_t, interval each lift holds, per-lift totals and per-test seconds of the main run" (run_zb4bp5xd29n15ynk8adh28vavk, succeeded), saved in ramB/D8_lifts_facts_log.txt:

```
ramB: D8 facts: the star tower P_0 = 30030, P_t = P_(t-1) (P_(t-1) + 1) and the interval each lift holds (the contract's _inside: -P//2 < x//P < P//2), exact integers; and the per-test seconds of the main run (run_8p3cp9wk00sn1szf6ks1qhedqt, file D8_reads_by_test.csv)
lift 0: P_0 = 30030; 15 bits; holds x from -450870420 to 450900449
lift 1: P_1 = 901830930; 30 bits; holds x from -406649512250501520 to 406649513152332449
lift 2: P_2 = 813299027206495830; 60 bits; holds x with up to 36 digits (about P_2^2 / 2)
lift 3: P_3 has 36 digits; 119 bits; holds x with up to 72 digits (about P_3^2 / 2)
lift 4: P_4 has 72 digits; 238 bits; holds x with up to 143 digits (about P_4^2 / 2)
lift 5: P_5 has 144 digits; 476 bits; holds x with up to 287 digits (about P_5^2 / 2)
lift 6: P_6 has 287 digits; 952 bits; holds x with up to 573 digits (about P_6^2 / 2)
largest integer read in D8 has 107 digits (D8_step1_log.txt); lift 3 holds up to 72 digits, lift 4 up to 143 digits, lift 5 up to 287 digits
tests by highest lift read: lift 2: 71 tests, 112706 integers, 66 s; lift 3: 71 tests, 134072 integers, 37 s; lift 4: 10 tests, 19888 integers, 34 s
sum of the per-test seconds of the main run: 138 s over 152 tests; errors recorded: 0; tests with pending > 0: 0; tests with differ > 0: 0; tests with wrong_lift > 0: 0
   slowest: R29-0003                           past  1930 highest lift 4 14.8 s
   slowest: R26-0012 (8)                       past   187 highest lift 2 7.8 s
   slowest: R18-0299 [f_18], R18-0298 (147), R past  1581 highest lift 2 7.7 s
   slowest: R26-0010 (6)                       past   187 highest lift 2 6.9 s
   slowest: R18-0299 [f_22] as the web copy pr past  1972 highest lift 2 6.6 s
integers read, all tests: 266666; past (judge) 266666; by lift 2 / 3 / 4 / 5+: 143664 / 110359 / 12643 / 0
```


**The exact admission test.** For the reading of one test series at one address, `State(cfg, lanes, g, sis, adj, low, source, event, star).admit()` of the repository's
`AGENTS.md`, where the star is the three trays of lift t read at that address. `admit()` refuses at O8 (every reading of the state has the same source and event: source = the
test's ledger id, event = the address), at T05 (the primary lanes agree with the shell reading; every sister is in lock modulo gcd(M, A) with the shell and pairwise; a lifted shell is
locked to (M, M + 1)) and at T03f (the defect D_a = 0 for the sisters, the extension lanes, the witness P - 1 and the extra star readings, for the kappa of the star pair). A T03f refusal
sends the reading to the next lift; a refusal at any other gate is raised (none occurred; the ladder code is `ramB_d8.py`, function `read_at`). When `admit()` passes, the integer is
`State.boundary_X()` = G.val + G.mod x K_signed(), with K_signed the signed class of (G - A) mod A.mod over the star pair, derived at that read and stored nowhere. The lift that holds an
integer x is the contract's own interval test, the least t with -P_t // 2 < x // P_t < P_t // 2 (the loop in `State.ingest`). The judge (the exact integers of the same test, by packed
big-integer multiplication, outside the tray path) decides which addresses are tried past lift 1 and how far the ladder goes for a test; the trays do the reading, lift by lift. Above
lift 1 the harness tray class (int64) is replaced by Python-int object arrays (`ramB_bigtray.py`): a product of two series on a tray is one Kronecker-packed multiplication of
residues, each slot reduced on that tray's own modulus; the inverse is Newton's, not Fermat's; the harness files are unmodified.

**Judge pass (step 1)**: the judge's integers per test against the earlier run's counts, and the lift that holds them (the second step-1 cell; the first step-1 cell, section 9, found 101
of the 152 tests):

Cell "ramB: D8 step 1 again with every registered paper (core and wide registries included): judge integers of the 152 tests, lift each needs, checked against the earlier run's counts; contract controls …" (run_mwyf4nz9qz3n5xh0tpd2nty6e3, succeeded), saved in ramB/D8_step1_log.txt:

```
contract file /home/claude/skyelabz210/theory-of-the-one/AGENTS.md  sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
namespaces built 20.3 s
registered core.p30       + 70 tests  0.0 s
registered core.p25       + 24 tests  0.0 s
registered core.p28       + 17 tests  0.0 s
registered core.p29       +  5 tests  0.0 s
registered core.p26       + 26 tests  0.0 s
registered wide.p18       + 27 tests  0.0 s
registered wide.p21       +  6 tests  0.0 s
registered run_part1      + 76 tests  1.7 s
registered run_part2_E    + 57 tests  3.2 s
registered run_part2_psi  +  6 tests  0.1 s
registered run_paper21    + 16 tests  9.1 s
tests with integers past the first lift in the earlier run: 152, integers 266666
of those, found among the 330 captured tests: 146; not found: 6
   NOT FOUND: R18-0299 [f_18], R18-0298 (147), R18-0282 (136), R18-0296 (1 | 1385 f_18(q) = 24416 f^6(q^2) f^12(-q) + -256 f^30(q^2) f^-12(-q), with f_18 = s
   NOT FOUND: R18-0299 [f_20], R18-0298 (147), R18-0282 (136), R18-0296 (1 | 31 f_20(q) = 616 f^4(q^2) f^16(-q) + -128 f^28(q^2) f^-8(-q), with f_20 = sum (r
   NOT FOUND: R18-0299 [f_22] as the web copy prints it | 50521 f_22(q) = 1103272 f^2(q^2) f^20(-q) + -821888 f^26(q^2) f^-4(-q), with f_2
   NOT FOUND: R18-0299 [f_24], R18-0298 (147), R18-0282 (136), R18-0296 (1 | 691 f_24(q) = 16576 f^0(q^2) f^24(-q) + -32768 f^24(q^2) f^0(-q), with f_24 = su
   NOT FOUND: R18-0281 (135) [s = 10] | (2^10 - 1) B_10 delta_20(n) = 10 (sigma_9(n) - 2^10 sigma_9(n/4))
   NOT FOUND: R18-0299 [f_22] with 1109416 and -944768, R18-0298 (147), R1 | 50521 f_22(q) = 1109416 f^20(-q) f^2(q^2) - 944768 f^26(q^2)/f^4(-q)   [the pair
judge pass over 146 tests: 120.7 s; tests whose rung counts differ from the earlier run's read counts: 0
integers past the first lift by the lift that holds them: {2: 133042, 3: 110359, 4: 12643} ; total 256044
largest number of digits among them: 107
tests by their highest lift: {2: 65, 3: 71, 4: 10}
   most digits: 107  highest lift 4  past 1997  R30-0079 | 7709321041217 + 32640 Phi_{0,31} = 764412173217 Q^8 + 532390
   most digits: 107  highest lift 4  past 1997  R18-0055 line 16 | 7709321041217 + 32640 Phi(0,31) = 764412173217 Q^8 R^0 + 532
   most digits: 106  highest lift 4  past 1930  R29-0003 | H(x){G(x)}^11 - x^2 G(x){H(x)}^11 = 1 + 11x {G(x)H(x)}^6
   most digits: 101  highest lift 4  past 1997  R18-0055 line 15 | 1723168255201 - 171864 Phi(0,29) = 815806500201 Q^6 R^1 + 88
   most digits:  93  highest lift 4  past 1996  R18-0055 line 14 | 3392780147 + 6960 Phi(0,27) = 489693897 Q^7 R^0 + 2507636250
   most digits:  84  highest lift 4  past 1995  R18-0055 line 13 | 657931 - 24 Phi(0,25) = 392931 Q^5 R^1 + 265000 Q^2 R^3
```


The judge's histogram per test (146 tests; the code calls the lifts "rung") is `D8_rung_histogram.csv`: integers, zero, rung0, rung1, past, max_digits, max_rung, by_rung, the earlier run's counts,
agreement, judge seconds. The six tests without a judge entry here are the squares tables; the main run computed their judges (section 2 excerpt).

**Timed slice before the main run** (8 tests; `big` is the time at that lift, which includes the build of the lift's namespace when the lift is first used, `ramB_d8.py` function
`run_test_ladder`; `refused` counts the readings sent on to the next lift):

Cell "ramB: D8 step 2, timed slice: eight of the 152 tests read at lifts 2, 3, 4 on trays that run on their own moduli; contract controls first" (run_b8r6jbmcdggerm97rs1d2qr9wa, succeeded), saved in ramB/D8_slice_log.txt:

```
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
captured 347 tests (68.1 s)
R21-0205 (15.4)            past   44 (judge: highest lift 2)  read   44  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 0.8 s, big {2: 4.41} s, total 5.2 s | refused {}
R28-0007                   past  158 (judge: highest lift 2)  read  158  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 0.6 s, big {2: 0.0} s, total 0.6 s | refused {}
R18-0202                   past  158 (judge: highest lift 2)  read  158  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 0.4 s, big {2: 0.24} s, total 0.6 s | refused {}
R25-0038                   past  233 (judge: highest lift 3)  read  233  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 2.0 s, big {2: 1.01, 3: 12.47} s, total 15.5 s | refused {2: 105}
R25-0036 (18)              past  234 (judge: highest lift 3)  read  234  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 2.6 s, big {2: 1.12, 3: 2.64} s, total 6.4 s | refused {2: 106}
R25-0037                   past  328 (judge: highest lift 3)  read  328  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 1.0 s, big {2: 0.81, 3: 1.65} s, total 3.5 s | refused {2: 148}
R30-0079                   past 1997 (judge: highest lift 4)  read 1997  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 1.2 s, big {2: 0.66, 3: 2.03, 4: 30.2} s, total 34.8 s | refused {2: 1989, 3: 1856}
R29-0003                   past 1930 (judge: highest lift 4)  read 1930  pending 0  differ-from-judge 0  lift != contract interval test: 0 | small 3.9 s, big {2: 2.37, 3: 6.28, 4: 18.22} s, total 31.3 s | refused {2: 1748, 3: 1056}
slice: reads by lift {2: 986, 3: 1184, 4: 2912}, differ 0; namespaces built for lifts [2, 3, 4]; total 166.6 s
```


The slice read 5082 integers of 8 tests in 166.6 s (last line; section 14); the main run reuses each lift's namespace across the tests. My estimate before the main run was
written in my notes as about 20 minutes, below the 25-minute line; it is my arithmetic and not the output of a cell, so it carries no weight here (section 11); the run took 272.2 s.

**Main run** (the first submission, which stopped on a missing harness key, is in section 9). The setup lines are in section 2. The first tests, the first tests that need lift 3, the ten tests
that reach lift 4, and the totals:

Cell "ramB: D8 main run, the 152 tests (266,666 integers past the first lift) read at lifts 2, 3, 4 by the contract on trays that run on their own moduli; contract controls first; stops launching tests …" (run_8p3cp9wk00sn1szf6ks1qhedqt, succeeded), saved in ramB/D8_main_log.txt:

```
  0 R21-0205 (15.4)            past   44 read   44 (lift2   44 lift3    0 lift4    0) pending 0 differ 0 wrong-lift 0  2.2 s
  1 R28-0007                   past  158 read  158 (lift2  158 lift3    0 lift4    0) pending 0 differ 0 wrong-lift 0  0.2 s
  2 R18-0202                   past  158 read  158 (lift2  158 lift3    0 lift4    0) pending 0 differ 0 wrong-lift 0  0.2 s
  3 R26-0010 (6)               past  187 read  187 (lift2  187 lift3    0 lift4    0) pending 0 differ 0 wrong-lift 0  6.9 s
```


Cell "ramB: D8 main run, the 152 tests (266,666 integers past the first lift) read at lifts 2, 3, 4 by the contract on trays that run on their own moduli; contract controls first; stops launching tests …" (run_8p3cp9wk00sn1szf6ks1qhedqt, succeeded), saved in ramB/D8_main_log.txt:

```
 71 R25-0038                   past  233 read  233 (lift2  128 lift3  105 lift4    0) pending 0 differ 0 wrong-lift 0  4.6 s
 72 R25-0036 (18)              past  234 read  234 (lift2  128 lift3  106 lift4    0) pending 0 differ 0 wrong-lift 0  1.6 s
 73 R25-0037                   past  328 read  328 (lift2  180 lift3  148 lift4    0) pending 0 differ 0 wrong-lift 0  0.9 s
 74 R25-0035 (17)              past  329 read  329 (lift2  180 lift3  149 lift4    0) pending 0 differ 0 wrong-lift 0  0.9 s
 75 R25-0021                   past 1577 read 1577 (lift2 1093 lift3  484 lift4    0) pending 0 differ 0 wrong-lift 0  1.3 s
```


Cell "ramB: D8 main run, the 152 tests (266,666 integers past the first lift) read at lifts 2, 3, 4 by the contract on trays that run on their own moduli; contract controls first; stops launching tests …" (run_8p3cp9wk00sn1szf6ks1qhedqt, succeeded), saved in ramB/D8_main_log.txt:

```
142 R29-0003                   past 1930 read 1930 (lift2  182 lift3  692 lift4 1056) pending 0 differ 0 wrong-lift 0  14.8 s
143 R18-0074 (34) [m = 3, n =  past 1993 read 1993 (lift2   32 lift3 1152 lift4  809) pending 0 differ 0 wrong-lift 0  4.2 s
144 R18-0074 (34) [m = 3, n =  past 1993 read 1993 (lift2   32 lift3 1152 lift4  809) pending 0 differ 0 wrong-lift 0  0.6 s
145 R18-0055 line 11           past 1994 read 1994 (lift2   31 lift3 1811 lift4  152) pending 0 differ 0 wrong-lift 0  1.6 s
146 R18-0055 line 13           past 1995 read 1995 (lift2   19 lift3  605 lift4 1371) pending 0 differ 0 wrong-lift 0  0.2 s
147 R18-0055 line 12           past 1996 read 1996 (lift2   17 lift3  737 lift4 1242) pending 0 differ 0 wrong-lift 0  2.4 s
148 R18-0055 line 14           past 1996 read 1996 (lift2   11 lift3  302 lift4 1683) pending 0 differ 0 wrong-lift 0  2.9 s
149 R30-0079                   past 1997 read 1997 (lift2    8 lift3  133 lift4 1856) pending 0 differ 0 wrong-lift 0  3.6 s
150 R18-0055 line 15           past 1997 read 1997 (lift2    9 lift3  179 lift4 1809) pending 0 differ 0 wrong-lift 0  2.3 s
151 R18-0055 line 16           past 1997 read 1997 (lift2    8 lift3  133 lift4 1856) pending 0 differ 0 wrong-lift 0  2.3 s
```


Cell "ramB: D8 main run, the 152 tests (266,666 integers past the first lift) read at lifts 2, 3, 4 by the contract on trays that run on their own moduli; contract controls first; stops launching tests …" (run_8p3cp9wk00sn1szf6ks1qhedqt, succeeded), saved in ramB/D8_main_log.txt:

```
D8 totals: tests run 152 of 152 (not run for time: 0; not registered by my copy: 0); tests fully read 152; integers read 266666 of 266666 (earlier run's past_rung1 over the 152 tests: 266666); by lift {2: 143664, 3: 110359, 4: 12643}; reads that differ from the judge 0; reads whose lift differs from the contract's interval test 0
tests with an error: 0 []
tests not run: []
total 272.2 s
```


The six tests of the squares tables (R18-0299 f_18, f_20, f_22 in two variants, f_24, and R18-0281 s = 10) hold 10622 of the 266,666 integers, and all 6 read at lift 2
(section 14). The two f_22 variants are one series on the left side (1,972 integers past the first lift each; the judge's count for that series is 1,972, in the setup excerpt of
section 2); my copy of the harness registers only one test with that left side, the s = 11 test, and I read its left side for both keys (section 9, choice 8 of section 10). Per-test
results are in `D8_reads_by_test.csv` (152 rows: integers past the first lift, read, reads at lifts 2, 3, 4, 5 and above, differ, wrong-lift, pending, seconds, error).

**Cross-check against the evidence folder's `rung_for` and the contract's own rung-binding loop.** The evidence run (`scripts/lanewise_native.py`) picks the star rung of a series from
a declared public bound with `rung_for(bound)`; the contract's `State.ingest` binds the rung by a loop on the integer itself; my ladder climbs from a T03f refusal. The three name the
same lift, test by test and integer by integer:

Cell "ramB: D8 cross-check of the lifts against the evidence folder's rung_for and the contract's rung-binding loop, test by test and integer by integer" (run_9sxa43wkwd7ye8yvk98dw0v9dw, succeeded), saved in ramB/D8_rung_for_crosscheck_log.txt:

```
ramB: D8 cross-check: the evidence folder's rung_for and the contract's own rung-binding loop against the lifts of the D8 main run (run_8p3cp9wk00sn1szf6ks1qhedqt), test by test and integer by integer
rung_for as written in evidence/current/ramanujan-collected-papers-2026-12-26/scripts/lanewise_native.py:
def rung_for(bound):
    """Declared public bound |X| <= bound: the tower rung P whose star pair (P, P+1) holds it (StarLift order)."""
    P = M
    while not (bound // P < P // 2): P *= P + 1
    return P
the contract's own text (AGENTS.md):
def _inside(k, P):
    """True while a winding k over shell P is read exactly by the star pair (P, P + 1), either sign."""
    return -P // 2 < k < P // 2
        P = M
        while not _inside(x // P, P):                        # bind the rung that holds x
            P *= P + 1
judge integers past the first lift (pickle written by the D8 step-1 pass): dict with 146 entries
   first entry: key ('R28-0007', 'sum tau(n) x^n = x {(1-x)(1-x^2)...}^24   [tau by its recurrence (99) of pap; value dict of length 158
D8_reads_by_test.csv: 152 tests; integers read 266666; read by lift 2 / 3 / 4 / 5+: 143664 / 110359 / 12643 / 0
integers checked one by one: 256044; lift by the contract's own loop {2: 133042, 3: 110359, 4: 12643}; integers where rung_for(|x|) names another lift than the contract's loop: 0
tests: 146; tests where rung_for(largest |x| of the test) differs from the highest lift by the contract's loop on the same integers: 0
tests of the main run matched to a judge entry by (ledger ids, number of integers past the first lift, highest lift): 146 of 152 rows of the main run; judge entries 146
rows of the main run without a judge entry in the pickle: 6
   R18-0281 (135) [s = 10]                          past 1929 highest lift read 2  x1
   R18-0299 [f_18], R18-0298 (147), R18-0282 (136), past 1581 highest lift read 2  x1
   R18-0299 [f_20], R18-0298 (147), R18-0282 (136), past 1244 highest lift read 2  x1
   R18-0299 [f_22] as the web copy prints it        past 1972 highest lift read 2  x1
   R18-0299 [f_22] with 1109416 and -944768, R18-02 past 1972 highest lift read 2  x1
   R18-0299 [f_24], R18-0298 (147), R18-0282 (136), past 1924 highest lift read 2  x1
judge entries whose (ids, count, highest lift by rung_for) is not in the main run rows: 0
tests by highest lift named by rung_for(largest |x|): {2: 65, 3: 71, 4: 10}
   largest: R30-0079 107 digits, rung_for names lift 4; its P_4 has 72 digits
   largest: R18-0055 line 16 107 digits, rung_for names lift 4; its P_4 has 72 digits
   largest: R29-0003 106 digits, rung_for names lift 4; its P_4 has 72 digits
total 0 s
```


The route by a declared bound needs no refusals; the route by T03f refusal needs no declared bound and reads the lift from the star itself. The climb through lifts 2 and 3 of the heaviest
test of the slice (R30-0079, 107 digits) cost 0.66 s + 2.03 s of its 34.8 s; the rest is lift 4's namespace, built once per run (slice excerpt above).

Reading. MEASURED. Axis: 152 tests of papers 18, 21, 25, 26, 28, 29, 30 (the tests of the earlier run that have integers past the first lift; section 14), 266,666 integers, the largest of 107
digits; lifts 2, 3, 4 (none needed lift 5 or above; lift 4 holds up to 143 digits and lift 5 up to 287). Comparator: the exact integers of the same series from the judge, outside the
tray path; every read passed `State.admit()` at its lift. The tower is open-ended by the contract (P_t raises itself before X can pass it); these integers needed three lifts.
Status: D8 PASS; the gate holds (0 reads differ from the judge).

## 6. D14: the 42 squares (s = 21), five products

Pre-registration (the friction-table row of section 1): with E_21 = 370371188237525 on the left, the last coefficient is 1048576. Pass line: equal, and the line holds on every tray;
a coefficient past the first lift is read at the next lift.

Test. The judge (exact integers, outside the tray path) takes the five terms off the left side and returns the five raw coefficients; the trays run the multiply-add
k_n = V(n) - (sum over i < n of m_ni k_i), where V is the left side and m_ni is the value of product i at address n (the multipliers printed in the excerpts), on the 20 trays of the
harness and, for a coefficient past the first lift, on the three trays of lift 2 (P_2, P_2 + 1, P_2 - 1, 60 bits); every coefficient is read by the contract at the boundary. The judge cell:

Cell "ramB: D14 judge look at 42 squares (s = 21): exact line, pre-registered values, rung needed per coefficient; contract controls first" (run_vcjn2zcp61ee48njtfc488ckct, succeeded), saved in ramB/earlier_cells_outputs.txt:

```
harness files loaded (my copies, unmodified): 0.3 s
contract file /home/claude/skyelabz210/theory-of-the-one/AGENTS.md
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
E_21 (= |E_20|, the secant number) = 370371188237525 ; pre-registered 370371188237525 -> True
s = 21 : 2s = 42 squares; products n = 1..5; c_delta = 370371188237525/1
exponents (b, a) of f^b(-q) f^a(q^2): [(60, -18), (36, 6), (12, 30), (-12, 54), (-36, 78)]
judge: after taking off the five terms, non-zero coefficients left of 2000 addresses: 0
raw coefficients (X_n of 2 num f_42): [31111179807757792, -591116814221942528, 1520351912109842432, -48828125000040448, 2097152]
gcd with 2 num: 2 -> left 370371188237525  coefficients [15555589903878896, -295558407110971264, 760175956054921216, -24414062500020224, 1048576]
pre-registered: left E_21 = 370371188237525 : True ; last coefficient 1048576 : True (last = 1048576)
rung that holds each raw coefficient (0 = shell 30030, 1 = first lift, ...): [1, 2, 2, 1, 0] ; digits: [17, 18, 19, 17, 7]
the n-th product starts at address n with reading 1:  True
multipliers m_ni (value of product i at address n): [[60], [1728, 36], [31760, 588, 12], [417714, 5664, 24, -12]]
line: 370371188237525 f_42(q) = 15555589903878896 f^60(-q) f^-18(q^2) + -295558407110971264 f^36(-q) f^6(q^2) + 760175956054921216 f^12(-q) f^30(q^2) + -24414062500020224 f^-12(-q) f^54(q^2) + 1048576 f^-36(-q) f^78(q^2)
total 466.2 s
```


The tray cell, as printed (setup with each sister, then the node):

Cell "ramB: D14 42 squares (s = 21) by the multiply-add on the trays, contract controls first, coefficients read at the boundary, next lift for the two past the first lift" (run_a4krq72m8cdhrsp74r9fsgvtk6, succeeded), saved in ramB/D14_run_log.txt:

```
contract file /home/claude/skyelabz210/theory-of-the-one/AGENTS.md  sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea
contract controls (mandatory, before any data): {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
E_21 = 370371188237525
setup:
  primary S6 = (2, 3, 5, 7, 11, 13), M = 30030, unbroken; extension lanes (declared, d = gcd(M, A) = 1) (17, 19); star pair 30031 and its other orientation 30029
  sister 34: d = gcd(M, A) = 2, guards lane 2, carries the outside lane 17
  sister 57: d = gcd(M, A) = 3, guards lane 3, carries the outside lane 19
  sister 115: d = gcd(M, A) = 5, guards lane 5, carries the outside lane 23
  sister 203: d = gcd(M, A) = 7, guards lane 7, carries the outside lane 29
  sister 341: d = gcd(M, A) = 11, guards lane 11, carries the outside lane 31
  sister 481: d = gcd(M, A) = 13, guards lane 13, carries the outside lane 37
  coverage of the six lanes by the six sisters: [2, 3, 5, 7, 11, 13]
  starting offset: address 0 of each series (constant term); the n-th product starts at address n with reading 1 (checked on every tray below); source: R18-0297 (146), R18-0298 (147) of paper 18, continued to s = 21
  declared dependent registers: the outside primes 17, 19 (extension trays), 23, 29, 31, 37 (carried by sisters 115, 203, 341, 481); the lifted trays P_1 = 901830930 with P_1 + 1, P_1 - 1 and, where a coefficient needs it, P_2 = P_1 (P_1 + 1) with P_2 + 1, P_2 - 1; each runs on its own modulus
node D14: s = 21, 2s = 42 squares, 5 products, E_21 = 370371188237525; N = 2000 addresses; trays of the shell run: 20
  small-tray namespace built (7.0 s)
  multiply-add on the 20 trays of the harness done (42.4 s): non-zero residues of V - sum k_n P_n over 20 trays x 2000 addresses: 0; every product starts with reading 1 at its own address on every tray: True
  coefficients read by the contract at the shell / first lift: lift per coefficient (None = past the first lift) [1, None, None, 1, 0]
  coefficients past the first lift: addresses [2, 3]
  next lift t = 2: P_2 = 813299027206495830  (= P_1 (P_1 + 1));  trays P_2, P_2 + 1, P_2 - 1 run the same map on their own moduli (60 bits)
    rung 2 chain: 22.1 s; non-zero residues of V - sum k_n P_n over 3 trays x 2000 addresses: 0; products start with reading 1: True
  lifts that read the five coefficients: [1, 2, 2, 1, 0]
  reads that differ from the judge's integers: 0 []
  rung the contract's interval test gives for each judge integer: [1, 2, 2, 1, 0]  (equal to the lift that read it: True)
  line: 370371188237525 f_42(q) = 15555589903878896 f^60(-q) f^-18(q^2) + -295558407110971264 f^36(-q) f^6(q^2) + 760175956054921216 f^12(-q) f^30(q^2) + -24414062500020224 f^-12(-q) f^54(q^2) + 1048576 f^-36(-q) f^78(q^2)
  pre-registered: E_21 on the left: True; last coefficient 1048576: True (last = 1048576)
  the line holds on every tray: 20 trays of the shell run + 3 trays above the first lift, 2000 addresses each; non-zero residues in all: 0
  lane criterion on the multiply-add: 800000 shifted cases on 20 trays, 800000 agree with d = 0 mod b / gcd(m, b), the coefficient stayed right in 121227
  multipliers m_ni used: [[60], [1728, 36], [31760, 588, 12], [417714, 5664, 24, -12]]
node D14 total 64.5 s
K reads: 5 coefficient reads + 10 multiplier reads by State.admit() and State.boundary_X() (shell, then first lift); 2 coefficient reads at the next lift; K derived at each read, none stored or carried; transductions: none
```


The five coefficients as read (`D14_squares_s21_line.csv`; the judge's integer sits beside each read):

ramB/D14_squares_s21_line.csv:

```
n,b_of_f^b(-q),a_of_f^a(q^2),raw_coefficient_read_by_contract,lift_that_read_it,judge_integer,reduced_coefficient,read_equals_judge
1,60,-18,31111179807757792,1,31111179807757792,15555589903878896,True
2,36,6,-591116814221942528,2,-591116814221942528,-295558407110971264,True
3,12,30,1520351912109842432,2,1520351912109842432,760175956054921216,True
4,-12,54,-48828125000040448,1,-48828125000040448,-24414062500020224,True
5,-36,78,2097152,0,2097152,1048576,True
```


Result: equal. The pre-registered left side and last coefficient both hold ("E_21 on the left: True; last coefficient 1048576: True"); there is no first difference. The line holds on 23 trays
(the 20 of the shell run and the 3 above the first lift) at 2,000 addresses each, 0 non-zero residues. The raw coefficients have 17, 18, 19, 17 and 7 digits (judge cell). Lift 1 holds the
integers from -406649512250501520 to 406649513152332449 (section 5); the coefficients at addresses 2 and 3, -591116814221942528 and 1520351912109842432, are outside it, were not admitted at lift 1
(None in the printed list) and were read at lift 2; the lifts that read the five coefficients are [1, 2, 2, 1, 0] and equal the lifts that the contract's interval test names for the judge's integers.

Why equal, part 1 (ARITHMETIC, orders computed by the formula for eta quotients, field knowledge, mine). The five products are the eta quotients eta(t)^(-b) eta(2t)^(3b + a) eta(4t)^(-b) of weight
21; at the cusps infinity, 0 and 1/2 their orders are (n, n, 21/2 - 2n) for n = 1 to 5, each total 21/2 = s/2. The orders 1, 2, 3, 4, 5 at infinity make the five products linearly independent (a triangular
system), and the last product (n = 5) is the only one of order 1/2 at the cusp 1/2. As printed (the same excerpt holds part 2 and the factorizations of the coefficients):

Cell "ramB: D14 42 squares (s = 21) by the multiply-add on the trays, contract controls first, coefficients read at the boundary, next lift for the two past the first lift" (run_a4krq72m8cdhrsp74r9fsgvtk6, succeeded), saved in ramB/D14_run_log.txt:

```
why, part 1 (ARITHMETIC): the five products are eta quotients eta(t)^(-b) eta(2t)^(3b+a) eta(4t)^(-b) of weight s = 21; order at the cusps infinity, 0, 1/2 (sum = s/2 = 21/2):
   n = 1  f^60(-q) f^-18(q^2): order at infinity 1, at 0 1, at 1/2 17/2, total 21/2
   n = 2  f^36(-q) f^6(q^2): order at infinity 2, at 0 2, at 1/2 13/2, total 21/2
   n = 3  f^12(-q) f^30(q^2): order at infinity 3, at 0 3, at 1/2 9/2, total 21/2
   n = 4  f^-12(-q) f^54(q^2): order at infinity 4, at 0 4, at 1/2 5/2, total 21/2
   n = 5  f^-36(-q) f^78(q^2): order at infinity 5, at 0 5, at 1/2 1/2, total 21/2
   dimension of the cusp forms of weight 21 on Gamma_0(4) with this character is (s-1)/4 = 5 = the number of products; orders at infinity 1..5 make the system triangular

why, part 2 (OBSERVED on four lines): last coefficient and second-last coefficient of the lines s = 4n + 1, n = 2..5 (s = 9, 13, 17 from the earlier run's table tray_test_results.csv, s = 21 from this run)
   s =  9 (n = 2): left 1385; last coefficient -256 = -(-16)^2 : True; second-last 24416 ; (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True
   s = 13 (n = 3): left 2702765; last coefficient 4096 = -(-16)^3 : True; second-last -244140672 ; (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True
   s = 17 (n = 4): left 19391512145; last coefficient -65536 = -(-16)^4 : True; second-last 2441406251008 ; (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True
   s = 21 (n = 5): left 370371188237525; last coefficient 1048576 = -(-16)^5 : True; second-last -24414062500020224 ; (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True

factors of the five coefficients and the left side of the s = 21 line (sympy factorint, trial division to 10^6 then the library's own method):
   left  370371188237525 = 5^2 * 41737 * 354957173
   K_1   15555589903878896 = 2^4 * 972224368992431
   K_2   -295558407110971264 = 2^7 * 13 * 23^2 * 101 * 3324397519  (times -1)
   K_3   760175956054921216 = 2^12 * 3229 * 57475947049
   K_4   -24414062500020224 = 2^15 * 37307 * 19970999  (times -1)
   K_5   1048576 = 2^20
```


Correction of my own sentence in that excerpt. The line "dimension of the cusp forms of weight 21 on Gamma_0(4) with this character is (s-1)/4 = 5 = the number of products" is wrong as
worded: the cusp space has dimension 9, by two counts (field knowledge, mine; integer arithmetic only); 5 is the number of products, and why E_21 f_42 lies in their span is not decided by a
dimension count of that space. HYPOTHESIS_ACTIVE: the five products span the part of the cusp space with equal orders at infinity and at 0, of dimension (s - 1)/4, and f_(2s) lies in it (node D14c,
section 12). What the run establishes (MEASURED): the line holds on 23 trays at 2,000 addresses each with five free coefficients, and its five coefficients equal the judge's.

Cell "ramB: D14 correction of the dimension sentence: dimension of the odd-weight cusp forms on Gamma_0(4) with the character of -4, two counts" (run_xrfgjse48v0ebbsphxyrpzs401, succeeded), saved in ramB/D14_dimension_correction_log.txt:

```
ramB: D14 correction of one sentence of D14_run_log.txt (line "dimension of the cusp forms of weight 21 on Gamma_0(4) with this character is (s-1)/4 = 5"): two counts of the dimension of the cusp forms of odd weight s on Gamma_0(4) with the character of -4 (field knowledge, mine; integer arithmetic only)
s =  5: forms 3; cusp forms by route 1: 1; by route 2: 1; number of products n = (s - 1)/4 = 1; (s - 3)/2 = 1; forms of the cusp space not accounted for by the n products: 0
s =  9: forms 5; cusp forms by route 1: 3; by route 2: 3; number of products n = (s - 1)/4 = 2; (s - 3)/2 = 3; forms of the cusp space not accounted for by the n products: 1
s = 13: forms 7; cusp forms by route 1: 5; by route 2: 5; number of products n = (s - 1)/4 = 3; (s - 3)/2 = 5; forms of the cusp space not accounted for by the n products: 2
s = 17: forms 9; cusp forms by route 1: 7; by route 2: 7; number of products n = (s - 1)/4 = 4; (s - 3)/2 = 7; forms of the cusp space not accounted for by the n products: 3
s = 21: forms 11; cusp forms by route 1: 9; by route 2: 9; number of products n = (s - 1)/4 = 5; (s - 3)/2 = 9; forms of the cusp space not accounted for by the n products: 4
so the sentence of the D14 log is wrong as worded: the cusp space of weight 21 has dimension 9; the number 5 is the number of products, and why E_21 f_42 lies in their span is not decided by a dimension count of this space
```


Why equal, part 2 (OBSERVED on four lines, the forms fitted after the fact): the last coefficient of the lines s = 4n + 1, n = 2 to 5, is -(-16)^n = +/- 2^(s-1), and the second-last is
(-1)^n 2^(s-13) (5^(s-1) + 4s - 5) (part 2 lines of the excerpt above, and the post hoc check below). The 2-adic valuations of the five coefficients at s = 21 are 4, 7, 12, 15, 20, which fits "4n for odd n,
4n - 1 for even n" on that line; the same rule fails on the line s = 9, whose last coefficient -256 has valuation 8 where the rule says 7, so it is REJECTED_BY_GATE as a general rule and stays an
observation on one line. The prediction for s = 25 (n = 6, 50 squares) is node D14b (section 12).

Cell "ramB: D14 post hoc checks: 2-adic valuations of the s = 21 coefficients, last and second-last formulas on s = 9, 13, 17, 21, and the s = 25 prediction" (run_4bhv8gmxgde7z8ak5by15r7a2a, succeeded), saved in ramB/D14_pattern_check_log.txt:

```
ramB: D14 post hoc checks on the s = 21 line (file D14_squares_s21_line.csv of run_a4krq72m8cdhrsp74r9fsgvtk6 and the s = 9, 13, 17 values printed in D14_run_log.txt): 2-adic valuations, the last and second-last coefficient formulas, and the s = 25 prediction
s = 21 coefficients K_1..K_5 (reduced by the common factor 2): [15555589903878896, -295558407110971264, 760175956054921216, -24414062500020224, 1048576]
2-adic valuations of K_1..K_5: [4, 7, 12, 15, 20]
rule "4n for odd n, 4n - 1 for even n" on those five: True
lines read from D14_run_log.txt: s = [9, 13, 17, 21]
s =  9 (n = 2): last coefficient -256 = -(-16)^2: True; second-last 24416: formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True (exact division True); 2-adic valuation of last 8 (4n = 8), of second-last 5
s = 13 (n = 3): last coefficient 4096 = -(-16)^3: True; second-last -244140672: formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True (exact division True); 2-adic valuation of last 12 (4n = 12), of second-last 7
s = 17 (n = 4): last coefficient -65536 = -(-16)^4: True; second-last 2441406251008: formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True (exact division True); 2-adic valuation of last 16 (4n = 16), of second-last 16
s = 21 (n = 5): last coefficient 1048576 = -(-16)^5: True; second-last -24414062500020224: formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) equal: True (exact division True); 2-adic valuation of last 20 (4n = 20), of second-last 15
rule "4n for odd n, 4n - 1 for even n" on the last coefficient (valuation 4n for every n): n = 2 gives 8 against 7: the rule is not met
prediction for s = 25 (n = 6, 6 products, 50 squares): last coefficient -(-16)^6 = -16777216; second-last (-1)^6 2^12 (5^24 + 95) = 244140625000000389120  (5^24 + 95 = 59604644775390720)
whether those two are what a run of s = 25 returns is node D14b below: PENDING, not run
```


Reading. MEASURED. Axis: s = 21, the five products of the squares table, 2,000 addresses on 23 trays, five coefficients each read at the boundary by `State.admit()` and `State.boundary_X()`.
Comparator: the judge's exact integers. Status: D14 PASS (equal to the pre-registered line). The lane criterion printed by the tray cell: 800,000 shifted cases on 20 trays, 800,000 agree
with d = 0 mod b / gcd(m, b), and the coefficient stayed right in 121,227 of them (line 28 of the tray excerpt).

## 7. Cross-checks with the evidence folder `evidence/current/ramanujan-collected-papers-2026-12-26/`

The statements of its REPORT.md that bear on my nodes, quoted from that file:

evidence REPORT.md, section 2, configuration and controls:

```
Configuration: primary S6 = (2,3,5,7,11,13), M = 30030, unbroken. Ten sister trays, all composite and phase-locked
to lanes 2 and 11: 1650, 1078, 242, 4862, 15202, 9614, 792, 2750, 7546, 2662; the contract adds 30031 and 30029.
Coverage gate passes (guards all six lanes). Four negative controls pass: T05 refused, T08b refused, O8 refused,
T03f 4294/4294 caught. Prime-power moduli are not used as trays; prime powers appear only as Ramanujan's targets.
```


evidence REPORT.md, section 2, residue-native run:

```
- Residue-native run (`scripts/lanewise_native.py`, `followup_partitions.py`): p(n), τ(n), σ₁₁(n), the
  Rogers–Ramanujan sum G(q) and the third-order mock theta f(q) computed tray by tray, each tray on its own
  modulus, the integer never formed; each coefficient's readings admitted as one contract State. 28,600 + 1,000
  reads, all equal the exact value; the boundary read equals the exact integer at every n.
```


evidence REPORT.md, section 3, M1:

```
M1. His partition congruences are single-lane isolations. p(5n+4), p(7n+5), p(11n+6) each pin one Safe Basis lane
    at 0 while the other five run free (lane-isolation scan). Over every class tested, the lanes carrying a
    congruence p(pn+c) = 0 (mod p) are exactly 5, 7 and 11; lanes 2, 3 and 13 carry none. MEASURED (n < 600 per
    sequence; residue-native to 12,000 for 5, 7, 11).
```


evidence REPORT.md, section 3, M6:

```
M6. Star adjacency in his Bernoulli theorem (P01 (23)). X(m) = 2(2^m−1)B_m/(m/2), m ≡ 2 (mod 4): his theorem pins
    lanes 2, 3, 5 at 1. On lanes 7, 11, 13 the reading is periodic in m with period 6, 10, 12 (0 violations to
    m = 1202), so X ≡ +1 (mod 30030), one step past a multiple of M, exactly on m ≡ 2, 6, 26, 42 (mod 60): 81 of 300
    terms, predicted classes = observed. MEASURED. The missing third expression of (23): for 4 | m,
    |2(2^m−1)B_m/(m/2^v)| ≡ 2^(v−2) (mod 15), v = v₂(m); his "30p+1" is the case v ≡ 1, 2 (mod 4). MEASURED to m = 1202.
```


D6, D7 and M1. M1 is the single-lane isolation of the partition congruences: p(5n+4), p(7n+5), p(11n+6) each pin one Safe Basis lane at 0 while the other five run free; the lanes that carry
a congruence are exactly 5, 7 and 11 and lanes 2, 3, 13 carry none. The 23 lock rows of D7 and the 30 forced pairs of D6 are statements of the same kind (a lane's modulus carries a zero on a class
of addresses while the other lanes run free) on other series: the nine products of paper 18 read at the classes of the address, not p(n) at the classes 4, 5, 6. The two scans share no series and no
number, so they cannot disagree, and nothing of theirs is reused. The shared structure is that the lanes that carry the zero are named by a rule on the lane: theirs by the primes l with a
congruence p(l n + c) = 0 mod l, mine by the lanes 3 mod 4 (Psi_6, chi_4) and 2 mod 3 (Psi_4, Psi_8). Their range (n < 600 per sequence, residue-native to 12,000) is much shorter than the
1,000,000 addresses here; neither range is a limit.

D8 and the residue-native run. Their tray-by-tray run (each tray on its own modulus, the integer never formed, each coefficient's readings admitted as one contract State; 28,600 + 1,000 reads all equal
to the exact value) is the same method as D8 on other series. Their star rung comes from a declared bound by `rung_for`, mine from the T03f refusal; the cross-check excerpt of section 5 shows that
the two rules and the contract's `ingest` loop name the same lift for each of the 256,044 integers of the 146 tests with judge integers in hand, and for each of those tests. Nothing disagrees.

M6 (star adjacency in the Bernoulli theorem) does not bear on D6, D7, D8 or D14: it concerns the shell reading X = +1 mod 30030 at m = 2, 6, 26, 42 mod 60 for X(m) = 2(2^m - 1) B_m / (m/2), and none of
my nodes reads that quantity.

The one place where my run and theirs print different numbers is the T03f control: 8486/8486 here and 4294/4294 there. The contract file is the same (same sha256); the configurations differ: my
two extension lanes 17 and 19 add two mutants per written state to the four that the star pair and the coprime sisters already give; theirs has ten sisters and no extension lane. The cell ran the
contract's `run_controls` on both configurations:

Cell "ramB: why the T03f control totals differ, 8486 here and 4294 in the evidence folder: same contract file, two configurations" (run_3j0crrpx9yvtmwhwf9hk5bjpzh, succeeded), saved in ramB/T03f_totals_log.txt:

```
ramB: why the T03f control totals differ between my runs (8486/8486) and the evidence folder's run (4294/4294): one contract file, two configurations
contract as loaded by my harness: /home/claude/skyelabz210/theory-of-the-one/AGENTS.md sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea
the evidence folder's own copy scripts/cram_contract.py:        sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea
the contract's T03f list: 2062 written states from -100000 to 100000 step 97 (below the first lift: no star readings) and 34 states of 10^9 .. 10^57 either sign (past the first lift: the three star readings P, P + 1, P - 1)
mine (all runs of this task): sisters 34, 57, 115, 203, 341, 481 and extension lanes 17, 19
   mutants per written state: 2 (30031, 30029) + 0 coprime sisters + 2 coprime extension lanes = 4; past the first lift + 3 star readings
   predicted 2062 x 4 + 34 x 7 = 8486; run_controls T03f: 8486/8486; all four controls: T05 True, T08b True, O8 True  (0 s)
evidence folder (REPORT section 2): ten sisters 1650, 1078, 242, 4862, 15202, 9614, 792, 2750, 7546, 2662, no extension lane
   mutants per written state: 2 (30031, 30029) + 0 coprime sisters + 0 coprime extension lanes = 2; past the first lift + 3 star readings
   predicted 2062 x 2 + 34 x 5 = 4294; run_controls T03f: 4294/4294; all four controls: T05 True, T08b True, O8 True  (0 s)
```


Both configurations pass T05, T08b and O8 and catch every T03f mutant; the totals differ by configuration, and each equals its predicted count (2062 x 4 + 34 x 7 and 2062 x 2 + 34 x 5). Not a disagreement.

## 8. Slips of mine, found and fixed in my copy

Off by one = something missing inside a correct application; wrong = the statement itself is incorrect.

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| D6-verdict | the verdict code of the D6 and D7 cell applies the section 6.3 definition | compare its forced-pair count with the table | 30 pairs, no extra criterion | 33 pairs (3 lane-3 support rows) and an extra criterion | FAIL (off by one, mine); fixed by the verdict cell of section 3; PASS after the fix. The FAIL line stays in `D6_D7_run_log.txt`. |
| D6-validation | the first version of the comparison of the generator against the earlier 20,000-address run compares like with like | compare flags and live counts on the 99 rows | 99 and 99 | 96 flags and 33 live counts | FAIL (off by one, mine: raw flags and live counts on pairs that the earlier file leaves at 0); the second version applies the section 6.3 rule: 99 of 99 flags, 30 of 30 live counts; PASS. Both rules are printed in section 3. |
| D7-first | the first non-zero reading printed for a dropped row is the earliest over its classes | recompute per class | 2029 | printed 2521 (class 5 only) | FAIL (off by one, mine); the correct value is in `D7_why_log.txt`; the printed lines and the CSV keep 2521; the verdict is unchanged. |
| D14-dimension | the cusp space of weight 21 on Gamma_0(4) with this character has dimension (s-1)/4 = 5 | count it two ways | 5 | 9 | FAIL (wrong, mine: field knowledge stated without a count); corrected in section 6; the five products are not the whole space. |
| D14-2adic | the 2-adic valuations of the coefficients follow "4n for odd n, 4n - 1 for even n" | check on s = 9, 13, 17, 21 | all four lines | s = 9: the last coefficient has valuation 8, the rule says 7 | REJECTED_BY_GATE as a general rule (holds on the s = 21 coefficients only). |
| D8-registry | `register_core` and `register_wide` return tests when called | count the tests each adds in the first step-1 cell | more than 0 | + 0 and + 0 | FAIL (mine): they return registries of functions that must be called; the second step-1 cell calls them and the `run_part*` functions and finds 146 of the 152 tests by key. |

## 9. Friction in the harness, as tests

| Node | Claim | Test | Pass | Fail | Status |
|---|---|---|---|---|---|
| H-keys | the harness files on disk register every test key of `tray_test_results.csv` that has integers past the first lift | look the 152 keys up in the registry built by running the harness (347 tests) | 152 of 152 | any key missing | FAIL: 2 keys missing, both R18-0299 [f_22] variants (shown below: the first main submission stopped on the first of them). I mapped both to the left side of the registered s = 11 test (choice 8, section 10). Closing test: repeat the lookup after the two variants are added to the harness files; PENDING. |
| H-int64 | the harness tray class carries trays above lift 1 unchanged | run the unpatched class on the lift-2 trays | residues equal | overflow | PENDING: not run as a failure test (P_2 squared exceeds 2^63 by the sizes of section 5); `ramB_bigtray.py` replaces the class with Python-int arrays, and the patched class is checked by D14 (0 non-zero residues on the 3 lift-2 trays) and by D8 (0 reads differ). |
| H-estimate | a slice scaled linearly to the full job estimates its time | compare the linear scaling of the slice with the main run (section 14) | within a factor of 2 | outside | FAIL: the linear figure is 11.6 times the main run. The slice carries each lift's one-time namespace build (the `big` times 4.41 s, 12.47 s, 30.2 s) and 2 of the 10 tests that reach lift 4 (R30-0079 took 34.8 s in the slice and 3.6 s in the main run). Estimate such a job as setup plus per-test time times the count, by class of test. |
| T03f-totals | the T03f totals of the two runs agree | compare 8486 with 4294 | equal | differ | the totals differ for an exact reason (configuration, section 7): PASS as explained. |

The first step-1 cell found 101 of the 152 tests and added 0 tests from `register_core` and `register_wide`; the second found 146 (the 6 not found are the squares tables, which the main run's own
registry found, except the two f_22 variants):

Cell "ramB: D8 step 1, judge integers of the 152 tests with values past the first lift, the lift each needs (rung histogram), checked against the earlier run's counts; contract controls first" (run_yvdc6nv8hepbcbyw1qxjny32td, succeeded), saved in ramB/earlier_cells_outputs.txt:

```
registered register_core  +  0 tests  0.0 s
registered register_wide  +  0 tests  0.0 s
[... 26 lines of the file omitted ...]
tests with integers past the first lift in the earlier run: 152, integers 266666
of those, found among the 155 captured tests: 101; not found: 51
```


The first main submission (status failed) stopped on the first missing key:

Cell "ramB: D8 main run, the 152 tests (266,666 integers past the first lift) read at lifts 2, 3, 4 by the contract on trays that run on their own moduli; contract controls first; stops launching tests …" (run_mpgs04w41h7bt90g1bdw3dcsgv, failed), saved in ramB/earlier_cells_outputs.txt:

```
registered 347 tests (35.4 s); earlier run: 152 tests with integers past the first lift, 266666 integers
[... 2 lines of the file omitted ...]
ERROR KeyError: ('R18-0299 [f_22] as the web copy prints it', '50521 f_22(q) = 1103272 f^2(q^2) f^20(-q) + -821888 f^26(q^2) f^-4(-q), with f_22 = sum (r_22(n) - delta_22(n)) q^n, delta from his Lambert series, c = 50521   [cleared of denominators]')File "<run>", line 41, in <module>
```


Timing of the big trays (a Kronecker-packed product of two length-2000 series on one tray; coefficient 777 checked), recorded before the D14 and D8 runs:

Cell "ramB: time Kronecker series products at 60..480-bit moduli" (run_t8cvj4jfa38pjx8sxt3ehcymfp, succeeded), saved in ramB/earlier_cells_outputs.txt:

```
30 bits modulus: product of two length-2000 series 8.7 ms; coefficient 777 check True
60 bits modulus: product of two length-2000 series 13.8 ms; coefficient 777 check True
120 bits modulus: product of two length-2000 series 53.3 ms; coefficient 777 check True
240 bits modulus: product of two length-2000 series 81.9 ms; coefficient 777 check True
480 bits modulus: product of two length-2000 series 316.8 ms; coefficient 777 check True
```


## 10. Choices of mine, each with its undo

1. The contract is loaded by the harness's own `load_contract()` from the repository's `AGENTS.md`. Undo: none needed; the file is byte-identical to the evidence folder's copy.
2. D6 and D7 use a compiled C generator and apply the pairwise T05 lock to whole arrays (8 pairs with gcd above 1, 1,000,000 addresses, 9 products), not `State.admit()` at every address: 9 x 15 x 1,000,000 Python states do not fit the node's time. Undo: run `State.admit()` on slices of the arrays, as D8 and D14 do.
3. D6 uses the section 6.3 definition of a forced pair (section 3). Undo: the literal wording reads FAIL on the three lane-3 support rows.
4. D7 rule: LOCK when live at least 100 (also at least 15) with 0 non-zero readings in the classes; DROPPED on any non-zero reading. Undo: change the live bound to 15; all 23 lock rows stay locks (smallest live count 146).
5. D8 and D14 above lift 1: the harness class `T` is patched for Python-int arrays in `ramB_bigtray.py`; the harness files stay unmodified. Undo: use the harness class (int64) and accept overflow above lift 1.
6. D14: the judge's raw coefficients were typed into the tray cell as `JUDGE_RAW` from the judge cell's printed output, for comparison only; the tray residual check does not use them. Undo: read the judge's integers from a file.
7. D8: the judge decides which addresses are tried past lift 1 and how far the ladder goes; the trays do the reading, one lift at a time. Undo: read at the lift that `rung_for(bound)` names (section 5 cross-check: the same lifts).
8. D8: the two R18-0299 [f_22] variants of the earlier run, which the on-disk harness does not register, were read as the left side of the registered s = 11 test (same series; ids and text of the earlier key kept). Undo: add the variants to the harness and rerun those two tests.
9. D8: per test, the judge's count of integers past lift 1 was compared with the earlier run's `past_rung1`: 152 of 152 equal, total 266,666 (D8 main log, section 2 excerpt).
10. REPORT.md and MANIFEST.md are written by cells (`ramB_make_report.py`, `ramB_make_manifest.py`), so the recorded run holds them; Undo: write them by hand.

## 11. Rule conflicts noticed

- The pass line of D6 ("at least 100 live addresses per lane") and section 6.3 (the lanes of its table; "Lane 3 has no live multiple for the second pair"; Psi_2: none) differ on lane 3 of Psi_2, Psi_4, Psi_8, which read 0 at every multiple with 0 live addresses. I applied the section 6.3 table. A ruling on the pass line is asked for.
- The brief's budget of about 90 minutes was exceeded (D8 needed three passes: registration, slice, main run; the generator and the analysis of D6 and D7 took one run each). No compute rule fired: the largest job, the D8 main run, took 272.2 s.
- The brief asks that every number in the report come from a cell's printed output. Three kinds of statement are not computed from the series by a cell: the formulas of the field behind the eta-quotient orders and the dimension counts (their results are printed by the cells of section 6; the formulas are mine, marked), the cusp-form reading of D14c (HYPOTHESIS_ACTIVE, marked), and my pre-run estimate of about 20 minutes for the D8 main run (section 5; not printed by any cell).
- The post hoc cells read saved files and form no contract State, so they print no four controls; the setup and controls of the node runs are in section 2.
- The system note for subagents says not to write report files; the brief names REPORT.md and MANIFEST.md as deliverables, so I wrote them (by cells) and put the findings in my final message as well.

## 12. Test nodes proposed, written before any run (PENDING, not run)

- **D14b** (s = 25, n = 6, 50 squares). Claim: the last coefficient is -(-16)^6 = -16777216 and the second-last is 2^12 (5^24 + 95) = 244140625000000389120 (post hoc check of section 6: the formulas fitted on s = 9, 13, 17, 21). Test: run the s = 25 line (judge, then trays and the contract). Pass: both equal. Fail: either differs; record the first difference and find why. Cost: the s = 21 judge cell took 466.2 s; the s = 25 judge has not been timed. Status PENDING.
- **D14c** (why the line exists). Claim: the five products of s = 21 span the part of S_21(Gamma_0(4), chi_-4) with equal orders at infinity and at 0, of dimension (s - 1)/4 = 5, and f_42 lies in it. Test: exact q-expansion linear algebra on a basis of the cusp space for s = 9, 13, 17, 21 (dimensions 3, 5, 7, 9, section 6), the part with equal orders at infinity and 0, and the membership of E_s f_(2s). Pass: dimensions 2, 3, 4, 5 and membership. Fail: any other dimension or a non-member. Status PENDING.
- **D7b** (window artifacts elsewhere). Claim: the support rows of the 2,000-address atlas that belong to the 21 sequences outside the nine products (30 - 9) include window artifacts of the kind found for Psi_2. Test: the same run at 1,000,000 addresses for those sequences with the same classification. Pass: each such row is a support row at the wider window or is listed as gone with its first non-zero address. Fail: not applicable (a count). Status PENDING.
- **H-keys closing test**: lookup of the 152 keys after the two f_22 variants are added to the harness files; pass 152 of 152. Status PENDING.

## 13. For memory (suggested; the main session decides)

- D14 line for the 42 squares equals the pre-registration (D14_run_log.txt, section 6). The last coefficient is -(-16)^n on four lines (s = 9, 13, 17, 21), the second-last (-1)^n 2^(s-13) (5^(s-1) + 4s - 5): OBSERVED, fitted after the fact, D14b PENDING (D14_pattern_check_log.txt). The 2-adic rule is REJECTED_BY_GATE as a general rule. The sentence "dimension (s-1)/4" was wrong; the cusp space has dimension (s-3)/2.
- D8: the 266,666 integers past the first lift need lifts 2, 3, 4 (largest 107 digits); the evidence folder's `rung_for`, the contract's loop and my T03f ladder name the same lift for each of the 256,044 integers checked (D8_rung_for_crosscheck_log.txt, section 5).
- D6 and D7: the forced sets of section 6.3 hold unchanged at 1,000,000 addresses; lane 3 of Psi_2, Psi_4, Psi_8 is a support row, not a lock; 2,000-address atlas rows can be window artifacts (Psi_2 classes 5 and 31 mod 37: first non-zero address 2029).
- The T03f control total depends on the configuration: 8486 with the six sisters and the extension lanes 17, 19; 4294 with the evidence folder's ten sisters and no extension lane; same contract sha256 (T03f_totals_log.txt).
- The compiled generator `ramB_gen_wide.c` does 9 products x 15 trays x 1,000,000 addresses in 93.6 s (D6_D7_run_log.txt).
- Memory files read: `/preferences.md` and `/areas/cram-terms.md`. They shaped wording and rules (hedges, internal labels, grades); no result of this report comes from memory.

## 14. Numbers computed while building this report

Printed by the report-building cell from the saved files, integer arithmetic only (also saved as `REPORT_build_log.txt`):

```
sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea  /home/claude/theory-of-the-one/AGENTS.md
sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea  /home/claude/skyelabz210/theory-of-the-one/AGENTS.md
sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea  /home/claude/theory-of-the-one/evidence/current/ramanujan-collected-papers-2026-12-26/scripts/cram_contract.py
the three contract files are byte-identical: True
D7 narrowed rows read from D6_D7_verdicts_log.txt: 9; products ['Psi_2(n)', 'Psi_4(n)', 'Psi_8(n)']; value lane [2]; address mod 29: 16 classes to 14, address mod 31: 18 classes to 15, address mod 37: 23 classes to 18; every new class set inside its old set: True
D7 gone rows read from D6_D7_verdicts_log.txt: support rows (the integer itself is 0 there) 11; thin rows 1; together 12
D7 rows in D7_thin_rows_1e6.csv: 25; distinct rows (Psi_6 and its second name chi(n) counted once): 19; locks 18; dropped 1
D7 smallest live count over the lock rows of the CSV: 146; non-zero readings in the classes of the lock rows: 0
2029 = 1 + 12 x 169: True; 2029 is prime (trial division): True
D8 papers named in the ids of the 152 tests: [18, 21, 25, 26, 28, 29, 30]
D8 rows of D8_reads_by_test.csv: 152; integers past the first lift 266666; read at lift 2 / 3 / 4 / 5 and above: 143664 / 110359 / 12643 / 0; sum 266666
D8 squares-table tests: 6; their integers past the first lift 10622; all read at lift 2: True; 266666 - 256044 = 10622
D8 tests with differ > 0: 0; with wrong_lift > 0: 0; with pending > 0: 0; with an error: 0
D8 slice: integers read 5082; slice time 166.6 s for 8 tests; 152 / 8 = 19; linear scaling 19 x 166.6 s = 3165.4 s = 52 min 45.4 s
D8 main run 272.2 s; linear scaling of the slice over the main run: 11.6 times
```

## 15. Files

`MANIFEST.md` lists every deliverable with its kind, size and content. `ramB_check_report.py` checks this report against the saved files that its excerpts and numbers come from (every excerpt line verbatim, the numbers of the prose, the words that the rules forbid or that hedge, file names and sizes); its output for this report is `REPORT_provenance_log.txt`. `cells_index.txt` and `earlier_cells_outputs.txt` were written by run_0rt7jajp68nzv01swwjbq4pedm (a read-only extraction from the shared run record); that cell, the report-building cell, the provenance cell and the manifest cell are not in the index. The code of each cell is in the run record `notebook.ipynb` under the run id of the excerpt; the sources that the cells ran are saved here (`ramB_gen_wide.c`, `ramB_d6_d7_analysis.py`, `ramB_bigtray.py`, `ramB_d8.py`, `ramB_d14.py`, `ramB_make_report.py`, `ramB_check_report.py`, `ramB_make_manifest.py`).
