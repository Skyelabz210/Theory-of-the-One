# Cell 58 of the session notebook (notebook.ipynb in this folder).
# Write section 33 of the running report from the two new logs (the report file only; no computing)
# Run run_xyvwebecxt7vkvj62409qw16ha, admitted 2026-12-30 02:28:43 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, shutil, hashlib
WORK = os.environ.get("CS_WORKDIR") or "/root/claude-science-work/claude-042486f3"
CACHE = os.path.join(WORK, ".cache")
REPORT = "/home/claude/results/OP2_winding_report.md"
text = open(REPORT).read()
assert "## 33." not in text, "section 33 is already there"
shutil.copyfile(REPORT, os.path.join(CACHE, "OP2_winding_report_before_section33.md"))
rerun = open(os.path.join(CACHE, "log_flank_package_rerun.txt")).read().rstrip()
torus_lines = open(os.path.join(CACHE, "log_safe_basis_torus_potential.txt")).read().rstrip().splitlines()
start = next(i for i, l in enumerate(torus_lines) if l.startswith("== G1"))
head = [l for l in torus_lines[:start] if l.startswith("seed:") or l.startswith("sha256 of preregistration")]
torus = "\n".join(head + [""] + torus_lines[start:])

LEAD = ("**29 December, 20:09 (section 33).** A package of fourteen files from another session came in: its audit of the two notes of section 32.4, "
        "with a Lean file. Every script in it reproduces here line for line. The Lean file, `FlankSpacetime.lean`, compiles on this machine inside his own "
        "proof check: PASS, 619 theorem declarations in 43 modules, 38 of them new, so the two flank reads, the cone coordinates, the wave law on flank fields, "
        "the carry as the source, the ring potential and the coin walk's exact inverse are now Lean theorems. The package's first open node is closed: the potential "
        "of a unit source on the Safe Basis torus (30030 residue tuples) is exact. Summed over the other five lanes it is each lane's own ring potential, the same closed "
        "form as the carry's on the shell; a lane shorter than the box drops out exactly, so at radius 2 the box problem is the three-direction problem on 7 x 11 x 13. "
        "The field on a face is not uniform; the exact laws are the mean over the boundary and the total through a wall.")

