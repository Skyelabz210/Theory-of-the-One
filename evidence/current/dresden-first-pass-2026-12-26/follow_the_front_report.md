# Following the front: what the Dresden pages suggested, and the test run on the Ramanujan work

26 December 2026. Anthony Diaz asked for insight from the Dresden pages, not proof of them, then the test that insight suggests, run on the current work. This note holds both. Framings marked "mine" are Claude's.

## 0. Results first

```
the test: the lock on lane 37 followed out, lift after lift          winding digits, base 37: [7, 28, 21, 30, 4, 17, 26]
every lap of the shell moves the reading by 21 at every lift (2 to 7); each winding read from two readings by one subtraction and one inverse on lane 37
lifts 3, 4, 5: all 37 candidates read, 0 only at the K-read | lifts 6, 7: read at six candidates, 0 only at the K-read
written before the run (report section 7, node D15): third digit 21, weight 1,072,544                         -> 21, weight 1,072,544
weight at which lane 37 reads 0 eight digits deep on the numerator of B_w/w: 2,444,284,077,476
```

## 1. The white on the connected pages (MEASURED; what it is taken to mean is HYPOTHESIS_ACTIVE, his)

His instruction: follow the white through the connected pages by the gradient from red earthy to beige, take it as intended, and follow it out.

- Source: the WDL 11621 PDF attached to the chat (78 pages, one 684 x 1350 JPEG per page, used unchanged). Six of the page images are sent as files with their hashes.
- Connected order: the order of his stitched video, found by matching the centre of 253 sampled frames to the page images: pdf 1 to 24, then 49 to 78, then 25 to 48, then round again (F1 to F24, F46 to F74 and a pale leaf, F25 to F28, three pale leaves, F29 to F45).
- Transform TONE5_v1, integers only, fixed for every page: interior of the leaf (x 12% to 88%, y 6% to 94%); with mx, mn the largest and smallest of R, G, B and w = R - B: ink mx < 80; blue B - R >= 10; red earthy w >= 45 and R - G >= 20; white mn >= 200 and mx - mn <= 30; grey mx - mn <= 22 below white; beige the rest. 24 x 12 cells per page. The thresholds are mine.
- `white_field_ledger.csv` has every page: class shares, the white centre, and the white profile by row band and by column.

What the white does, in the connected order:

```
F29 to F45 (pdf 32-48)     side of the white centre, page by page: LRLRLRLRLRLRLRLRL        changes side at 16 of 16 folds
F61 to F74 (pdf 65-78)     side of the white centre, page by page: RLRLRLRLRLRLRL           changes side at 13 of 13 folds
F51 to F60 (pdf 54-63)     side of the white centre, page by page: RLRLRLRLRL               changes side at 9 of 9 folds
F46 to F50 (pdf 49-53)     side of the white centre, page by page: LLLLL                    changes side at 0 of 4 folds
F1 to F24 (pdf 1-24)       side of the white centre, page by page: RRRLRRLRLRLRLRLRRRRRRRRL changes side at 13 of 23 folds
F25 to F28 (pdf 25-28)     side of the white centre, page by page: RLRL                     changes side at 3 of 3 folds

white on both sides of a fold in the same row band (of 24 bands; cell white >= 300 per mille):
  F61|F62 17   F62|F63 4   F63|F64 15   F64|F65 0   F65|F66 11   F66|F67 0   F67|F68 18   F68|F69 2   F69|F70 6   F70|F71 0
  F24|F46 6 (the join of the two strips in his order)   F23|F24 1   F46|F47 0

most white, per mille of the interior: F63 392, F67 374, F4 369, F23 338, no F number (pale leaf) 322, F24 319, F46 304, F64 301
red earthy, per mille: F46 79, F47 157, F48 111, F49 144, F50 117 ... F59 182, F60 204 (the most of any page)
```

Read plainly:

