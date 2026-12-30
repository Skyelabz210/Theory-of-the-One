# The updated winding: both neighbours of the shell, the cone, and the carry

Record of one working session, 27 to 29 December 2026 (Anthony Diaz with Claude). It began as a search for where gravity lives in the machine and ended with a chain that joins the winding, the cone, the carry and the arrow.

Everything here is exact integer or exact rational arithmetic. Decimals are printed from integers. No Garner, no mixed radix, no stored K: every K is one modular subtraction at the read. The one floating-point expression in the compute cells is `int(n**0.5)` as the upper bound of a trial-division loop in cells 10 and 12; it enters no result. Nothing in this folder is Lean-checked; proofs are written out in `REPORT.md` and each is checked by an exact run.

Working name for the lift with both neighbours held together: **Ramanujan cone lift** (the name is the author's to set).

## Results first

Standing words: **proved** (a written proof in the report, checked by an exact run), **measured** (exact over the stated range, mutants failing), **hypothesis** (named as such).

**The read on both sides of the shell** (report sections 23 to 25, 29, 30)

- For a shell M and every multiple c, with g = X mod M: K = c (s_lo - g) mod (cM - 1) and K = c (g - s_up) mod (cM + 1). One subtraction each, the multiplier c, no inverse. These are the two orientations of the adjacent-anchor read in `formal/universal/StarLift.lean`. Measured: 1,600,000 of 1,600,000 reads under the instance contract; every X of every window at shells 2 to 120; the Safe Basis at six multiples.
- The two reads check each other. Any wrong shell value makes them disagree whenever the window M (cM - 1) does not exceed the lcm of the two flanks. The check fails only at c = 1 with M odd, on exactly (M - 1)^2 pairs. Proved; measured on 6,417,320 cases and on 840,000 of 840,000 single-lane faults of the Safe Basis, each located and corrected.
- Seating each flank with a lane, 5 (cM - 1) and 13 (cM + 1), leaves the read unchanged and gives each tray an arithmetic lock.

**What the two flanks give when held together** (section 25)

- Inside the window K <= g <= M - 2 - K the flank readings are u = g + K and v = g - K, so g = (u + v)/2 and K = (u - v)/2.
- Every field F[u] + H[v] satisfies field(X+1) + field(X-1) = field(X+M) + field(X-M). It is the identity U + U^-1 - U^M - U^-M = -U^-M (U^(M-1) - 1)(U^(M+1) - 1). Proved.
- A disturbance moves at most one phase step per winding; a whole-number energy is conserved; g^2 - K^2 = u v multiplies; winding over phase composes by (x + y)/(1 + xy).

**The carry** (sections 10, 26, 30, 32)

- Put the winding itself into the wave law: W K = [g = M - 1] - [g = 0]. The source of the winding field is the carry, one unit per wrap. Measured, 204,000 of 204,000.
- On a closed ring a one-signed source has no field alone. Closure forces the uniform background 1/V, and then W h = carry - 1/M has the solution h(g) = t (M - t)/(2M), t = (g + 1) mod M. Einstein's 1917 form with lambda tends to this as lambda goes to 0. Exact.
- Flux out of any box = source inside minus the box's share of the background. The mean pull is 1/2, 1/(4(2r+1)), 1/(6(2r+1)^2) in one, two, three open directions. Exact.
- At a point, on the 36 x 37 x 73 torus: 4 pi (r + 1/2)^2 x pull lies between 0.947 and 1.071 for r = 4..8 on all three axes. Proved two-sided bounds from whole-number enclosures (section 32.5).

**The arrow** (sections 15, 23, 31)

- The carry chain's count matrix reads as the identity modulo M - 1 and as (-1)^n times the reversal modulo M + 1, whenever n! is prime to that neighbour. Neither neighbour sees a current.
- Every current is zero for 2 and 3 summands. For 4 summands it is (M^2 - 1)/(144 M^3) on the one cycle 0 -> 2 -> 3 -> 1 -> 0, at every base. Proved: each count is one polynomial in M.
- Its entropy production is ((M^2 - 1)/(36 M^3)) artanh(4M/(11 M^2 - 36)), leading term 1/(99 M^2). A step that cannot be undone exists exactly when n >= M + 2 (measured, shells 2 to 13, n up to 16). The reflection X -> -X - 1 leaves every current unchanged.

**The clock and the fall** (sections 26, 32.6)

- On flank fields the hop Hamiltonian of the phase equals the hop Hamiltonian of the winding. Coupling the two flanks with a coin (4/5, 3/5) gives an exactly unitary walk inside the cone; its rest frequency is the coin's angle.
- Hypothesis, tested: if the coin's sine s follows the carry's potential, a packet at rest falls toward the carry from both sides at the rate s'/s. Measured: mirror exact, control exactly zero, within 5.2 per cent of (1/2)(s'/s) K^2 at every recorded winding. The map from the potential to the coin was set by hand.

