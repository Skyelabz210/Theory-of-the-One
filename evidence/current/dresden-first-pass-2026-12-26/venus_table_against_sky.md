# Dresden Codex Venus pages (F24, F46 to F50) against the actual sky: the measured table

Scope: a tabulation, nothing argued for or against the Codex. Table side: exact integers (ARITHMETIC). Sky side: PyEphem baseline, IEEE 754 (MEASURED); every sky number below is PyEphem baseline. The station meanings and the F24 numbers are the standard reading handed to this run as fixed facts (EPIGRAPHIC); nothing here was read from the page images, and nothing here was stepped on the Safe Basis trays (section 2 of follow_the_front_report.md did that).

## Results first
- **Closest cycle start:** 10.5.6.4.0 (1,478,240) with C = 584285 falls on the day of the actual first morning appearance at the 5.5 rule (+1 at 4.5, -1 at 6.5), 4 days after inferior conjunction. With C = 584283 it falls 2 days before the actual first morning appearance.
- **The start written on F24,** 9.9.9.16.0 (1,364,360): with C = 584283 it falls 16 days before the actual first morning appearance, 15 days before inferior conjunction and 11 days before the actual last evening appearance; with C = 584285 the three numbers are 14, 13 and 9. On that day Venus had not yet left the evening sky.
- **Cycle-start station over the 65 cycles (C = 584283; add 2 for 584285):** from 9.9.9.16.0 the offset runs -18 to -10, middle -14, and the closing day (start + 37,960) sits at -12: the table moves 4 days later against the sky in 65 cycles (4/65 day per cycle). From 10.5.6.4.0 it runs -3 to 5, middle 1, closing day +4 (6/65 day per cycle).
- **The other three stations (middle offset, 5.5 rule):** from 9.9.9.16.0 with C = 584283: station 236 falls 41 days before the actual last morning appearance, station 326 on the day of the actual first evening appearance (range -5 to +5), station 576 13 days before the actual last evening appearance. From 10.5.6.4.0 with C = 584285: station 236 falls 24 days before the actual last morning appearance, station 326 17 days after the actual first evening appearance, station 576 4 days after the actual last evening appearance.
- **Actual intervals at this site (5.5 rule, middle of 386 cycles):** first to last morning 263 days, last morning to first evening 49, first to last evening 264, last evening to first morning 10; the table's steps are 236, 90, 250, 8. That difference in the split of the 584 is what the station offsets above measure.
- **65 actual synodic periods:** 37954 d 7 h 47 min from the inferior conjunction nearest 9.9.9.16.0 and 37954 d 0 h 6 min from the one nearest 10.5.6.4.0; 37,960 days is longer by 5 d 16 h 13 min and 5 d 23 h 54 min. Over all 322 starting conjunctions scanned the length runs from 37953 d 22 h 55 min to 37956 d 8 h 0 min.
- **C:** every C = 584285 offset is the C = 584283 offset plus 2 (checked on all 1,040 station rows). **Rule sensitivity:** going from 4.5 to 6.5 degrees moves the first-morning and last-evening offsets by about 1 day each way and the last-morning and first-evening offsets by about 4 to 5 days each way (columns 4.5 and 6.5 in block D).