1. **The white comes in two-page units.** On three long runs its centre changes side at every fold, so it sits astride every second fold: F61|F62, F63|F64, F65|F66, F67|F68, F69|F70 and so on, and is absent at the folds between those pairs.
2. **On the five pages F46 to F50 it does not alternate.** It stays on the left half of every page, the half with the 13 x 4 grid and the totals; the right half holds the framed pictures on red, cream and blue grounds.
3. **The largest white field crosses the join of the two strips.** F23, F24 and F46 carry the most white of the run, and it continues across F24|F46 in 6 row bands. After F46 the ground turns red earthy (F47 157 per mille against F46 79) and stays so to F60.

What test this suggests (mine): what is active is held by a pair and read between its two members; it moves on one unit at a time; where it has passed, the ground is settled. On the Ramanujan work that is the lock on lane 37: at each lift one digit is active, the digits below it read 0, and the winding is read between two adjacent readings. So the test is to follow that front out lift by lift and see whether it keeps one step and one read. Section 4.

## 2. The pages F24 and F46 to F50 on the contract as it stands

The contract module of Theory-of-the-One (AGENTS.md) run as written: Safe Basis intact, every state stepped on every tray by one map, nothing read until asked, the four controls first. The one declared sister beyond the coverage six is 584, the count these pages close on; through it alone the fifth operator reads 260, 365, 584, 2,920, 18,980 and 37,960. Signs and month names are the standard ones for the positions read; in this copy I read the totals on F47 to F50 (all 16) and the red steps on F50; the sign and month glyphs are not legible to me at 684 x 1350.

```
A. setup: primary S6 = (2,3,5,7,11,13), M = 30030; extension (17, 19); sisters and the lanes they guard: {34: [2], 57: [3], 115: [5], 203: [7], 341: [11], 481: [13], 584: [2]} | declared dependent register: 73, on sister 584 (584 / 2 = 292 = 4 x 73)
   readable by the fifth operator through one sister: {260: 584, 365: 584, 584: 584, 2920: 584, 18980: 584, 37960: 584}
   controls: {"distinct primary tuples": 30030, "T05 incompatible pair refused": true, "T08b single-tray step refused": true, "O8 foreign splice refused": true, "T03f off-by-one caught": "8486/8486", "oracle (transduction, boundary read)": "agree"}
   starting state 9.9.9.16.0 = 1364360: read 1 Ahau, 18 Kayab; place in the 584 count 136; winding over 30030 derived at this read only: 45
   page col step total | read: coefficient sign, year position, place in the 584 count from the start
   F46  1   236   236  |  3 Cib     9 Zac      236
   F46  2    90   326  |  2 Cimi    19 Muan    326
   F46  3   250   576  |  5 Cib     4 Yax      576
   F46  4     8   584  | 13 Kan     12 Yax       0
   F47  1   236   820  |  2 Ahau    3 Zotz     236
   F47  2    90   910  |  1 Oc      13 Mol     326
   F47  3   250  1160  |  4 Ahau    18 Uo      576
   F47  4     8  1168  | 12 Lamat   6 Zip        0
   F48  1   236  1404  |  1 Kan     2 Muan     236
   F48  2    90  1494  | 13 Ix      7 Pop      326
   F48  3   250  1744  |  3 Kan     17 Mac     576
   F48  4     8  1752  | 11 Eb      5 Kankin     0
   F49  1   236  1988  | 13 Lamat   16 Yaxkin  236
   F49  2    90  2078  | 12 Etznab  6 Ceh      326
   F49  3   250  2328  |  2 Lamat   11 Xul     576
   F49  4     8  2336  | 10 Cib     19 Xul       0
   F50  1   236  2572  | 12 Eb      15 Cumku   236
   F50  2    90  2662  | 11 Ik      0 Tzec     326
   F50  3   250  2912  |  1 Eb      10 Kayab   576
   F50  4     8  2920  |  9 Ahau    18 Kayab     0
   totals read by eye in this copy on F47 to F50 (820 ... 2920): all 16 equal the stepped totals: True
   13 rows of 2920: the sign stays Ahau, the coefficient moves by 8 each row, the 584 place returns each row: True; after 37960: 1 Ahau, 18 Kayab (the starting reading again: True)
   584 K - c = 0 (mod 260): gcd(584, 260) = 4, so c is a multiple of 4; K = (c / 4) x 61 (mod 65), 61 being the inverse of 146 mod 65
     4.12.8.0 = 33280 = 584 x 57 - 8 = 260 x 128: K mod 65 = 57; the K-read gives 57
     9.11.7.0 = 68900 = 584 x 118 - 12 = 260 x 265: K mod 65 = 53; the K-read gives 53
   1.5.14.4.0 = 185120 = 584 x 317 - 8 = 260 x 712: K mod 65 = 57; the K-read gives 57
```

