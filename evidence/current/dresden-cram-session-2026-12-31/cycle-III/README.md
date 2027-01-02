# CRAM report mining replay

Python 3.12 and SymPy 1.14.0 (only exact cyclotomic polynomial construction uses SymPy).
Run from this directory:

    python -u run.py hidden_beats factorial_recovery holte_and_saturation
    python -u run.py gauss pentagonal stars partitions
    python -u supplemental.py
    python -u pentagonal_bridge.py
    python -u dual_shadow.py
    python -u phase_lock_and_mock.py

The respective supplied receipts are phase, arithmetic, supplemental, bridge, dual and lock.
The arithmetic_fast receipt repeats the complete arithmetic tests, byte-identical to arithmetic.
The reference source inputs/latest_contract.py is unchanged. The supplied report and previous
DCCMS source CSV are bundled for exact reproducibility. No code pushes.
The report explains source discrepancies and experimental limits.

All live operations use admitted CRAM observations and the reference update law;
polynomial ring checks, prime sieving, Holte combinatorics, and oracle arithmetic
are explicitly separate exact test-harness calculations.