**Ramanujan** (sections 11, 19, 26 to 28, 30)

- The third-order f at a root of unity of odd order h: (4/3) W_h(z) = 2 sum_{m=1..6h} chi(m) (1/2 - m/(6h)) z^(-(m^2-1)/24), chi(m) = +1, -1 for m = 1, 5 mod 6, with W_h one lap sum. Derived from his lost-notebook identity; checked from the definition on 153 odd orders; 593,818 coefficients at all 428 primes below 3000.
- Laps are windings: over the shell, term g + M K is term g times a fixed power of 1/4, with K read on a flank.
- His squares table (paper 18, Table VI) as coefficient steps: every line from 18 to 64 squares at 192 later addresses, 0 mismatches. The printed 22-squares line carries 2^13 where 2^11 belongs. On lane 37 the tower digits are 7, 28, 21, 30, 4, 17, 26, step 21 at every lift.

**Amplitudes** (section 16): (H/J)^k[x,y] = sum over windings w of (-1)^(d + wN) C(2k, k + d + wN); 420,420 comparisons on the Safe Basis ring, 0 mismatches.

**Predictions and hypotheses that failed, kept as they fell:** the first 0/3 rule for f (section 19); sixth-power classes (section 11); the spread of point values from boundary 10 to 12 (section 26); an abrupt change of shell multiple, which pushed a beam away instead of pulling it in (section 26); an inversion gate (section 30); the band at r = 3 for point values (section 32.5).

**Open:** the rule that sets the flanks' coupling from the carry's potential; a wave law for light whose cone tilts; a scale; point values on larger tori; the nodes listed in sections 30.8, 31.5 and 32.7 of the report.

## What is here

| Path | What it is |
|---|---|
| `REPORT.md` | The running report, sections 0 to 32, with every run's exact output and log |
| `WHITE_PAPER.md` | "The updated winding: white paper", exported from the working document. One drawn figure is carried only by its caption line |
| `logs/` | 38 run logs, each beginning with its preregistration and its sha256 |
| `cells/` | Every code cell that ran in the cloud workspace, one file each, with `INDEX.md` |
| `notebook.ipynb`, `CELL_LOG.md` | The same cells with their outputs, and the run log, as the compute service recorded them |
| `scripts_received/` | The two verification scripts from another session that section 32.4 ran: as received, and the second with its one-line repair |
| `NOT_COMMITTED.csv` | What was left out, with hashes where a file exists |
| `SHA256SUMS` | Hashes of every file in this folder |

## Reproduce

The compute cells are self-contained. Python 3.11 or newer; the cells marked `numpy` in `cells/INDEX.md` also import numpy, for whole-number arrays only.

```sh
mkdir /tmp/rerun && cd /tmp/rerun
python3 -I <this folder>/cells/cell_51.py     # the pull at a point: prints its log and writes .cache/log_star_torus_points.txt
python3 -I <this folder>/cells/cell_52.py     # falling toward the slower clock
python3 -I <this folder>/cells/cell_47.py     # the arrow's entropy production
python3 -I <this folder>/scripts_received/verify_replacement.py
```

Cell 55 reran cells 47, 48, 51 and 52 from this folder in an empty directory: all four logs identical to the committed ones, with timings and the printed random seed set aside (`logs/log_spot_check_of_committed_cells.txt`).

Cells marked "writes the report" in `cells/INDEX.md` assemble `REPORT.md` from the logs; they are a record and are not meant to be rerun. Cell 37 reads `evidence/current/ramanujan-collected-papers-2026-12-26/source/by_paper/P18.txt` of this repository from the path it had in the session. Cell 50 reads the two received scripts from the session's upload path; the scripts are in `scripts_received/`.

## Where it ran, and what is not here

- 28 and 29 December ran in the session's cloud workspace: all of it is here.
- 27 December (report sections 1 to 7) ran on the author's own machine. Their exact output is in the report; their code and logs are not in this folder because that machine was not connected when the folder was assembled.
- Notes and files attached from other sessions are not copied here. The report names each where it is used (sections 12, 26, 30, 31, 32).
- One run was cancelled and one failed (cells 43 and 28); both are kept in the record.