## 3. Three long numbers of F24 as one K-read

The standard reading of F24 has three long numbers of the form 584 K - c that are whole numbers of 260 (the third and fourth lines from the bottom of the block above). In the machine's terms that is a lock (0 on the 260 tray) kept while a drift c is taken off, and the winding at which it can be done is read, not searched: gcd(584, 260) = 4, so c is 4, 8 or 12, and K = (c / 4) x 61 (mod 65), 61 being the inverse of 146 mod 65. The page's K are 57, 118 and 317: 57, 53 and 57 mod 65, which are 2 x 61, 3 x 61 and 2 x 61 mod 65. 65 is the number of 584s in 37,960. This is the same read as section 4: a reading that moves by a fixed step per lap, and the lap count at which it returns to 0 by one inverse. (EPIGRAPHIC for the three numbers, which I did not read from this copy; ARITHMETIC for the rest.)

## 4. The test on the Ramanujan work: the lock on lane 37, followed out

Section 6.13 of the main report read two digits of the winding that keeps lane 37 at 0 on Ramanujan's Table I constant (the numerator of B_32/32) as the weight winds: 7 on the shell 36, then 28 on the shell 1332. The third was written down before any run: 21, weight 1,072,544. Run:

```
B. low-digit arithmetic equals the fully formed integers of the earlier run at weights 284 and 37580: True
   lift 3: shell        49,284 | reading at 0:  3 | every lap moves it by 21 (evenly: True) | K-read: -3 x 21^-1 = 21 (mod 37) | all 37 candidates read: 0 only at [21] | weight 1,072,544 | 0.1 s
   lift 4: shell     1,823,508 | reading at 0: 36 | every lap moves it by 21 (evenly: True) | K-read: -36 x 21^-1 = 30 (mod 37) | all 37 candidates read: 0 only at [30] | weight 55,777,784 | 4.8 s
   lift 5: shell    67,469,796 | reading at 0: 27 | every lap moves it by 21 (evenly: True) | K-read: -27 x 21^-1 =  4 (mod 37) | all 37 candidates read: 0 only at [4] | weight 325,656,968 | 11.1 s
   lift 6: shell 2,496,382,452 | reading at 0: 13 | every lap moves it by 21 (evenly: True) | K-read: -13 x 21^-1 = 17 (mod 37) | read at j = [0, 1, 2, 16, 17, 18]: 0 at 17 only; the other candidates not read | weight 42,764,158,652 | 46.8 s
   lift 7: shell 92,366,150,724 | reading at 0:  9 | every lap moves it by 21 (evenly: True) | K-read: -9 x 21^-1 = 26 (mod 37) | read at j = [0, 1, 2, 25, 26, 27]: 0 at 26 only; the other candidates not read | weight 2,444,284,077,476 | 101.0 s
   winding digits, base 37, lift 1 upward: [7, 28, 21, 30, 4, 17, 26]
   weight at which lane 37 reads 0 8 digits deep on the numerator of B_w/w: 2,444,284,077,476 = 32 + 36 x (7 + 28 x 37^1 + 21 x 37^2 + 30 x 37^3 + 4 x 37^4 + 17 x 37^5 + 26 x 37^6)
```

