# Theory of the One · P02 and P03

Pinned source Skyelabz210/Theory-of-the-One at **188aeb79622fe67f977327293eb6d133df54e72c**. Both modules are Std-only. Lean **4.27.0-rc1**, compiler commit **2fcce7258eeb6e324366bc25f9058293b04b7547**. No Mathlib dependency for this checkpoint.

- P02 proves the lane-local product coefficient equals the reduction of the literal partition count at every degree. It also proves the signed Euler row commutes with lane reduction. The product computation is unconditional. Identifying the Euler recurrence with the literal count in Lean still depends on P01.
- P03 proves that authentic same-count readings have exact collision period LCM, that a separately bounded nonnegative count has a unique bounded representative, and that the first positive alias of zero is the period. It composes the recovery theorem with the actual lane-computation function.
- The reference runtime compares 14 lane moduli through degree 120. A separate partition generator verifies exact counts at 43 degrees. It exercises even and composite lanes, coprime composite packing, overlapping sisters, and both range crossings. The Python boundary decoder is an exhaustive reference scanner. The lane computation uses no reconstruction or Garner.

## Fresh replay

From a fresh extraction, with a local checkout containing the pinned commit and the pinned lean binaries, run

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/Theory-of-the-One /path/to/pinned/lean/bin /path/to/new/receipts

The script creates its own detached checkout and builds the pinned PartitionCrank11 and CoupledAnchors dependency closure. It compiles PartitionLanes and PartitionRecovery with warnings as errors, prints named transitive axioms, and runs the independent integer controls via Python. The archive contains the captured output. The signed integer Euler product and the literal count-to-reciprocal identification remain open in Lean under P01. C05's quintuple derivative and crank generating identification are also open. The next independent continuation is a source-bound selection/sufficiency proof for a declared partition readout width or the queued P01 signed coefficient link.

See PROOF.md for matched classical proofs and exact assumptions. These modules are additive local review files. The replay writes to its disposable tree and requested receipt directory.
