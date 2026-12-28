# White and gradient followed out through the connected Dresden pages

26 December 2026, for Anthony Diaz. One strand of the session: follow the white and the gradient from red earthy to beige through the pages in his connected order, as exact integer measurements, and say what pattern they show and what kind of test it points to. Nothing here argues for or against a reading of the Codex. Labels: MEASURED (counted by the run below), HYPOTHESIS_ACTIVE (a working hypothesis, taken as intended; his unless marked mine). Framings marked "mine" are Claude's. No image was made; the per-page record is `white_gradient_follow_out.csv`.

## Results (exact output; integers only)
```
A. SOURCE, CHECKS, CONTROL
   source: WDL 11621 PDF, sha256 ed6717315f41dea10e3d72d57b5f1e79fb1799030f6ec12ec75c4de85615337b; 78 pages, each 684 x 1350; interior 519 x 1188 = 616,572 px per page
   checks: classes at white >= 200 identical to white_field.py on 78 of 78 pages | ledger white, centre x, centre y reproduced on 78 of 78 | the report's six side strings and 13 fold counts reproduced: True | both counting formulas equal brute force (asserted in the measuring run)
   control (step 4): page order shuffled inside each of the six runs, 10,000 times, random.Random(20261226), pale leaves left in place. [n] = shuffles reaching at least the value shown; [n <=] = at most
B. STEP 1  white threshold mn >= 190 / 200 / 210. Side of the white's centre page by page; folds where it changes side; {orderings of the same L and R with at least that many changes, of all orderings}; [shuffles]
   F1-F24   190: RRLLLRLRLRLRLRLRRRLRRRRR 14 of 23 {210,496 of 1,307,504} [1573]
            200: RRRLRRLRLRLRLRLRRRRRRRRL 13 of 23 {27,456 of 346,104} [750]
            210: RRRLRRLRRRLRLRLRRRRLLRRL 13 of 23 {139,425 of 735,471} [1907]
   F25-F28  190, 200, 210: RLRL 3 of 3 {2 of 6} [3318]
   F29-F45  190, 200, 210: LRLRLRLRLRLRLRLRL 16 of 16 {1 of 24,310} [1]
   F46-F50  190, 200: LLLLL 0 of 4 {1 of 1} [10000] | 210: LLLRL 2 of 4 {3 of 5} [5943] | centre x, per mille of width, at 190 / 200 / 210: 442 488 440 486 341 / 438 487 431 494 328 / 431 484 430 518 310
   F51-F60  190, 200, 210: RLRLRLRLRL 9 of 9 {2 of 252} [71]
   F61-F74  190, 200, 210: RLRLRLRLRLRLRL 13 of 13 {2 of 3,432} [6]
   all six runs: changes side at 55 / 54 / 56 of 68 folds [0] [0] [0]
   R|L fold = the two centres face the fold (the white meets there); L|R = they face away. Row bands (of 24) white on both sides of a fold, edge cells >= 300 per mille, summed over a run: R|L / L|R / same side, at 190, 200, 210:
     F1-F24 12/6/28, 6/1/12, 3/0/1 | F25-F28 6/0/0, 1/0/0, 0/0/0 | F29-F45 69/0/0, 27/0/0, 5/0/0 | F46-F50 0/0/8, 0/0/6, 0/0/0 | F51-F60 6/0/0, 1/0/0, 0/0/0 | F61-F74 94/11/0, 68/7/0, 33/3/0
   at 200, whole cycle of 78 folds: 31 R|L folds carry 116 such bands, 31 L|R folds carry 8; difference 108 [0]; inside the six runs 129 bands [0]
   side by pixel count instead (half holding more white), at 200: same side as the centre on 75 of 78 pages; changes F1-F24 13 of 23 [1835] (RRRLLRLRLRLRLRLRRRRRRRRL) | F25-F28 3 of 3 [3318] | F29-F45 16 of 16 [1] | F46-F50 0 of 4 [10000] | F51-F60 7 of 9 [1195] (RLRLRLLLRL) | F61-F74 13 of 13 [6]
   no midline: interior pages where the centre turns back (goes the other way at the next fold), at 190, 200, 210: F1-F24 16, 14, 18 of 22 [3458] [7202] [768] | F25-F28 2, 2, 2 of 2 [4143] [4143] [4143] | F29-F45 15, 15, 15 of 15 [10] [9] [8] | F46-F50 3, 3, 3 of 3 [2572] [2570] [2570] | F51-F60 8, 8, 8 of 8 [283] [278] [290] | F61-F74 12, 12, 12 of 12 [49] [41] [40]
   all six runs: 56, 54, 58 of 62 [0] [1] [0] | longest stretch in which every page between the ends turns back (200): 41 pages, pale64 to F2 [0]
   centre nearest the midline, per mille of width, at 200: F1-F24 5 (F20) | F25-F28 70 (F26) | F29-F45 57 (F33) | F46-F50 6 (F49) | F51-F60 2 (F57) | F61-F74 49 (F69) | sides at the 10 folds outside the runs: change at 8 of 10
C. STEP 2  the gradient. Ground = interior pixels that are not ink and not white (at 200). w = R - B. Warmth = mean of w over the ground, kept as (sum, count) in the CSV; "milli" = floor(1000 x sum / count)
   page by page in the connected order, floor(10 x warmth) / red earthy per mille of ground (floor):
     F1-F24: 234/4 199/1 259/3 181/25 256/44 250/44 307/68 304/56 270/27 302/52 299/82 293/56 320/78 318/75 313/69 321/66 329/92 290/46 318/65 312/65 312/57 304/80 251/60 270/72
     F46-F60, pale64: 261/115 296/173 285/121 304/161 282/130 317/163 316/172 298/103 319/143 309/134 296/102 309/118 313/160 358/217 331/221 279/5
     F61-F74 | F25-F28 | pale29-31: 252/72 316/151 320/171 336/161 292/97 279/79 257/77 233/57 213/102 306/180 273/104 231/57 303/131 201/170 | 278/23 259/20 266/20 219/1 | 282/32 278/22 263/17
     F29-F45: 311/92 326/119 310/113 296/72 287/106 231/65 295/96 238/52 239/48 302/94 308/117 299/69 260/69 292/69 289/94 288/64 286/82
   by run, red earthy / beige per mille of ground, warmth milli: F1-F24 54 / 688, 28,627 | F46-F50 141 / 563, 28,742 | F51-F60 155 / 591, 31,755 | F61-F74 114 / 507, 26,963 | F25-F28 16 / 594, 25,549 | pale leaves 18 / 791, 27,563 | F29-F45 83 / 602, 28,607
   neighbours: sum over the 78 folds of |change in warmth| = 221,718 milli [14 <=]; between pages two apart 243,930 [215 <=]
   direction: warmth falls at 46 of 78 folds and rises at 32 [91]; 24 falling ramps (folds x how many: 1 x11, 2 x9, 3 x1, 4 x1, 5 x2), 24 rising ramps (1 x19, 2 x2, 3 x3); longest ramp 5 folds [2242]: F64 down to F69, F42 down to F2
   every ramp, first page>last page, + rise or - fall, number of folds:
     F2>F3+1 F3>F4-1 F4>F5+1 F5>F6-1 F6>F7+1 F7>F9-2 F9>F10+1 F10>F12-2 F12>F13+1 F13>F15-2 F15>F17+2 F17>F18-1 F18>F19+1 F19>F20-1 F20>F21+1 F21>F23-2
     F23>F24+1 F24>F46-1 F46>F47+1 F47>F48-1 F48>F49+1 F49>F50-1 F50>F51+1 F51>F53-2 F53>F54+1 F54>F56-2 F56>F59+3 F59>F61-3 F61>F64+3 F64>F69-5 F69>F70+1 F70>F72-2
     F72>F73+1 F73>F74-1 F74>F25+1 F25>F26-1 F26>F27+1 F27>F28-1 F28>pale29+1 pale29>pale31-2 pale31>F30+2 F30>F34-4 F34>F35+1 F35>F36-1 F36>F39+3 F39>F41-2 F41>F42+1 F42>F2-5
   resets (the rise that ends a fall): first fold of the 24 rising ramps is R|L 9, L|R 10, same side 5; all rising folds: R|L 12 of 31, L|R 14 of 31, same side 6 of 16 {splits of those 62 folds into 31 and 31 that leave 12 or fewer of the 26 rises on the R|L side: 185520750527040544 of 465428353255261088}
   of the 24 pages where a fall ends, 8 are pages where the white peaks [7538] | unit pages nearer in warmth to their partner than to the page outside: 26 of 62 [8978 by share] | sum |change| at R|L folds 89,621, at L|R folds 92,826
   halves of a page: ground less warm on the white's half on 61 of 78 pages {85588013359282428 of 2^78 equal-chance outcomes reach that}; less red earthy on the white's half on 64 of 78 {1296902286139168 of 2^78}
   warmer half page by page, folds where it changes side [shuffles]: F1-F24 RLRLLLRLRLLLRLRLRLRLRLRR 18 of 23 [88] | F25-F28 LRLR 3 of 3 [3318] | F29-F45 RLRLRRRRRLRLRLRLR 12 of 16 [179] | F46-F50 RLLLL 1 of 4 [10000] | F51-F60 LRLRLRLRLL 8 of 9 [240] | F61-F74 RRLRLRLRLRLRLR 12 of 13 [23] | all six runs 54 of 68 [0]
   the two-page unit pooled over the 31 R|L folds: 12 columns of the first page, then 12 of the second; the fold is at the bar
     white per mille of column:      60 71 83 101 123 134 148 163 169 173 199 205 | 224 230 197 176 169 156 139 129 119 106 88 68
     ground warmth, milli:           32118 30011 30065 29601 28832 27559 27367 27822 27666 26547 26652 27922 | 26847 24994 25490 27583 27346 27350 28940 29504 28475 28807 30164 33598
     red earthy per mille of ground: 155 94 83 81 79 66 66 69 56 50 61 93 | 78 62 69 85 75 80 90 100 85 84 99 197
     outer two columns redder than the two at the fold in 28 of 31 units {4992 of 2^31}; warmer in 28 of 31; fold columns whiter in 30 of 31 (the rule that picks a unit already leans this last one)
   F46-F50 pooled, 12 columns left to right: white 159 157 165 164 168 154 83 71 82 101 118 99 | red earthy of ground 91 96 87 70 104 176 218 192 159 140 142 204 | redder half, page by page: RRRRR
   24 row bands top to bottom, all 78 pages pooled: white 113 162 195 206 208 187 168 124 145 161 160 171 150 141 141 133 118 119 105 105 91 70 63 58
     red earthy of ground 7 27 37 48 65 64 92 212 111 104 106 82 123 111 89 134 161 83 105 60 61 54 64 33 | least warm third: top 59, middle 6, bottom 13 pages; warmest third: top 6, middle 53, bottom 19
D. STEP 3  the white's own pattern (0 = top third, 1 = middle, 2 = bottom; row bands 0 at the top to 23 at the bottom)
   third holding the most white, page by page: F1-F24 101001211000000000000010 | F46-F50 10000 | F51-F60 0101010000 | pale64 2 | F61-F74 11221101001100 | F25-F28 1100 | pale29-31 222 | F29-F45 01112010011201011
   tally: top 41, middle 28, bottom 9 | more white the higher the third (top > middle > bottom) on 37 of 78 pages {1421123781840296473303672373273708296111624755209966 of 6^78}; top > bottom on 61 of 78 {85588013359282428 of 2^78}; centre half of the width whiter than the outer half on 31 of 78
   longest stretch under one rule: same third 13 pages, F10 to F22, all top [143] | constant nonzero step 4 pages [8889] | period two 7 pages, F51 to F57, 0101010 [2194]
   height of the white's centre: moves up at 37 of 78 folds [8747]; longest one-way stretch 3 folds [9983]; higher on the second page in 15 of 31 units [2739 by share]
   amount of white turns back (more, less, more) at interior pages: F1-F24 19 of 22 [233] | F25-F28 1 of 2 [9162] | F29-F45 15 of 15 [13] | F46-F50 2 of 3 [7566] | F51-F60 5 of 8 [7627] | F61-F74 7 of 12 [8456] | longest such stretch 24 pages, pale30 to F5 [6] | second page holds more in 17 of 31 units [1820 by share]
   units (R|L folds) with the row bands white on both sides, highest-lowest (count):
     F3|F4 0-14 (5) ; F6|F7 none ; F8|F9 none ; F10|F11 none ; F12|F13 none ; F14|F15 none ; F23|F24 1-1 (1) ; F51|F52 none ; F53|F54 10-10 (1) ; F55|F56 none ; F57|F58 none
     F59|F60 none ; F61|F62 4-22 (17) ; F63|F64 2-22 (15) ; F65|F66 5-19 (11) ; F67|F68 1-22 (18) ; F69|F70 2-17 (6) ; F71|F72 12-12 (1) ; F73|F74 none ; F25|F26 none ; F27|F28 4-4 (1) ; pale29|pale30 1-18 (11)
     pale31|F29 13-14 (2) ; F30|F31 0-12 (6) ; F32|F33 11-15 (3) ; F34|F35 2-10 (6) ; F36|F37 5-9 (3) ; F38|F39 none ; F40|F41 none ; F42|F43 3-11 (4) ; F44|F45 12-19 (5)
   18 of 31 units have such a band | highest band, unit to unit: constant step for 2 units [10000], one way for 3 [6745] | lowest band: constant step 3 [1534], one way 3 [7326]
   other folds with such bands: F19|F20 R|R 6, F24|F46 L|L 6, F22|F23 R|R 4, F62|F63 L|R 4, F47|F48 L|L 2, F48|F49 L|L 2, F49|F50 L|L 2, F68|F69 L|R 2, F4|F5 L|R 1, F18|F19 R|R 1, F20|F21 R|R 1, F72|F73 L|R 1
E. STEP 5  what sits in the white. Cells of the 24 x 12 grid where white is more than half the cell: ink (pixels, of pixels) = per mille floor, inside those cells | in the rest of the interior ; red earthy likewise
   F1-F24   398 of 6912 cells | ink (4326, 852232) = 5 | rest (343784, 13945496) = 24 ; red (7764, 852232) = 9 | rest (686343, 13945496) = 49
   F25-F28  6 of 1152 cells | ink (275, 12876) = 21 | rest (95906, 2453412) = 39 ; red (0, 12876) = 0 | rest (35784, 2453412) = 14
   F29-F45  192 of 4896 cells | ink (2353, 410335) = 5 | rest (241438, 10071389) = 23 ; red (2760, 410335) = 6 | rest (743069, 10071389) = 73
   F46-F50  82 of 1440 cells | ink (202, 175510) = 1 | rest (44416, 2907350) = 15 ; red (1580, 175510) = 9 | rest (373904, 2907350) = 128
   F51-F60  57 of 2880 cells | ink (4557, 121932) = 37 | rest (233416, 6043788) = 38 ; red (1956, 121932) = 16 | rest (795533, 6043788) = 131
   F61-F74  435 of 4032 cells | ink (14388, 932106) = 15 | rest (311464, 7699902) = 40 ; red (20284, 932106) = 21 | rest (720293, 7699902) = 93
   pale 29, 30, 31, 64 139 of 1152 cells | ink (0, 297679) = 0 | rest (5212, 2168609) = 2 ; red (698, 297679) = 2 | rest (36075, 2168609) = 16
   all 78 pages 1309 of 22464 cells | ink (26101, 2802670) = 9 | rest (1275636, 45289946) = 28 ; red (35042, 2802670) = 12 | rest (3391001, 45289946) = 74
   with the looser cell rule (white >= 300 per mille of the cell), all 78 pages: 3616 cells | ink 16 | rest 29 ; red 22 | rest 80
```
## Read plainly
1. MEASURED. The side change survives the threshold on the three long runs: F29-F45 16 of 16, F61-F74 13 of 13, F51-F60 9 of 9 at 190, 200 and 210; one ordering in 24,310 gives F29-F45. F51-F60 rests on F57, whose centre is 2 per mille from the midline; by pixel count that run reads 7 of 9. F1-F24 moves with the threshold (14, 13, 13 of 23, three different strings). F46-F50 is LLLLL at 190 and 200; at 210 F49 crosses.
2. MEASURED. With no midline the pattern is wider than the side letters show. The centre turns back at every interior page of every run but F1-F24, F46-F50 included (3 of 3: far left, near the middle, far left). Every page from F61 round to F1 turns back: 41 pages end to end, pale64 to F2, through the joins pale64|F61, F74|F25, F28|pale29, pale31|F29 and F45|F1 and through the three pale leaves; no shuffle reaches that.
3. MEASURED. The gradient has the same unit as the white. Across the pooled two-page unit the white climbs column by column from 60 per mille at the outer edge to 205 and 224 at the fold, 230 one column past it, and down to 68; the ground is least warm beside the fold (24,994 milli) and warmest in the two outer columns (32,118 and 33,598); red earthy is 155 and 197 per mille there against 50 to 100 between. The warmer half changes side at 54 of 68 folds, 18 of 23 on F1-F24 where the white's centre manages 13. HYPOTHESIS_ACTIVE (his): the gradient traces the coherence of what is active. In these numbers: white is the middle of a unit, red earthy its two edges.
4. MEASURED. Page to page, ground warmth is a slow carrier with a direction. Neighbours are closer than in all but 14 of 10,000 shuffles. It falls at 46 folds and rises at 32 (91 of 10,000 shuffles reach 46): falls last up to five pages, 19 of the 24 rises are one fold.
5. MEASURED; this gate did not pass. The resets sit neither at unit edges nor at white peaks: rising folds are 12 of 31 where the white meets and 14 of 31 where it parts; a fall ends on a white peak 8 times of 24, which 7538 of 10,000 shuffles reach; the two pages of a unit are no nearer in warmth than a page and its outside neighbour (26 of 62). The carrier runs straight through the units.
6. MEASURED. Up the page the white thickens: 58 per mille in the bottom band, 208 near the top; top third over bottom third on 61 of 78 pages. Red earthy peaks in bands 7 and 16 (212 and 161 per mille), a third and two thirds of the way down (HYPOTHESIS_ACTIVE, mine: the painted lines between the three registers; not located here). Along the pages the white's height keeps no step, period or direction beyond the shuffles; the one long stretch is F10 to F22, top third on 13 pages. The row bands a unit takes do not step either. HYPOTHESIS_ACTIVE (his): a white stream in page centres, read bottom to top. Measured for it: the white grows upward. Gate for "in page centres": the centre half of the width is the whiter half on 31 of 78 pages in this interior, so the next gate is the stream centred on the fold of a unit, where the pooled white peaks (205 | 224, 230).
7. MEASURED. F46-F50 is the other case: units of one page. White lies evenly over the left six columns (154 to 168 per mille), red earthy over the right six (140 to 218); the redder half is the right on 5 of 5.
8. MEASURED. The white holds about a third of the ink of the rest (9 against 28 per mille) and a sixth of the red earthy (12 against 74). F51-F60 is the exception: its white is written on as much as the rest (37 against 38). On F46-F50 it is nearly clear (1 against 15).