- **One step, one read, at every lift.** At each of lifts 3 to 7 every lap of the shell moves the lane-37 reading by 21, and the winding is -(reading at 0) x 21^-1 (mod 37). The step did not change over seven lifts.
- **The written prediction held.** 21 at weight 1,072,544.
- **The front moves one digit per lift.** Below the active digit lane 37 reads 0 at every candidate; the active digit takes every value once across the 37 candidates and is 0 at exactly one.
- **The weight it locates has a digit at every lift.** 32 + 36 x (7 + 28 x 37 + 21 x 37^2 + 30 x 37^3 + 4 x 37^4 + 17 x 37^5 + 26 x 37^6 + ...).

## 5. Tension and friction, as tests

| Node | What presses | Test | Gate | Status |
|---|---|---|---|---|
| F1 | Lifts 6 and 7 were read at six candidates each, not all 37. | Read the other 31 at each (about 4 and 9 minutes of sums below 37^4). | 0 only at the K-read. | PENDING |
| F2 | From lift 3 on the low base-37 digits were kept through the multiplication instead of forming each power in full. | Compared with the fully formed integers at weights 284 and 37580. | Same digits. | PASS |
| F3 | The lock's shells are 36 x 37^t; the star tower from 36/37 has shells P(P + 1). They share the first lift only. | A source whose lock follows the star tower's own anchors (1333, then 1,775,557) would show the other tower. | A lock that deepens on tray 1333. | PENDING |
| F4 | The white thresholds are one choice. | Rerun the ledger at white mn >= 190 and >= 210 and count the side changes again. | The three runs still change side at every fold. | PASS on the three long runs at 190, 200 and 210 (16 of 16, 13 of 13, 9 of 9); F46 to F50 keeps one side at 190 and 200 and crosses once at 210; F1 to F24 is not stable (white_gradient_follow_out.md) |
| F5 | The two-page unit may be how the leaves fold as well as what is painted. Not a question for this note (his instruction: take it as intended). | None here. | - | SET ASIDE |
| F6 | The step 21 is read, not explained. | Find it from the readings of sigma on lane 37 alone, without Bernoulli numbers. | The same 21. | PENDING |
| F7 | The sky side of F46 to F50 (the placements themselves, against an ephemeris) and the natal-chart arithmetic were not run in this pass. | Station days from 9.9.9.16.0 and its later bases against computed inferior conjunctions; then the same read for any day. | Exact day offsets, tabulated. | RUN: the Venus pages against the sky in venus_table_against_sky.md; the natal chart in natal_houses_and_cusps_on_the_engine.md |

## 6. My choices, and how to undo them

| Choice | Why | Undo |
|---|---|---|
| Sister 584 beside the coverage six (34, 57, 115, 203, 341, 481) | 584 is the count F46 to F50 close on; with it every target the pages use is readable through one sister. | `Config(...)` in `d3_follow_the_front.py`. |
| Starting state 9.9.9.16.0 | The written starting state of F24 in the standard reading. | `BASE`. |
| White, red and beige thresholds, the interior ROI, the 24 x 12 grid | To measure the same thing on every page. | The constants at the top of `white_field.py`. |
| Page order from the video by matching frame centres | The video is his stitched order. | `video_order` in `white_field.py`; the order is in `video_order.json`. |
| Low digits kept through the multiplication from lift 3 | Forming powers with millions of digits 50,000 times over is not needed to read eight digits. | `low_sum_digits`. |

## 7. Files

- `follow_the_front_log.txt`: exact output of sections 2 to 4.
- `white_field_ledger.csv`: every page, in the connected order: class shares, white centre, row and column profiles, warmth left and right.
- `dresden_wdl11621_pdf24_F24.jpg` and five more (F46 to F50): the page images, unchanged, with `dresden_page_images_source.txt` (source and sha256).
- `ramanujan_cram_harness.zip`: now also `white_field.py` and `d3_follow_the_front.py`.