SECTION = r"""

## 33. The flank operator laws package: rerun here, compiled into the proof canon, and its first open node closed on the Safe Basis torus (29 December, 20:09)

**What came in.** Fourteen files from another session: its audit of the same two notes that section 32.4 ran (the "next phase" note with three stress tests and two Lean sketches, and the exact pass on the lambda tests), done by the route of his lens-harvest skill. It holds a report, two check scripts with their outputs (34 preregistered claims), a corrected copy of the stress-test script, a ledger of 16 cards and 13 open nodes, and `FlankSpacetime.lean`: 38 theorems in core Lean, with the receipt of his own `check_proofs.py`. The files are in the record folder under `flank-operator-laws/`; the Lean file is in `formal/universal/`.

### 33.1 Results first

1. **Every script reproduces.** Run as received from an empty folder at the package's seeds, `verify_patches.py` (26 claims, two seeds), `extra_checks.py` (8 claims) and the corrected stress tests print the attached outputs line for line. At two new seeds both check scripts end with KILL 0. His skill's `ledger.py` reads the ledger as the package says: 16 cards, 13 nodes, 0 problems (cell 56).
2. **The Lean file compiles here, inside his proof check.** With Lean 4.27.0-rc1 installed on this machine and the module added to `formal/universal` the way the package's report describes, `python3 check_proofs.py --lean lean` exits 0 in 64 s: status PASS, 619 theorem declarations in 43 modules (581 in 42 before), 38 of them in `FlankSpacetime`, every theorem's axioms inside `propext`, `Classical.choice`, `Quot.sound`. Theorem names and axioms are identical to the attached receipt in every file. One file hash differs from that receipt, `UniversalKElimination.lean`, because I added the import of the new module there, as the last three modules have it. `lake build` in `formal/universal` completes (46 jobs).
3. **So part of this record is now Lean-checked.** The table in 33.2 says which part and which not.
4. **The two sessions agree where they overlap.** Working apart on the same two notes they made the same one-line repair of the box (reduce it mod V; the flux as written is 48/37), the same correction of the second Lean sketch (M^2 - 1 vanishes on both flanks of cM only at c = 1; the form true for every c has (cM)^2 - 1), and put the same sign in the winding sum. The copy of the first note's script in this record and the one the package ran are the same bytes (sha256 eeb3a69e58a6dad3). My copy of the second note's script differs in bytes from the package's (11236f34434d494f against 1eddfcbe19fefa45; mine was cut out of the pasted note) and both pass.
5. **The package's first open node is closed (cell 57).** The potential of a unit source on the Safe Basis torus is computed exactly on all 30030 residue tuples and four more results follow from it; 33.4 has them.

The rerun, as printed:

```
@@RERUN@@
```

### 33.2 What is now a Lean theorem, and what is not

| In this record | Lean theorems in `FlankSpacetime.lean` | Scope in Lean |
|---|---|---|
| The read on both flanks of a shell multiple (the chain's step 2; audited in section 29) | `lower_flank_inverse`, `upper_flank_inverse`, `lower_flank_read`, `upper_flank_read` | every integer c and M, no hypotheses |
| The two flank readings are g + K and g - K inside the window (step 3) | `null_coordinates`, `interval`, `midpoint` | every M, g, K in the window |
| The wave law on flank fields (step 3) | `wave_law_flank_fields` | any F of period M - 1 and H of period M + 1 |
| The carry is the source of the winding (step 4) | `carry_wrap_source`, `carry_wrap_source_safe_basis` | every positive shell, every signed source |
| The ring potential and its mean (step 5) | `green_interior`, `green_source`, `green_periodic`, `green_partial`, `green_mean_zero` | every ring, scaled by 12V to stay in integers |
| The flux law in one direction (step 6) | `box_flux_line` | any field, any box of the line |
| The two-flank walk with coin (4/5, 3/5) has an exact inverse (step 8) | `walk_sum`, `walk_inverse_left`, `walk_inverse_right`, `walk_uniform`, `pythagorean_coin` | scaled by 5, on the line |
| Why three summands carry no current and four carry one cycle (section 31) | `no_invariant_circulation_three`, `invariant_circulation_four`, `invariant_circulation_four_exists` | n = 3 and n = 4 |
| The arrow's factor on the flanks of a shell multiple (section 32.4) | `arrow_factor_lower`, `arrow_factor_upper`, `arrow_factor_multiple`, `arrow_shear_counterexample`, `upper_flank_divides_iff`, `lower_flank_divides_iff`, `arrow_as_written_iff` | every base; the as-written form exactly at c = 1 |
| The two flanks as one tray | `flanks_bezout_of_even`, `flanks_share_two_of_odd` | exactly when cM is even |

Not in Lean, and still resting on written proofs and exact runs: the exact condition of the mutual check ((M - 1)^2 pairs at c = 1 with M odd), the value (M^2 - 1)/(144 M^3) of the four-summand current and its entropy production, the flux law and the point values in three directions, Ramanujan's closed form and the squares table, the potential-coupled walk and the fall of section 32.

### 33.3 What the package adds to the record

These are the package's results (its ledger grades them PROVED or AUDITED; rerun in 33.1), in the order they touch the chain.

- **The read.** The two flanks are coprime exactly when cM is even, so at the Safe Basis every multiple's flanks form one tray c^2 M^2 - 1. On the flanks of a multiple c >= 2 the winding hop is a step of 1/c, so the hop equality of the wave law holds exactly at c = 1. On the tray M^2 - 1 the wave law's solutions have dimension 2M - gcd(M - 1, M + 1).
- **The arrow.** The four-summand threshold has a reason that does not need the count formula: the complement map i -> n - 1 - i is a symmetry of the carry chain, and the currents it allows form a space of dimension (C(n - 1, 2) + 1 - ceil(n/2))/2, which is 0, 0, 1, 2, 4, 6, 9, 12, 16 for n = 2..10. So no current can exist at 2 or 3 summands, and at 4 it can only be a multiple of the one cycle 0 -> 2 -> 3 -> 1 -> 0. This record's section 31 proved the value on that cycle for every base; the two results fit together. The current vanishes on the base's own two flanks whenever n! is prime to the flank, and can be nonzero where it is not (n = 4, b = 7, flank 8). In general J = (b^2 - 1) q(b)/(n! b^(n-1)) with q a polynomial of degree at most n - 3 with rational coefficients. Dropping the carry is exactly n-to-1 (log2 n bits, his shadow entropy), a different exact quantity from the current.
- **The source and the box.** On the Safe Basis torus (one direction per lane) the box of radius r has E(r) = 2 d_u (2r + 1)^(d_u - 1) prod_(p <= 2r + 1) p boundary edges, where d_u counts the lanes longer than the box: 6, 4, 3, 2, 2, 1, 0 for r = 0..6. The first note's count 2d(2r + 1)^(d - 1) is the case where no lane has wrapped. The value 1/V lies in the spectral gap of the Safe Basis torus (its first level is at least 16/169) and not in that of the plain ring of 30030 sites; on a ring the negative index of L+ - I/V rises at V = 40, 158 and 356.
- **The clock.** The walk with coin (4/5, 3/5) has cos(omega) = (4/5) cos(theta) in every mode; near theta = 0 its band is omega_0 + (2/3) theta^2 - (19/54) theta^4 + (1769/4860) theta^6, so its Schrodinger mass is exactly 3/4 = tan(omega_0), and a coin (a, s) gives s/a. This is the chain's step 8 (mass is the tangent of the coin's angle) with its first error term. The package reads the walk as of Dirac type, from recall of the quantum-walk literature, where the first note had written Proca.

### 33.4 The exact potential on the Safe Basis torus (cell 57; the package's nodes FX-1, S1, OL-2, OL-1)

The setting is the package's and the first note's: one direction per lane, sites are the 30030 residue tuples, a step changes one residue by 1, and G is the mean-zero potential with L G = delta_0 - 1/V. The route is mine: lanes 2 and 3 split exactly (delta on lane 2 is (1 + e)/2 with L_2 e = -4e, on lane 3 it is (1 + c)/3 with L_3 c = -3c), which leaves four solves on the torus of lanes 5, 7, 11, 13, each on its 504 reflection classes by fraction-free elimination with every division exact. The judge is the residual on all 30030 tuples, which does not use the route.

**The lane marginal law (mine; PROVED, checked on every lane and every t).** For every lane p and every t, the sum of G over the sites with x_p = t is t(p - t)/(2p) - (p^2 - 1)/(12p), the ring potential of that lane alone. Proof: sum L G = delta_0 - 1/V over the other five lanes; their own differences sum to zero round each lane; what is left is L_p g = delta - 1/p with sum g = 0, which has one solution. Consequence, the wall law: the field through the whole wall between x_p = r and r + 1 is exactly (p - 2r - 1)/(2p).

**The sub-torus law (mine; PROVED, checked for lanes 7, 11, 13 and for 11, 13).** For any set S of lanes, the sum of G over the other lanes is the mean-zero potential of the torus of S alone, by the same two lines. So a box that is full in a lane sees that lane drop out exactly.

```
@@TORUS@@
```

### 33.5 What this does to the chain of section 32

1. **Step 5 has a second home.** The carry's potential on the shell is t(M - t)/(2M). Each lane's reading of the six-direction potential is the same closed form with p for M. One source, six lanes: each lane's own reading of the field is exact and does not depend on the other five. The field itself is not a sum of lane fields, which the edge values show (32 to 288 distinct values on one lane's faces).
2. **Assumption B (three open directions) gains an exact mechanism.** A lane shorter than the box drops out exactly. On the Safe Basis alone exactly three lanes are open at one radius (r = 2: lanes 7, 11, 13), and there the box problem is the three-direction problem on 7 x 11 x 13, lane by lane. With lanes 17 and 19 on top the three open lanes are 13, 17, 19 at r = 5. They are always the three longest.
3. **The stand-in can keep the Safe Basis underneath it (a consequence of the sub-torus law; proved by the same two lines, not run).** On a torus made of long directions times the six lanes, the potential summed over the lanes is the long torus's own potential, and a box of radius 6 or more is full in every lane. So the potential and the box fluxes of section 32.5 on 36 x 37 x 73 are those of the nine-direction torus 36 x 37 x 73 x (2, 3, 5, 7, 11, 13) summed over its 30030 lane positions. A single edge of the nine-direction torus is not covered by this; its sum over the lane positions is.
4. **The field at points.** On the axis of the three-lane torus, (2r + 1)^2 times the field along lane 13 is 0.390654, 0.388589, 0.353991, 0.301663 at r = 1..4 (floors of the exact values). Open space would give 1/pi at every r, which lies between 113/355 and 106/333, so the ratios are 1.227, 1.221, 1.112 and 0.948. At r = 3 the stand-in of section 32.5 gave 1.113 to 1.119: the lattice's excess near the source shows on the Safe Basis's own three longest lanes too. By r = 5 the short sides pull the ratio down to 0.626. At the source itself the first step out is the same along lanes 5, 7, 11, 13 to within 0.11 per cent (0.085029 to 0.085115) and weaker along lanes 3 and 2 (0.083825, 0.075808).

### 33.6 Friction, as test nodes

| Node | Claim to test | Pass | Fail |
|---|---|---|---|
| L1 | Three open lanes last one radius (r = 2 on the Safe Basis, r = 5 with 17 and 19), so an inverse-square range needs three directions much longer than every lane. Run item 3 of 33.5 directly on a small case (long sides 9 x 10 with lanes 2, 3, 5), then at r = 6..8 on the nine-direction torus through its marginal | the marginal equals the long torus's potential at every site | one site where it differs |
| L2 | The lane torus as space is the first note's reading; the chain reads the phase as space and the winding as time. A lane step changes one residue; a phase step changes all six. Relate the carry's potential under the phase and winding steps to the lane marginals | an exact relation | a counterexample at the shell 210 |
| L3 | OL-2 as written failed (no edge law with one value per lane). A closed form for the field at a face centre | a formula matching the 15 centre values printed above | no formula of bounded degree in r and p |
| L4 | The lane marginal law and the sub-torus law in core Lean (finite sums); and the package's FS-1, FS-5, FS-6 | compiles with the allowed axioms | a step that needs a new axiom |
| L5 | The package's output hashes cover its timing lines, so no rerun can reproduce them. Hash the lines with timings left out | a rerun reproduces the hash | it does not |
| L6 | `tools/verify_winding_engine.sh`, which also builds the Mathlib target, was not run here; `check_proofs.py` and `lake build` in `formal/universal` were | exits 0 with 619 declarations | any other exit |

### 33.7 Lines for the ledger and the lens (proposed; nothing in his skills was changed)

- **Lane marginal law** (PROVED; cell 57, seed 3348935169): on the Safe Basis torus the sum of the unit source's potential over all lanes but p is t(p - t)/(2p) - (p^2 - 1)/(12p); the whole wall between x_p = r and r + 1 carries (p - 2r - 1)/(2p). Map row: other; the same closed form as the carry's potential on the shell.
- **Sub-torus law** (PROVED; same run): the sum over any set of lanes is the potential of the remaining lanes' torus; a lane shorter than the box drops out exactly; three open lanes are the three longest (7, 11, 13 at r = 2; 13, 17, 19 at r = 5 with the extension lanes).
- **Ledger card L-box-flux-2:** FX-1 PASS (L G = delta_0 - 1/30030 on 30030 of 30030 sites, sum 0, Gauss re-read from G on 27 boxes); S1 answered at the level of exact laws (mean and wall; the field on a face is not uniform, the centre is greatest, a longer lane carries more); OL-2 FAILED-AS-WRITTEN; OL-1 PASS (10 of 10 radii).

### 33.8 Logs and files

`log_flank_package_rerun.txt` (cell 56), `log_safe_basis_torus_potential.txt` (cell 57, with its preregistration and hash). The 2016 distinct values of the potential are kept as one file outside the repository (`safe_basis_torus_potential.json`, 4,014,617 bytes); cell 57 remakes it in 43 s. The proof check's receipt from this machine is in the record folder as `flank-operator-laws/check_proofs_receipt_this_run.json`.
"""
SECTION = SECTION.replace("@@RERUN@@", rerun).replace("@@TORUS@@", torus)
lines = text.split("\n")
idx = next(i for i, l in enumerate(lines) if "Results first, 29 December" in l)
print("anchor line:", lines[idx][:120])
print("line after it before the insert:", lines[idx + 1][:100], "|", lines[idx + 2][:100])
lines[idx + 1:idx + 1] = ["", LEAD]
new = "\n".join(lines).rstrip("\n") + "\n" + SECTION
open(REPORT, "w").write(new)
chk = open(REPORT).read()
print("sections now:", sum(1 for l in chk.split("\n") if l.startswith("## ")), "| last heading:", [l for l in chk.split("\n") if l.startswith("## ")][-1][:90])
print("bytes:", len(chk.encode()), "| sha256", hashlib.sha256(chk.encode()).hexdigest()[:16], "| placeholders left:", chk.count("@@"))