## Choices made by the agent

| Choice | Value | Note |
|---|---|---|
| White threshold | mn >= 200 for steps 2, 3, 5; 190 and 210 only in step 1 | grey follows it (below white); every other TONE5_v1 threshold unchanged |
| Side | centre x (floor per mille of width) > 500 is R, as in the main report | also run: half with more white pixels; and "turns back", which needs no midline |
| Order | cyclic: pdf 1-24, 49-78, 25-48, back to pdf 1; 78 folds | six runs as given, shuffled in that order from one generator; pale leaves keep their place |
| Ground | interior pixels that are not ink and not white | blue stays in |
| Halves, thirds, centre half | columns 1-6 and 7-12 (259 and 260 px); thirds of 396 rows as stand-ins for the three registers; centre half = middle 260 px | red earthy peaks in bands 7 and 16 |
| Unit | a fold with R on its left page and L on its right (R\|L) | 31 in the cycle |
| White on both sides in a row band | last column cell of the left page and first of the right both >= 300 per mille | the main report's rule |
| Ramp, reset | ramp = longest stretch of folds where exact warmth moves one way; reset = the rise that ends a fall | compared as (sum, count) by cross-multiplying |
| White-dominant cell | white > half of the cell's pixels | looser rule on the last line of E |
| Counts in braces | exact numbers of orderings or equal-chance outcomes | for claims a shuffle cannot touch |

