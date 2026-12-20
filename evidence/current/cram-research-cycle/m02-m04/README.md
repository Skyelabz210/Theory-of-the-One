# Theory of the One · M02 and M04

Pinned Theory source **188aeb79622fe67f977327293eb6d133df54e72c** with Std-only Lean **4.27.0-rc1**, compiler commit **2fcce7258eeb6e324366bc25f9058293b04b7547**. No Mathlib modules are used.

M02 covers all 17 pinned coefficient and packet APIs. It combines them with the same-source coupled-anchor criterion, proves the reduction of the large-period sum to root-order packets, and checks 3,400 packet values. The first wrapped monomial and deliberately small folds distinguish inadequate phase precision even when a large inadequate period gives the correct short prefix. Dropped weight fails all 51 series/root combinations in this fixture.

M04 proves unique signed recovery in a certified closed window of width strictly below the LCM, the exact alias at equality, and recovery of the kernel-certified low prefix for every series. Independent absolute-factor bounds cover 708 of the 714 sampled coefficients on the six primary lanes and all 714 after the mod-4 and mod-121 readings are included. The six skipped cases are outside this particular sufficient-bound certification.

## Replay

Use a local checkout containing the pinned Theory revision and the pinned Lean binaries. From this extracted packet run

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/Theory-of-the-One /path/to/pinned/lean/bin /path/to/new/receipts

The script checks the compiler and source, creates a fresh disposable checkout, compiles both new audit modules with warnings as errors, writes the named transitive axiom reports, emits the actual coefficient and packet CSVs, and runs independent integer checks. The prior M01 source dispatch, coefficient runner and oracle are copied unchanged from sealed theory-m01-m03.zip, SHA-256 c665e61fc7812a7c8e546c7b0495724abb69d817a01a6c1d16d2ad832f805f83. It is enough to have the contents of this packet for replay.

PROOF.md gives the statement-matched mathematical proofs and the finite fixture scope. The root-order test uses exact finite-field arithmetic. It does not supply a norm bound or a radial limit. The same-source condition is part of the reading contract. In the executable, the source is emulated with exact coefficient residues. CRT runs only at the explicit signed decoding boundary.

Next ready outside the M lane is A05, exact shadow-polynomial reconstruction. M02/M04 supply finite coefficient and packet inputs to that check. P01 and C05 retain their all-degree obligations.
