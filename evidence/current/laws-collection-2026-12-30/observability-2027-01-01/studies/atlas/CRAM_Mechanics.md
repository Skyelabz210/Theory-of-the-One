# CRAM | Dresden instruction atlas

## Run the machine

Open **CRAM_Atlas.html** locally. Choose **Build F31**. The machine pauses after 147 circuits. Press **Step** three times. The three registers reach **11,310 · 10,244 · 6,900**. Select P31 on the same face and press Finish to load the large input directly. ALT31 reaches the same triple by a third calculation.

Choose **Reach 10 Ben**. The first 13 instructions have run. Press Step eight times to watch the next row enter F26. Each further eight steps selects F27, F28 and F25. **Compare rows** opens the alternative calculation and the comparison table. **Replay entire route** resets the demonstration, visits all 78 positions and executes each shared record once. Use the face selector to examine the completed records. Flip changes the physical side without advancing an arithmetic state.

This is a working reconstruction of numerical operations from published readings, the project notes and explicit design choices. The face index covers the manuscript end to end. It does not supply a translation of every glyph, an independent facsimile transcription of every numeral or a uniquely recovered ancient program. A record may be an interval list, a single operand, a reconstructed sequence or a test that links tables. The record count includes alternatives.

## The F31 connection

Förstemann gives the number **2,804,100** on F31 and proposes both decompositions below [F, discussion of F31a]. Vail and Looper give four rows beginning at 10 Ben, 10 Etznab, 10 Akbal and 10 Lamat in the middle register of F31–35. They interpret the row starts as 13 years apart [L, pp. 128–129]. My contribution is to implement a common calculation for those two observations.

The seven visible gaps in each row are 9, 9, 9, 2, 4, 9 and 4. Their total is 46. Close with 19 for a short row of 65. Close with 4,699 for a row of 4,745. Those two closing instructions are derived. Both schedules reproduce the same edited 32 labels. For the third start the editors give 10 in place of a written 11. Retaining 11 at that position gives 31 matches. Other positions in the comparison follow the edited table.

| Row | Bearer | Short start | Lifted start | Difference | Short H | Lifted H |
|---|---|---:|---:|---:|---:|---:|
| 1 | Ben | 0 | 0 | 0 | 0 | 0 |
| 2 | Etznab | 65 | 4,745 | 4,680 | 65 | 0 |
| 3 | Akbal | 130 | 9,490 | 9,360 | 130 | 0 |
| 4 | Lamat | 195 | 14,235 | **14,040** | 195 | 0 |

The stride satisfying both +65 modulo 260 and zero modulo 365 is uniquely 4,745 modulo 18,980. Its four passes give 18,980. Write D = 4,745 − 65 = 4,680. The fourth row starts three such differences away. The two published decompositions become

    2,804,100 = 147 × 18,980 + 3 × D
              = 200 × 14,040 − 3,900.

The row test is selective. Of the four differences in the table, only 14,040 equals the remainder of this operand modulo 18,980. This selects **Lamat within this comparison**, without assigning the large number itself the day name Lamat. The latter would confuse an offset with an absolute date.

The test also expands the calculation down to individual movements. Start from each integer from −300 through +300. Execute the entire lifted four-row list 147 times, then its first 24 instructions, then undo the first 24 short instructions in reverse order. For both the two- and three-register machines the resulting states agree with direct addition and the second formula. This is a check on composition. The decomposition was already in the commentary, so this is an in-sample connection.

## What the extra state carries

D leaves the 260 and 780 outputs unchanged. It is the smallest positive multiple of 780 that advances the 584 output by eight. It moves E, the 11,960 output, by 9 × 520. Repeated shifts have orders 73 and 23 respectively. Every pair of phases occurs exactly once over 1,679 steps. In S modulo 13,432 the same shifts visit every value with the initial remainder modulo eight.

Within this projected path the following three instructions recover the relative step index from output differences alone.

    a = −2 × ΔE mod 23
    b = 64 × ΔV mod 73
    j = (438 × a + 1,242 × b) mod 1,679

