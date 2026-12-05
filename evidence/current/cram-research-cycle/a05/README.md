# Theory of the One · A05 finite signed shadow reconstruction

Theory **188aeb79622fe67f977327293eb6d133df54e72c**, Lean **4.27.0-rc1** (compiler **2fcce7258eeb6e324366bc25f9058293b04b7547**) and Mathlib **3bdc7047b97538f795b725dc0713c28c0f53ed10**. The finite signed decoder imports the existing analytic adapter so its target is the literal pinned consumer. Only the selected dependency closure was rebuilt for this checkpoint.

A complete packet retains every mode index below the cutoff, including zero modes, and same-source residues on the declared lanes. Lean proves the LCM collision relation for all such arrays, then recovers each authenticated signed mode in the public window. It identifies the resulting sector polynomial with ShadowReconstruction.reconstruct and the weighted finite FKTY input with ShadowPeriod.recoveredThetaUpTo, including its factor 1/2. No stored winding is introduced.

The fresh replay gives a machine-checked finite vector at mock cutoff D=15 and an independent executable starting from literal f numerator/denominator factors. The first computes the actual shadow-mode theorem, the second reconstructs from degree-labeled S6 readings by parity inversion, then tests signed packets, sector masks, an exact rational weighted evaluation and an exact finite-ring root evaluation. The JSON includes all slots and both tested lane layouts. PROOF.md links each proof and control to the actual hypotheses.

## Replay

Use a clean checkout of the pinned Theory revision with the pinned MockThetaAnalytic transitive cache already prepared. For reproduction from scratch, build the adapter target ShadowPeriod at its manifest pin to prepare that cache. From the extracted packet run

    sha256sum -c SHA256SUMS
    bash replay.sh /path/to/prepared/Theory-of-the-One /path/to/pinned/lean/bin /path/to/new/receipts

The script builds the Std prerequisites in a detached fresh checkout and rebuilds ShadowReadings, ShadowReconstruction and ShadowPeriod from those tracked sources using the prepared dependency cache. It recompiles the two sealed M04 imports and the named A05 proofs with warnings as errors. It writes the actual Lean axiom reports and independently generated fixture JSON. The recorded dependencies use only standard axioms. Computational authenticity is a caller premise. The fixture emulates a same-source producer by exact reductions.

## Integration seam

For N02 use decoded_theta_eq_consumer with complete authenticated signed mode packets at D=1617 or D=4267. Their mode counts and signed radii are 198/788 and 321/1280, so S6 period 30,030 satisfies the strict width at both cutoffs. Then the existing period/integration and enclosure path sees its original finite polynomial at every evaluation point. A04 supplies its own endpoint phase, kernel and tail certificate. This packet does not rerun the end-to-end enclosure, prove a live producer, or equate finite signed packets with C05's actual signed crank generating input.
