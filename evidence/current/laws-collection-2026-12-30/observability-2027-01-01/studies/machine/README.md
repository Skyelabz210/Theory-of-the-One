# CRAM fold and carry engine

A computational model developed from the supplied Dresden analysis. This standalone C++17 implementation keeps two bounded arithmetic registers. An optional physical address selects a manuscript face. The arithmetic and routing clocks are independent. No rule equating a leaf to a fixed number of ticks is required.

## Reproduce

Open CRAM_Fold_Engine.html in a modern browser for an offline demonstration. Use the block, tick and stride buttons in that order. The displayed rank is a projection of the live input. Only an independently sourced reference can detect a false rank.

Run the tests in a working copy using a C++17 compiler, Python 3.9 or later and a POSIX shell. Node is optional for testing the demo. The test runner regenerates CSV and JSON outputs.

    sh run.sh
    node verify_ui.cjs
    c++ -O3 -std=c++17 replay.cpp -o replay
    ./replay 5754 9202

The C++ header is the reusable arithmetic implementation. The count in the test loop, the Long Count conversion and integer quotients in the independent verification code are test oracles. They are absent from the engine datapath. JavaScript uses BigInt for the register arithmetic. The demo uses ordinary numbers for display and interface geometry.

## Why 13,432 is the minimum single sister

Write M = 30,030 and A = 13,432. The supplied primary targets have joint width L = 873,080 = 8 × 5 × 13 × 23 × 73. The 780 and 1,820 ports extend this by factors 3 and 7 to T = 18,334,680. Both new factors already occur in M.

To read a target t on every integer from M and a single sister a, t must divide lcm(M,a). Otherwise 0 and lcm(M,a) are indistinguishable sources with different target values. Sufficiency follows by reduction of compatible congruences. M contains only one factor of 2 and lacks 23 and 73. Thus a must include the whole factor 8 and both 23 and 73. The smallest possible single sister is A = 8 × 23 × 73 = 584 × 23. It is a composite observation sharing parity with M. It is not a new primary lane or a coprime carried register.

There are P = lcm(M,A) = 201,681,480 compatible states. A contributes 6,716 choices at each fixed M reading. The full scalar period is a proof parameter only. State stores r and s. Ingest rejects out-of-range or parity-incompatible pairs. The caller must supply readings with a shared origin and source. Compatibility does not establish provenance.

## Direct parallel readout

For each target t divide its factors between b = gcd(t,A) and c = t/b. For these targets c divides M and is coprime to b. Choose w = 0 modulo b and w = 1 modulo c. Then y = s + w(r − s) modulo t agrees with s modulo b and with r modulo c. Constants are precomputed. No cascade, stored winding count or full source reconstruction occurs.

| Output width | Weight w | Purpose in the model |
|---|---:|---|
| 365 | 146 | Offset H |
| 11,960 | 10,856 | Extended observation E |
| 260 | 196 | Shared low projection |
| 584 | 0 | Direct sister projection |
| 780 | 196 | Additional factor 3 |
| 1,820 | 456 | Additional factor 7 |
| 1,460 | 876 | Independent selector check |
| 11 | 1 | Rank from r |

The machine performs componentwise add, subtract and multiply. It also implements a reversible multiply-add gate (x,y,z) ↦ (x,y,z+xy). Keep both controls and subtract xy for the inverse. This works even if x or y is a nonunit. An in-place multiply that discards the original target need not be invertible. Arithmetic is exact in the finite state ring and does not identify arbitrary integers beyond the joint width.

## Two independent ways to recover the four main outputs

Among the six pairs of primary outputs, precisely (365, 11,960) and (584, 11,960) reach L. For the first, require H = E modulo 5. For the second, require V = E modulo 8 and compute H = V + 146(E − V) modulo 365. E alone gives the 260 port. For the rest, use the following bounded read.

    J = 1717(E − H) mod 2392
    selector = J mod 4
    address52 = (E − H) mod 52
    output1460 = H + 365(selector)
    V = H + 365(J mod 8) mod 584

Indeed, writing the reference value as 365k+H gives E − H = 365k modulo 2392 because 11960 = 5 × 2392. The inverse of 365 modulo 2392 is 1717. Modulo 52, 365 is already 1. J is a transient readout. No quotient needs to be saved. Both routes passed every one of the 873,080 core states.

For two inputs with offsets u and v, the combined phase is J1 + J2 + [u+v ≥ 365] modulo 2,392. The indicator is the carry. Removing it breaks 66,430 of the 133,225 offset combinations. A clean four-cycle is obtained on the stride-365 subgroup. Its oriented actions have two isomorphisms to the Gaussian units, with the unit step going to i or −i. This describes additive stride composition. The unordered inverse pair loses the distinction needed for multiplication, since i times i and i times −i give different answers. A link to the prime-class observable would require a separate orientation rule.

## One block, one tick and the carry

Adding 1,820 to the state gives u' = (u − 5) mod 365. J advances by four at u in 0 through 4 and by five otherwise. At u = 4 only, the selector holds across the block and increments on the next tick. The phase has advanced by four even when the visible selector holds. This is a reusable input condition.

An independently published F70C test value is 10.17.13.12.12 = 1,567,332. Its arithmetic gives 4 Eb 5 Pop. Grofe notes the written terminal 9 Ix and a 4 above it. Adding 122 to the numerical input also produces 9 Ix. We do not resolve the text by overwriting it.