The first coefficient follows from 4,680 ≡ 11 modulo 23. The second inverts eight modulo 73. The last weights are one on their selected modulus and zero on the other. Six primary lanes suffice alongside the original sister. No quotient accumulator is needed. Use the recovered index only for the projected path. After 1,679 shifts S repeats while other registers can differ. A displacement of 1,560 passes the projected checks and fails the extended 4,680 check. This is a concrete test of what the extra register buys.

Another connection is **4 × 1,820 + D = 11,960**. The 7,280 subtotal comes from the F69–73 progression. The same subtotal is 7,200 + 21 + 59 in a tentative F24 reading. The first construction works even if the 59 reading changes. The two paths remain separate in JOIN and H24.

## Physical address, program address and data state

| Traversal | Machine use | What to inspect |
|---|---|---|
| F1–23 | Repeat an interval word from a sign and numeral. Index an optional outcome at each stop. | A01–A52 with separate A10 and A29 starts. A01, A02 and A34 have no numerical program. |
| F24 → F46–50 | Select parameters and execute a four-interval word, five passes per traversal. | V0 and V1 meet at each of the thirteen multiples of 2,920. Correction constants remain separate. |
| F51–58 | Separate an intended return from an edited interval stream. | E0 and E1. The order is F53a–58a then F51b–58b. |
| F58–60 | Switch to a 78-step table. Retain the scene as a read-only record. | M1, M19, R60. |
| Unnumbered → F61–64 | Load six-place numbers into independent channels, compare reference operands, step by 91. | S61, S62, REF and Q91. Three inputs also occur in the earlier-numbered F31 group. |
| F65–69 | Exchange the order of two 91-unit lists. | AB and BA synchronize at positions 13 and 26 only when comparing equal instruction indices. BAalt retains an editorial reordering. |
| F69–73 | Read the fifth serpent, two scale ladders and a 28-group layout. | S69 alternatives, 54 → 702 → 14,040 and 65 → 1,820 → 7,280 → 109,200. |
| F74 → F25–28 | Detect a boundary, use a four-way selector and retain the numeral channel. | FLOOD, SEAM, Y52, Y4, Y13, LINK. |
| Three unnumbered faces → F29–45 | Run upper, middle and lower tracks separately. | U, B, D, ROW, LIFT, P31, BUILD31, M2 and M3. The last numbered face is F45. |

See CRAM_Face_Map.csv for every face and programs.csv for the instruction words. A location identifies the span of a table. Exact within-page positions are given only where available. Scan indices use the supplied scan convention. The fold map uses zero-based position i and opposite position 77 − i [K, R]. In particular F46 faces F74 and F24 faces F25. This physical relation does not itself issue an instruction.

The replay models independent contexts. A shared record runs when first encountered. It remains accessible at later faces. This prevents a repeated operand from being added just because the text spans several pages. LINK is a specific continuous execution across sections. A single running sum of all records would include alternative readings and unrelated origins.

## Boundary and conditional dispatch

The F70C numerical input 10.17.13.12.12 gives 1,567,332. In the chosen origin subtract 18 for 1 Pop. The shifted input has residues (5,754, 9,202, 1,314). The written terminal 9 Ix and calculated 4 Eb differ [G]. The 122 interval connects them. We retain the numerical hypothesis with an explicit origin shift.

| Operation | H modulo 365 | Output | Dispatch |
|---|---:|---|---|
| Load shifted F70C | 4 | 4 Eb | Disabled |
| Add 1,820 | 364 | 4 Eb | Disabled |
| Add one | 0 | 5 Ben | F25 |
| Add eleven blocks of 1,460 | 0 | 10 Ben | F25 |
| Add 4,745 three successive times | 0 at each stop | 10 Etznab, 10 Akbal, 10 Lamat | F26, F27, F28 |
| Add 4,745 once more | 0 | 10 Ben | F25 |

