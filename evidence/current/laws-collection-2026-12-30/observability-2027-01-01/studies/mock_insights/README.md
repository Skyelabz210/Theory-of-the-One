# CRAM mock-theta insight mining

Standalone test and verification package. The executable block is in supplied_harness.py. Regenerate the log locally. The raw user report is excluded.

Python 3.10+ and SymPy 1.14 (or equivalent exact polynomial routines) are required for the certificate-search and factorization scripts. A C++17 compiler is needed only for the independent long q-series recurrence. Run from this directory.

## Reproduce
1. `python supplied_harness.py` — replay the supplied battery.
2. `python cyclotomic.py` and `python phase_switch.py` — exact root lap identities and switches.
3. `python joint_spectrum.py` — compute and compare 54 norm resultants across three functions; validate against earlier saved f3 certificate.
4. `python root_decoder.py` — verify the saved explicit integer inverse and all ring recoveries. `python integral_basis.py` optionally regenerates the degree-eight polynomial using deterministic random minor selection.
5. `python seventh.py` — generate the exact 3,000,003-coefficient cone and transport test; produces cone_first_25000.csv.
6. `g++ -O3 -std=c++17 direct_series.cpp -o direct_series && ./direct_series` — independent modular q-series recurrence in 10 rings to 25,000.
7. `python transport.py` — affine CRAM residue adapter, coefficient alias and valuation reads.
8. `python fault_code.py`, `python ring_adapter.py` — exhaustive single-register correction and typed joint root decode.
9. `python prism.py`, `python depth_poles.py`, `python prime_witness.py` — local coefficient algebra, scaled denominator-depth checks, and stronger prime-class alias.

The saved integral_basis.json is an explicit integer inverse polynomial. To verify it no determinant search or trust in the numerical coefficients is needed: root_decoder.py reduces the polynomial identity over the integers. Optional determinant search uses integer and rational linear algebra offline. All live reads use modular arithmetic, fixed polynomial coefficients or precompiled constants; exact string or residue tests are outside the prior Safe Basis datapath. The carried p-power witnesses are auxiliary observations, not primary lanes.

The prior exact 37-root f3 vector and collision certificate are included in prior_certificates/. Primary cram.py and readouts.py are unmodified copies of the previous local CRAM engine. Full source authentication is not performed by these test-event labels. The original input's assertions were not treated as authoritative; each relevant claim is separately classified in the report.