## Insight to test (Claude's proposals; none run)
The pattern in one line: one thing is exact at every fold (the white's centre and the warm half swap sides: a unit of two, read at its middle fold), one thing is slow and runs through the units (ground warmth), and one thing keeps no step (which rows the white takes). The tests below look for those three roles separately in the current work.
1. **Lock tower, pair read.** The unit on the pages is two neighbours read at their shared fold, with nothing read at the fold between units. In the machine the neighbours are P and P + 1. Test (node F3 of the main report): the lock on the star tower's own anchors, 1333 then 1,775,557, one K-read per pair. Pass: the lock deepens pair by pair on one read each. If it stops, name the pair.
2. **Lock tower, which part is the slow one.** Exact part: 21 per lap at every lift. Candidates for "no step": the digits 7, 28, 21, 30, 4, 17, 26. Test: all 5,040 orderings of the seven digits against the written order, on the statistics used here (sum of |change| mod 37, longest constant-step stretch, turns). Pass for "the digits carry an order rule": fewer than 50 orderings reach the written order's value. Then the readings at 0 (3, 36, 27, 13, 9) the same way.
3. **Ramanujan solo equations on trays, what sits at the lock.** On F51-F60 the white is written on as much as the rest; on F46-F50 it is clear. Test: at the states where the lock lane reads 0, tabulate what every other Safe Basis lane and each sister reads, against the states where it does not. Pass for "written on": the two tables differ by more than any of 10,000 seeded relabelings; otherwise the lock is clear ground.
4. **Natal chart, the unit is an axis.** Opposite cusps are the two pages (1 and 7, 2 and 8, ... 6 and 12): one fixed relation inside the pair (half the circle), unequal steps from pair to pair, as on the pages. Test: each cusp loaded as its own source on the Safe Basis; read each pair's difference lanewise. Pass: six identical difference tuples and the winding by one subtraction. Mutant: move one cusp by one unit; exactly one pair must fail.
5. **Natal chart, scaling from instantiation to cusps.** The pages scale as page, unit of two (31), run (4 to 24 pages), cycle of 78, and each scale has its own carrier: side at the unit, warmth over 2 to 5 pages, red earthy level by run (16 to 155 per mille). Test: a ladder for the chart (moment, cusp pair, quadrant, circle): which tray reads each level and how many reads it takes. Pass: reads grow with the number of units at a level (6 cusp pairs, 2 of them the horizon and the meridian, 1 circle), not with the number of cusps (12).
6. **Natal chart, the one-page case.** F46-F50: units of one page, white left and red earthy right on 5 of 5, a count that closes on each page. Test: bodies run as one-page units, houses as pairs. Pass: a body's place needs no pair read; every cusp does.
7. **Carry the control.** Each pattern claim on the current work gets exact counts against all orderings, or 10,000 seeded shuffles, before it is called a pattern. Here that set aside three (resets at unit edges, resets at white peaks, a step in the white's rows) and kept the rest.

## Not done, or not checked
- No CRAM test was run (by instruction); no glyph or numeral was read; no image was made.
- One facsimile, one transform. Gate for a second imaging (SLUB photographs): pass if F29-F45, F61-F74 and F51-F60 give the same side strings.
- How much of the white at every second fold belongs to the leaf pair as it lies, and how much to the painted ground, was not separated (node F5 of the main report, set aside on his instruction).
- Red earthy, beige, grey and ink thresholds, the 24 x 12 grid and the 300 per mille cell rule were not varied. Thirds stand in for registers; the painted dividers were not located.
- The shuffle works inside runs: it does not test the order of the runs or the joins. F46-F50 staying on one side cannot be tested that way (any order of five L gives it); in the whole cycle 6 of 78 five-page windows keep one side at 200, 2 at 190, 0 at 210.
- The white's slope across the pooled unit is partly fixed by the rule that picks a unit; the warmth and red earthy profiles are not.

## Files
- `/home/claude/results/white_gradient_follow_out.csv`: 78 rows in the connected order, 95 columns (every count behind the block above, including (sum, count) for warmth by page, half and third, the 24 row bands and 12 columns).
- `/home/claude/results/white_gradient_follow_out.md`: this note. Scratch: `/home/claude/ram/dresden/agentB/follow_out_results.json`, `results_block.txt`.