This path treats 5 Ben as a model output. The 44 annual steps from 5 Ben to 10 Ben are the unique solution in 0 through 51 that retains the bearer and advances the numeral by five. They also retain the modulo-11 reading. With H = 0, compute q = (E − H) mod 52 and select F[25 + ((q + 1) mod 4)]. The +1 calibrates the chosen origin. All 18,980 positions were tested. Exactly 52 enabled the selector, thirteen per face. The sign before each boundary agreed with Eb, Kaban, Ik or Manik in the relevant row.

The two independent controls are 13 and 40 annual steps. The first advances the bearer while holding the numeral. The second advances the numeral while holding the bearer. Together they move 53 annual steps. The resulting 52-address reading agrees with one step while the 584 output differs by 292. That extra half-turn remains available to distinguish two execution histories. Closing both takes 37,960.

The hand, staff and carrying-frame motifs are candidate cues for transfer. The four upper-register signatures and the proposed sky-field permutation 2, 3, 4, 1 are annotations from the supplied work. The five F74 text columns remain separate. No glyph identity or staff instruction was inferred by forcing the arithmetic to match. No unique routing from those five columns was recovered.

## Cross-checks and unresolved readings

- **Opening tables.** The compiler compared 1,300 positions with numeric encodings of Barnhart’s published computations [B]. Where a numeral is missing, only its sign is checked. The original comparison retains 1,289 matches and eleven differences. The same publication supplies most of the steps and targets, so this measures internal consistency.
- **F10b.** Barnhart discusses the reported 22 + 22, Förstemann’s 26 + 26 and Thompson’s 29 + 23. The first lacks a 52 return. At the middle position the second fits all five numerals and the third fits all five signs. To reproduce both requires a displacement of zero modulo 13 and nine modulo 20. Its least nonnegative solution is 169. SPLIT19 adds 169 then subtracts 117. It fits all five pairs and closes at 52. This signed construction is a design experiment. No positive first interval within 52 can fit both.
- **F10c–11c.** The five leading A29a labels agree after a one-row cyclic displacement. The 25 other positions agree without it. The raw differences remain in opening_comparison.csv. F18a–19a retains one unresolved discrepancy, 12 Men versus computed 12 Ben.
- **F22a–23a, F43b–45b and F58–59.** Two passes of 39 agree with one pass of 78 at all ten boundaries after aligning the origins. The internal intervals differ. The relative position 702 also equals 18 × 39, 9 × 78 and 13 × 54. Morales lists 702 on F44 [M]. The 2,340 schedule in the lower register of F30–33 is half of D.
- **F51–58.** The first edited block generates all 69 cumulative entries when repeated three times, including the last 46. Eighteen entries have an editorial mark on a total or interval. The resulting 11,958 differs from 11,960 by two. Both values remain available. No automatic correction was inserted [F, E].
- **F32a–39a.** The restored 18 movements give 208. An additional 52 would close 260. Its position and existence are unresolved.
- **F69.** Keep the black terminal digit 8 and 9 alternatives separate. The higher places follow the historical commentary. The published descriptions differ [F, M].

## Register design and checks

Primary lanes remain 2, 3, 5, 7, 11, 13. The bounded base state is R modulo 30,030 and S modulo 13,432. Require equality modulo two. The joint width is 201,681,480. The reduced sister width is 6,716. The gcd of 30,030 and 260 is 130. A movement of 1,820 changes only the 3 and 11 primary readings, by two and five respectively.

For a target t, a read is possible from the pair for all sources exactly when t divides the joint width. Otherwise adding that width leaves the inputs unchanged while moving the desired read. Applying a fixed instruction is still possible. Snapshot recovery requires additional state.

| Target | Distinguishable positions needed beyond the original pair |
|---|---:|
| 208 or 7,280 | 2 |
| 2,340 or 4,680 | 3 |
| 702 or 14,040 | 9 |
| 109,200 | 10 |

