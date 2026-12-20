# F06 · Squarefree roots of unity

`CRAM.SquarefreeUnity.squarefree_root_count` counts the distinct solutions of x²≡1 mod n for every squarefree n. The exponent counts distinct odd prime divisors. The separate compiled Safe Basis corollary gives 32. See [classical.md](classical.md) for the same-statement proofs, the 2-lane qualification to the earlier unity-twist count, and the distinction from star-frame routing.

**Provenance.** Published Theory main was `fde33876dc4745feb50ba7da43c93b8765ea84a1` when checked with Git. The existing draft PR #5 branch was `812f210b410450c17e55bd72e466da964b335e05`; its research index still listed F06 as queued. The stored PR base field reported `188aeb79622fe67f977327293eb6d133df54e72c`. The remote main ref identifies the actual source pin. The two tested revisions agree on both Lean toolchain files and the adapter’s Mathlib manifest. The old star-frame snapshot at `68f4c828a06efa869966efe871127b60efc8712f` supplies the mod-143 application. The F06 module is an isolated Mathlib development. The Std-only core and its build targets require no changes.

**Reproduction.** Use Python 3, Git, official Lean 4.27.0-rc1, and the already-prepared dependencies of `adapters/MockThetaAnalytic` at their manifest revisions. The Mathlib pin is `3bdc7047b97538f795b725dc0713c28c0f53ed10`. From this directory, run:

```sh
python3 -I verify.py --theory /path/to/pinned/Theory-of-the-One \
  --bin /path/to/lean-4.27.0-rc1/bin \
  --packages /path/to/MockThetaAnalytic/.lake/packages \
  --out /path/to/new-result
```

The verifier validates dependency revisions, compiles the proof from source with warnings as errors, prints the exact types and transitive axioms of 12 declarations, and runs the separate residue enumerator. The verifier accepts the two Theory pins above. Its output directory must be new. The original receipts are in `receipts/`. No hosted build or network access is needed once the pinned inputs are available.

**Exact replay.** `python3 -I check.py` scans every residue for all 2,047 moduli from 2 through 2,048. For each of the 1,244 squarefree moduli it compares the full set of projected sign tuples against the independent Cartesian product, as well as checking the count. The two larger tests enumerate all residues of 15,015 and 30,030 and check that reduction is a bijection between their 32 roots. Controls include 2, 4, 8, 9, 12, 24, 143 and 145. The exhaustive finite checks exercise the formulas; the Lean proof covers unbounded squarefree n.

[Theory main at audit](https://github.com/Skyelabz210/Theory-of-the-One/tree/fde33876dc4745feb50ba7da43c93b8765ea84a1) · [Pinned draft research index](https://github.com/Skyelabz210/Theory-of-the-One/blob/812f210b410450c17e55bd72e466da964b335e05/evidence/current/cram-research-cycle/README.md)
