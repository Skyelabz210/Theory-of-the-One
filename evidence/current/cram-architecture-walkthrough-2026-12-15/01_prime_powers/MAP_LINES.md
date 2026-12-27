# Lines in the "CRAM architecture map" to bring in line with his answer

Date: 2026-12-15, revised after his answer of 12:20 PM Central. The map is at revision 4, unchanged since 2026-12-14. I wrote these lines in the map; they are my wording, not his. Nothing in the map has been edited. The replacements below are ready and wait for his word.

His answer, in his words (2026-12-15): "We don't do it because it breaks the architecture those things they break the reverse ability of the compute eliminates our ability to breaks all downstream processes like transduction, which is lane to lane carry events which allows computing on the CRT trays in residue form, not restricted to lane independence while retaining the benefits that lane independence provide".

Also his (2026-12-15): "Why would anybody want to bring Primality back when I've already reduced it to coprimality in the primary and arbitrary module in all downstream and phase lock trays?"

## The five lines

### M1. Part 1, layer 7 (sister trays), the "Does" line
Now: "Does: lets any modulus act as a reading beside the fixed primary, prime powers and shared factors included. A sister that shares a factor d with M must agree with the primary mod d, and then reads K at resolution A/d."
What it puts back: a condition on a downstream tray ("must agree"), in my words.
Replace with: "Does: a sister tray, phase-locked to the primary, holds its own true reading of the same source and takes any modulus. Coprimality lives in the primary, so nothing is asked of the sister: no primality and no coprimality test. Your words (2026-12-15): 'coprimality in the primary and arbitrary module in all downstream and phase lock trays'. In the record: 'Additional sister trays may use arbitrary positive moduli.' (FIXED_PRIMARY_SISTER_TRAYS_2026-11-17.md:11)."

### M2. Part 5, row X14 (Fermat inverses)
Now: rule column "Euclid only (your rule; 2026-12-12)"; conversion column "Extended Euclid. Your check: a^(m−2) inverts 6 of 42 units mod 49".
What it puts back: a computed inverse as the conversion, credited to him. I cannot show his words for "Euclid only", and the Cram December notes record his statement under 2026-12-13, not 2026-12-12.
Replace with: rule column "Fermat inversion is not used: it breaks the reversibility of the compute (your answer, 2026-12-15; recorded 2026-12-13: 'just avoid prime powers and Fermat inversion altogether'). The inverse is free through the Safe Basis."; conversion column "Read the inverse off the construction: −1 on the adjacent tray, −c on a star tray (manufactured.rs:222; A2_GATES.md:93). Your check: a^(m−2) inverts 6 of 42 units mod 49. Run of 2026-12-15: on tray 484 the power sends 220 units onto 55 values and undoes itself for 1 of them."

### M3. Part 5, row X28 (prime powers)
Now: "Prime powers in the compute path | Fluid mod-pʷ charts used as compute lanes | Your decision of 2026-12-12 | Keep prime powers as sister readings and certificates (first point of tension below)".
What it puts back: the second half, "as sister readings and certificates", is my wording. The date is the notes' 2026-12-09 and 2026-12-13, not 2026-12-12.
Replace with: "Prime-power lanes inside a fused division | NS-3D-solver cram_div.rs and cram_div_ext.rs (2^31, 5^9); NINE65 composite_division.rs (2^63·7^22, 5^25); the truncating division by 2^30 in ns3d_n32.rs | Recorded as yours, 2026-12-09: 'Prime powers p^k (k>1) stay out of the native compute path because their zero divisors break CLASS-F reversibility and A2 uniformity.' | The tray step of 2026-12-11: each public divisor is its public inverse on the tray. Run of 2026-12-15: the fused division drops 30 bits each time; on the six trays every fiber is 1."

### M4. "Points of tension for your mark-up", first point
Now: "Prime powers. On 2026-12-12 you ruled out CLASS-P and said to avoid prime powers and Fermat inversion entirely. The winding engine admits a sister of any modulus, 121 and 11⁶ included, and the fluid papers work in mod-pʷ charts. My reading: no prime powers in the native compute path, and prime-power sisters as readings. One line from you settles it."
What it puts back: a reading of mine offered in place of his reason.
Replace with: "Prime powers, Fermat inversion, Garner, mixed radix and DynCRT. Your answer (2026-12-15): they are not used because they break the reversibility of the compute and the downstream processes, transduction first. Your arrow tests are the record of how that was tested. The trace of 2026-12-15 measures each of the five the same way, by exact fiber counts, and lists each place in the code and the paperwork where one of them sits, with its date and its conversion. The sentence that stood here before was my wording and is withdrawn."

### M5. Part 1, layer 9 (star lift and the tower), the "State" line
Now: "... Stated: Theorem 2 (“Conditional theorem proved here”) and the doubling tower, which is in the canon log and not yet in a repo. ..."
What needs correcting: the tower is in a repo. My line understated his record.
Replace the clause with: "the doubling tower, which is in the canon log (T34) and in NINE65 code since 2026-08-10 (cram_anchor.rs, AnchorFamily::telescoping, gated in tests/cram_gates.rs; written in i128 words, so the compiled copy holds depth 4 from 36). Exact run of 2026-12-15 in unbounded integers: 18 rungs from 36 to a 1,360,517-bit modulus and 17 rungs from the Safe Basis to 1,949,584 bits, every rung read flat by one subtraction, all exact."

## A walk-through section to add at the end of the map (first item)

**Walk-through ledger. Item 1: prime powers, Fermat inversion, Garner, mixed radix, DynCRT (2026-12-15)**

Your answer: they are not used because they break the architecture. They break the reversibility of the compute and the downstream processes such as transduction, the lane-to-lane carry events that let the trays compute in residue form beyond lane independence while keeping what independence gives. Your arrow files are the test record.

Measured your way, by exact fiber counts (189 exact checks, 0 mismatches): the fuse over 4 laps of the Safe Basis has 30,030 images with every fiber exactly 4, and the six residues with the adjacent tray have 120,120 images with every fiber 1; the fused value loses the carry in 50,035 of 100,000 sums and the adjacent tray reads it in all 100,000; mixed-radix digits make a lane wait in 15,015 of 30,030 steps and the trays in none; the Fermat power sends the 220 units of tray 484 onto 55 values; the fused fluid division drops 30 bits each time and the six trays drop none; the heat step unfolds 200 of 200 states with adj(H) and 0 of 200 with the Fermat pivot on trays 8, 121, 169, 1147 and 30031.

Implementation choices found (each is a choice in one file): i128 words in the compiled tower (depth 4 from 36); one window [0, M·A) in cram-substrate and in TransductionMap::apply; a scalar rank still formed inside TransductionMap, in the file's own words "an integration gap"; a winding kept as stored state in three structs; stored tables.

Proved identities: adjacency gives coprimality and the inverse −1 with no test; the carry into K is 0 or 1 and fires at r = M−1; X mod b = (r mod b + (K mod b)(M mod b)) mod b for every b; dropping K over L laps makes every fiber exactly L; star trays are closed under products and powers; tower trays generate themselves.

Where the five sit in the code, with dates: Garner and mixed-radix routines at 8 places (one runs every fluid step on main); Fermat powers at 5 places in NINE65 and 28 lines in the fluid workspace; DynCRT (2026-07-27); prime-power lanes in two fused divisions; 12 places that ask for a prime. Each has its conversion in your own record. Full list: walkthrough/01_prime_powers/CODE_TRACE.md.