The optional demonstration sets X = D − 18 to put offset zero at 1 Pop under the 4 Ajaw 8 Kumku origin. Thus it uses the residues (5,754, 9,202). The offset rule is chosen explicitly. The F70C → F74 → F25 execution is a model, not a transcribed instruction. The same state transition can be tested without the labels.

| Operation | Offset | 52-address | Selector | Example output |
|---|---:|---:|---:|---|
| Input | 4 | 30 | 2 | 4 Eb 5 Pop |
| +1820 | 364 | 34 | 2 | 4 Eb 0 Pop |
| +1 | 0 | 35 | 3 | 5 Ben, F25 |
| +365 | 0 | 36 | 0 | 6 Etznab, F26 |
| +365 | 0 | 37 | 1 | 7 Akbal, F27 |
| +365 | 0 | 38 | 2 | 8 Lamat, F28 |
| +365 | 0 | 39 | 3 | 9 Ben, F25 |

Holding this convention fixed, the first nonnegative shift to 5 Ben 1 Pop is 1,821. Among the 73 possible 4 Eb starting positions over 18,980 ticks, just one reaches that target under the proposed two instructions. Moving the boundary by a tick changes when the carry appears. The F25–28 slot labels are q ↦ 25 + ((q+1) mod 4), calibrated using the stated origin. The numeral sequence is a prediction for the example.

## A second operation hidden by the 52-state address

The block has order 3,358 on the core. After 1,679 blocks it performs a simultaneous half-turn on 584 and 11,960. The 260 and 365 outputs, lifted 1,460 output and 52-address all hold. Algebraically 1,679 × 1,820 = 3,055,780 = 3L + L/2. This action has order two on the core. The extended ports may continue to change. The instruction trace and strides.csv distinguish each level of return.

## Rank and error detection

All six outputs together have 11 preimages in the full state ring. Their spacing T satisfies T = 1 modulo 11. A T-step therefore cycles the hidden rank by exactly one while leaving all six unchanged. A mod-11 observation distinguishes every preimage. This supplies a functional use of the existing 11 lane without changing S6.

The test changed one of the two input residues at a time to every other in-range value. With independent reference outputs, the number of undetected substitutions fell as follows.

| Checks used | Remaining wrong pairs |
|---|---:|
| No checks | 43,460 |
| Matching parity | 21,729 |
| Plus 365 and 11,960 | 230 |
| Plus 780 and 1,820 | 10 |
| Plus 11 | 0 |

The result is independent of the starting pair because each port is additive. A recomputed witness from a corrupted pair cannot validate that same pair. This test assumes correct independent reference values. It does not authenticate events.

## Physical routing

The canonical traversal includes four unnumbered addresses. Label its positions i = 0 through 77. Opposite-face lookup is F(i) = 77 − i. The physical identity F(i+1) = F(i) − 1 holds for all 77 forward edges. This converts the three apparent reflection constants of the pasted text into one operation. F24 → F46 faces F25 ← F74. The same reversal controls every other step. A mask distinguishes unnumbered faces from unreadable or zero data. Published descriptions mention possible pigment traces, so a blank address is not classified as never painted.

The scan index in routes.csv uses the supplied PDF convention. It has not been compared leaf by leaf to that original PDF. Page F58 can participate in more than one section. The fold map does not impose single-purpose page types. The numbering and page registers are separate from the arithmetic clock. If a designer explicitly wraps and advances both the 78-address path and the 52-address register one step together, they return in 156 steps. This optional schedule would require two passes. The physical object does not prescribe that clock.

## Verification record and sources

- results.json records the exhaustive finite-state and fault tests. The test oracle traverses each compatible pair once and flips one parity bit to traverse the incompatible pairs. It also tests one million signed operand triples, including reversible multiply-add.
- route.json records independent source and geometry tests. routes.csv, trace.csv and strides.csv are machine-readable. verify_ui.cjs checks the HTML handlers and 86,895 sampled states using Node and a small DOM stub. Browser layout was not visually checked.
- User input was Pasted text(2).txt. Original scan, full atlas and event-authenticated CRAM runtime were not part of this run.
- [Reddick, fig. 5 and discussion of blank faces](https://www.mesoweb.com/articles/Reddick/Dresden.pdf#page=7)
- [Kettunen and Helmke, fig. 13](https://www.wayeb.org/wp-content/uploads/2025/11/Kettunen_Helmke_2025_WH_English_20th_ed.pdf#page=42)
- [SLUB Dresden, section descriptions and flood value](https://www.slub-dresden.de/en/explore/manuscripts/the-dresden-maya-codex/content)
- [Grofe, F70C discussion](https://www.mayaexploration.org/pdf/Serpent%20Series-Grofe2007.pdf#page=283) and [fig. 5.51](https://www.mayaexploration.org/pdf/Serpent%20Series-Grofe2007.pdf#page=326)
- [1 Pop convention](https://www.mesoweb.com/publications/CAA/CAA02.pdf#page=16)
- [Vail and Looper, page pairs and alternative boundary interpretations](https://revistas-filologicas.unam.mx/estudios-cultura-maya/index.php/ecm/article/download/135/136/136#page=5)