## Results block (exact output of the run)
```text
VENUS PAGES F24, F46-F50 AGAINST THE SKY | table side: exact integers | sky side: PyEphem baseline (IEEE 754), ephem 4.2.1
offset = table day - actual event day, whole days (negative: the table day comes first). JDN = Maya day number + C.
arithmetic (exact): 9.9.9.16.0 = 1364360: True; 6.2.0 = 2200: True; 9.9.16.0.0 = 1366560 = 1364360 + 2200: True; 10.5.6.4.0 = 1478240 = 1364360 + 3 x 37960: True; 236 + 90 + 250 + 8 = 584: True; 37960 = 65 x 584 = 104 x 365 = 146 x 260: True
                    33280 = 57 x 584 - 8: True; 68900 = 118 x 584 - 12: True; 185120 = 317 x 584 - 8: True
sky scan (PyEphem baseline): JDN 1947143 (0618-12-27) to 2173225 (1237-12-19), Julian calendar; inferior conjunctions 387, superior 388, alternating: True; mean synodic period 583.9233 d
actual intervals, rule 4.5 deg, min/middle/max days over 386 cycles: first to last morning 262/268/273 [table 236]; last morning to first evening 34/40/48 [table 90]; first to last evening 259/269/274 [table 250]; last evening to first morning 3/8/14 [table 8]; cycles with first morning on or before last evening: 0
actual intervals, rule 5.5 deg, min/middle/max days over 386 cycles: first to last morning 256/263/268 [table 236]; last morning to first evening 43/49/57 [table 90]; first to last evening 254/264/269 [table 250]; last evening to first morning 4/10/16 [table 8]; cycles with first morning on or before last evening: 0
actual intervals, rule 6.5 deg, min/middle/max days over 386 cycles: first to last morning 250/258/262 [table 236]; last morning to first evening 52/57/66 [table 90]; first to last evening 249/258/263 [table 250]; last evening to first morning 6/11/17 [table 8]; cycles with first morning on or before last evening: 0
baseline self-checks: horizon-crossing root against ephem.next_rising on 300 mornings, largest difference 0.10 s; roots solved 51603, largest leftover altitude 0.00028 arcsec;
   integer Julian-calendar routine agrees with ephem on 5 days: True; conjunction instant, golden section against parabola vertex, largest difference 10.8 s;
   against the NASA GSFC transit catalog: inferior conjunctions with Venus within 0.30 deg of the Sun's centre in the scan: 7, catalog transits 667-1153: 7 (0667-11-23, 0789-05-24, 0797-05-22, 0910-11-23, 1032-05-24, 1040-05-22, 1153-11-23);
   instant in UT, PyEphem minus catalog, minutes: [-13, -8, -8, -3, 1, 2, 3]; least separation, PyEphem minus catalog, arcsec: ['2/5', '-3/10', '1/5', '-3/10', '-1/10', '-3/5', '2/5']; PyEphem's own delta T at those instants, s: [4109, 3050, 2982, 2131, 1415, 1376, 901]

C. BASES (PyEphem baseline). conj = base day - day of nearest inferior conjunction; le = base day - nearest actual last evening appearance (rule 5.5);
   fm = base day - nearest actual first morning appearance at rules 4.5/5.5/6.5
Maya day what                                | C=584283: JDN     Julian      conj    le fm             | C=584285: JDN     Julian      conj    le fm            
1364360  9.9.9.16.0 (F24 start)              |           1948643 0623-02-04   -15   -11 -15/-16/-17    |           1948645 0623-02-06   -13    -9 -13/-14/-15   
1366560  9.9.16.0.0 (start + 2200)           |           1950843 0629-02-12  -147  -140 -152/-153/-154 |           1950845 0629-02-14  -145  -138 -150/-151/-152
1397640  start + 33280 (57x584 - 8)          |           1981923 0714-03-18   -19   -14 -19/-20/-21    |           1981925 0714-03-20   -17   -12 -17/-18/-19   
1433260  start + 68900 (118x584 - 12)        |           2017543 0811-09-25   -15    -4 -18/-18/-19    |           2017545 0811-09-27   -13    -2 -16/-16/-17   
1549480  start + 185120 (317x584 - 8)        |           2133763 1129-12-04     4     8 0/-1/-1        |           2133765 1129-12-06     6    10 2/1/1         
1478240  10.5.6.4.0 (start + 3x37960)        |           2062523 0934-11-18     2     8 -1/-2/-3       |           2062525 0934-11-20     4    10 1/0/-1        
1397648  start + 57x584 (8 not taken off)    |           1981931 0714-03-26   -11    -6 -11/-12/-13    |           1981933 0714-03-28    -9    -4 -9/-10/-11    
1433272  start + 118x584 (12 not taken off)  |           2017555 0811-10-07    -3     8 -6/-6/-7       |           2017557 0811-10-09    -1    10 -4/-4/-5      
1549488  start + 317x584 (8 not taken off)   |           2133771 1129-12-12    12    16 8/7/7          |           2133773 1129-12-14    14    18 10/9/9        

D. 260 STATIONS per base and C (65 cycles x {0, 236, 326, 576}); min / middle / max offset, offset at cycle 0 (c0) and cycle 64 (c64), drift = (c64 - c0)/64 day per cycle
1364360 C=584283 |   0 first morning | 5.5:  -18  -14  -10  c0  -16  c64  -13  drift   3/64 | 4.5: -17/-13/-10 c0 -15 c64 -12 | 6.5: -19/-15/-11 c0 -17 c64 -14
1364360 C=584283 | 236 last morning  | 5.5:  -46  -41  -34  c0  -45  c64  -34  drift  11/64 | 4.5: -50/-46/-39 c0 -49 c64 -39 | 6.5: -41/-37/-29 c0 -41 c64 -29
1364360 C=584283 | 326 first evening | 5.5:   -5    0    5  c0   -4  c64    1  drift   5/64 | 4.5: -1/4/11 c0 0 c64 4 | 6.5: -9/-5/0 c0 -8 c64 -3
1364360 C=584283 | 576 last evening  | 5.5:  -19  -13   -4  c0   -8  c64  -14  drift  -3/32 | 4.5: -19/-14/-5 c0 -9 c64 -15 | 6.5: -18/-12/-3 c0 -7 c64 -14
1364360 C=584283 | closing day, start + 37960 (F50 last column, row 13): offset -12 at 5.5 (-11 at 4.5, -12 at 6.5); (c65 - c0)/65 = (-12 - (-16))/65 = 4/65 day per cycle
1364360 C=584285 |   0 first morning | 5.5:  -16  -12   -8  c0  -14  c64  -11  drift   3/64 | 4.5: -15/-11/-8 c0 -13 c64 -10 | 6.5: -17/-13/-9 c0 -15 c64 -12
1364360 C=584285 | 236 last morning  | 5.5:  -44  -39  -32  c0  -43  c64  -32  drift  11/64 | 4.5: -48/-44/-37 c0 -47 c64 -37 | 6.5: -39/-35/-27 c0 -39 c64 -27
1364360 C=584285 | 326 first evening | 5.5:   -3    2    7  c0   -2  c64    3  drift   5/64 | 4.5: 1/6/13 c0 2 c64 6 | 6.5: -7/-3/2 c0 -6 c64 -1
1364360 C=584285 | 576 last evening  | 5.5:  -17  -11   -2  c0   -6  c64  -12  drift  -3/32 | 4.5: -17/-12/-3 c0 -7 c64 -13 | 6.5: -16/-10/-1 c0 -5 c64 -12
1364360 C=584285 | closing day, start + 37960 (F50 last column, row 13): offset -10 at 5.5 (-9 at 4.5, -10 at 6.5); (c65 - c0)/65 = (-10 - (-14))/65 = 4/65 day per cycle
1478240 C=584283 |   0 first morning | 5.5:   -3    1    5  c0   -2  c64    5  drift   7/64 | 4.5: -2/2/5 c0 -1 c64 5 | 6.5: -3/0/4 c0 -3 c64 4
1478240 C=584283 | 236 last morning  | 5.5:  -30  -26  -20  c0  -30  c64  -25  drift   5/64 | 4.5: -34/-30/-25 c0 -33 c64 -29 | 6.5: -26/-22/-14 c0 -26 c64 -21
1478240 C=584283 | 326 first evening | 5.5:   11   15   20  c0   15  c64   17  drift   1/32 | 4.5: 15/20/26 c0 20 c64 21 | 6.5: 7/11/15 c0 9 c64 13
1478240 C=584283 | 576 last evening  | 5.5:   -4    2   10  c0    1  c64   10  drift   9/64 | 4.5: -5/1/9 c0 0 c64 9 | 6.5: -3/2/11 c0 1 c64 11
1478240 C=584283 | closing day, start + 37960 (F50 last column, row 13): offset 4 at 5.5 (5 at 4.5, 4 at 6.5); (c65 - c0)/65 = (4 - (-2))/65 = 6/65 day per cycle
1478240 C=584285 |   0 first morning | 5.5:   -1    3    7  c0    0  c64    7  drift   7/64 | 4.5: 0/4/7 c0 1 c64 7 | 6.5: -1/2/6 c0 -1 c64 6
1478240 C=584285 | 236 last morning  | 5.5:  -28  -24  -18  c0  -28  c64  -23  drift   5/64 | 4.5: -32/-28/-23 c0 -31 c64 -27 | 6.5: -24/-20/-12 c0 -24 c64 -19
1478240 C=584285 | 326 first evening | 5.5:   13   17   22  c0   17  c64   19  drift   1/32 | 4.5: 17/22/28 c0 22 c64 23 | 6.5: 9/13/17 c0 11 c64 15
1478240 C=584285 | 576 last evening  | 5.5:   -2    4   12  c0    3  c64   12  drift   9/64 | 4.5: -3/3/11 c0 2 c64 11 | 6.5: -1/4/13 c0 3 c64 13
1478240 C=584285 | closing day, start + 37960 (F50 last column, row 13): offset 6 at 5.5 (7 at 4.5, 6 at 6.5); (c65 - c0)/65 = (6 - (0))/65 = 6/65 day per cycle
every C=584285 offset equals the C=584283 offset + 2: True | control: table moved by +1 day moves all 1040 offsets by +1: True

E. 65 CONSECUTIVE SYNODIC PERIODS, inferior conjunction to inferior conjunction (PyEphem baseline, to the minute), against 37960 days
1364360  9.9.9.16.0 (F24 start)              both C | from JD 1948658.61 (0623-02-19) to JD 1986612.93 (0727-01-19) | 37954 d 7 h 47 min | 37960 d is longer by 5 d 16 h 13 min
1366560  9.9.16.0.0 (start + 2200)           both C | from JD 1950990.11 (0629-07-09) to JD 1988946.12 (0733-06-09) | 37956 d 0 h 10 min | 37960 d is longer by 3 d 23 h 50 min
1397640  start + 33280 (57x584 - 8)          both C | from JD 1981941.77 (0714-04-06) to JD 2019897.10 (0818-03-06) | 37955 d 8 h 0 min | 37960 d is longer by 4 d 16 h 0 min
1433260  start + 68900 (118x584 - 12)        both C | from JD 2017558.10 (0811-10-10) to JD 2055512.14 (0915-09-08) | 37954 d 0 h 57 min | 37960 d is longer by 5 d 23 h 3 min
1549480  start + 185120 (317x584 - 8)        both C | from JD 2133759.73 (1129-11-30) to JD 2171713.78 (1233-10-30) | 37954 d 1 h 18 min | 37960 d is longer by 5 d 22 h 42 min
1478240  10.5.6.4.0 (start + 3x37960)        both C | from JD 2062521.03 (0934-11-16) to JD 2100475.03 (1038-10-15) | 37954 d 0 h 6 min | 37960 d is longer by 5 d 23 h 54 min
all 322 starting conjunctions in the scan: shortest 37953 d 22 h 55 min, longest 37956 d 8 h 0 min

F. cycle start against actual first morning appearance at rule 5.5, closest first: 1478240 C=584285: 0; 1549480 C=584283: -1; 1549480 C=584285: 1; 1478240 C=584283: -2; 1364360 C=584285: -14; 1364360 C=584283: -16; 1433260 C=584285: -16; 1397640 C=584285: -18; 1433260 C=584283: -18; 1397640 C=584283: -20; 1366560 C=584285: -151; 1366560 C=584283: -153
csv: venus_table_against_sky.csv, 1062 rows, sha256 32b6f7f3521fbdc744ea96fdee94b9e1c2ed8e1c632168f9bf3c40ba258edf6e
```