To cover 7,280, 14,040 and 109,200 together, a single additional sister must include the full missing prime powers 16, 27 and 25. Their product **10,800** is minimal for this target set. This is an engineering choice. It is a composite observer sharing factors, never a new primary lane. With B modulo 10,800 require R ≡ B modulo 30 and S ≡ B modulo 8. The joint width increases by 90 to 18,151,333,200. A missing B cannot be restored from an old two-register snapshot alone. Use a shared input or a fresh observation.

Each supported port uses three fixed integer weights. Their sum is one modulo the target and each weight annihilates its own register modulus. Thus the output is independent of the representative chosen. The tests verify both properties for all 40 ports. Unsupported ports raise an error. For example 11,958 is an executable span, not a supported position read. Six-place inputs use weighted digit additions. Inverse steps subtract the same operands. Multiply-add keeps the controls available. There is no stored source or winding accumulator. Program counters address a finite word. The test oracle uses full integers separately.

## Reproduction

From the extracted folder, use Python 3.10 or later with assertions enabled. Node.js is needed only for the interface cross-check. No third-party packages are needed.

    python build.py
    python route.py
    python cram.py BUILD31
    python cram.py P31 --state 0 0 0
    python cram.py LINK --state 5754 9202 1314
    node ui_check.cjs

The Python build regenerates the atlas, traces, comparisons and checks.json. The interface check executes the embedded JavaScript against a small simulated document and compares all 3,143 instruction states with Python. It also checks all 78 flips. Browser layout was not visually tested. The language implementations share the compiled program data. Neither can authenticate the other’s source transcription. This standalone implementation has no connection to a production CRAM event stream.

## Reading key

- K · [Kettunen and Helmke, introduction to Maya hieroglyphs, fig. 13](https://www.wayeb.org/wp-content/uploads/2025/11/Kettunen_Helmke_2025_WH_English_20th_ed.pdf#page=42) and R · [Reddick, manuscript reconstruction, fig. 5](https://www.mesoweb.com/articles/Reddick/Dresden.pdf#page=7).
- [SLUB manuscript overview](https://www.slub-dresden.de/en/explore/manuscripts/the-dresden-maya-codex/content) and [FAMSI facsimile index](https://www.famsi.org/mayawriting/codices/dresden.html).
- B · [Edwin Barnhart, The First Twenty-Three Pages of the Dresden Codex](https://mayaexploration.com/pdf/DresdenCodex1-23.pdf). Use almanac numbers in the program keys. Optional outcome tags are broad categories extracted when the number of identified entries agrees with the word length. They do not control execution.
- F · [Ernst Förstemann, Commentary on the Maya Manuscript in the Royal Public Library of Dresden](https://book.wiki/full-en/pg43519.html). Use the face and register headings. This older edition includes proposed repairs, particularly in F24, F32–39, F51–58 and F61–73. An Edition label records the selected publication’s numerical scheme and can include prior editorial normalizations.
- L · [Vail and Looper, World Renewal Rituals, especially pp. 128–129](https://revistas-filologicas.unam.mx/estudios-cultura-maya/index.php/ecm/article/download/135/136/136#page=8).
- G · [Grofe, Serpent Series, F70C](https://www.mayaexploration.org/pdf/Serpent%20Series-Grofe2007.pdf#page=283) and [figure 5.51](https://www.mayaexploration.org/pdf/Serpent%20Series-Grofe2007.pdf#page=326).
- M · [Morales, Mars, Moon and Maya, including the F44 comparison](https://journalofmathematicsandculture.wordpress.com/wp-content/uploads/2018/12/FINAL-Cycles-Mars-Moon-and-Maya-Morales-Dec-2018.pdf#page=14).
- V · [Venus intervals](https://classic.scielo.org.mx/scielo.php?pid=S0185-25742010000100002&script=sci_arttext). E · [Lunar-table interpretation](https://estudioslatinoamericanos.pl/index.php/estudios/article/download/373/288/#page=6).
- U · Supplied CRAM notes and derived project hypotheses. Model records specify new operations or connections. None of the modern register names, width choices or test-program names are asserted to be Maya labels.