## F. Which base, which C, and what the three long numbers do
Closest to the actual first morning appearance at the 5.5 rule: 10.5.6.4.0 with C = 584285 (0), then start + 185,120 (-1 with C = 584283, +1 with 584285), then 10.5.6.4.0 with C = 584283 (-2); the written start 9.9.9.16.0 is at -16 / -14. The three long numbers, with C = 584283 (add 2 for 584285): after 57 cycles of 584 the day sits at -12 (the table has moved +4 days against the sky from the start's -16) and taking off the 8 puts it at -20; after 118 cycles it sits at -6 (moved +10) and taking off the 12 puts it at -18; after 317 cycles it sits at +7 (moved +23) and taking off the 8 puts it at -1. So the first two long numbers bring the day back to within 4 and 2 days of where the written start itself sits (about two weeks before inferior conjunction, Venus still in the evening sky), and the third puts the day within 1 day of the actual first morning appearance under either C.

## Choices made by the agent
| Choice | What was used | How to undo it |
|---|---|---|
| Observer | Chichen Itza, 20.683 N, 88.569 W, elevation 0, pressure 0 (no refraction) | change BASELINE_SITE |
| Visibility rule | a morning counts if the centre of Venus crosses the geometric horizon upward while the Sun's centre is at least 5.5 degrees below it; an evening counts if Venus crosses it downward under the same condition; 4.5 and 6.5 run beside it; no brightness or haze model | change RULES |
| Day | local mean civil day, midnight to midnight at 88.569 W: an instant JD (UT) belongs to JDN floor(JD + 0.5 - 88.569/360); the morning is local 0 to 12 h, the evening local 12 to 24 h of that day | change baseline_ieee754_local_day |
| Conjunction | instant of least geocentric Sun to Venus separation; inferior when Venus is nearer than 1 AU | - |
| The four events | first morning: first qualifying morning from 30 days before inferior conjunction; last evening: last qualifying evening up to 30 days after it; last morning: last qualifying morning on or before the day of superior conjunction; first evening: first on or after it | - |
| Nearest event, middle value | nearest = least whole-day distance to an event of the station's kind; middle = 33rd of the 65 sorted offsets | - |
| Where floats live | only in functions named baseline_ieee754_*; that a sky comparison needs an IEEE 754 baseline is my reading, and Anthony may rule otherwise | - |
| Rows added beyond the brief | closing day (start + 37,960); the three multiples of 584 without their 8 or 12; the `le` column; the NASA transit cross-check | drop them |

## Open items, written as tests
- Second ephemeris: recompute the 387 inferior conjunctions and the four event days with JPL DE441. Pass: least separations within 2 arcsec, instants within 2 minutes on one common clock, every event day within 1. Evidence so far, at the 7 transits in the scan: least separation agrees with the NASA catalog to within 3/5 arcsec; the instants in UT differ by -13 to +3 minutes, sliding smoothly with the date. My reading of that slide: two different Earth-rotation (delta T) tables, since a position difference would also move the separations; the catalog page does not state its delta T, so this is untested. A clock difference of that size changes a day assignment only for an event within 13 minutes of local midnight, and the appearance events are at dawn and dusk. Not run: no second ephemeris on this machine and packages were not to be changed.
- Visibility model: replace the fixed sun-depression rule with a brightness and extinction model. Pass: each station's middle offset stays inside its 4.5 to 6.5 band in block D. Not run.
- Site: repeat at Copan, Tikal and Mayapan. Pass: no middle offset moves by more than 1 day. Not run.
- Day boundary: count the day from sunset or from sunrise instead of midnight. Pass: no offset moves by more than 1 day. Not run.

## Not done
- The 9,100 on F24: no base was asked for it, so it has no row. The ring-number base 9.9.16.0.0 has a row; it sits 147 days from the nearest inferior conjunction (2,200 = 3 x 584 + 448).
- Station totals and signs were not re-read from the page images; this run takes the standard reading as given.

## Files
- `venus_table_against_sky.csv`: 1062 rows; part D = one row per C x base x cycle x station (1,040), D_close = closing day (4), C and C_uncorrected = the base rows (18). Columns: table_maya_day, table_jdn, actual_event_jdn and offset_days (5.5 rule), the same for 4.5 and 6.5, days from inferior conjunction and from last evening appearance, page, column, row. sha256 32b6f7f3521fbdc744ea96fdee94b9e1c2ed8e1c632168f9bf3c40ba258edf6e
- Transit catalog used for the cross-check: NASA GSFC, Six Millennium Catalog of Venus Transits, https://eclipse.gsfc.nasa.gov/transit/catalog/VenusCatalog.html
