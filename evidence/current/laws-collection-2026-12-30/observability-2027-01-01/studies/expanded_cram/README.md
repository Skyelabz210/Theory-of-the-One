# CRAM ring-aware architecture expansion

This is a standalone extension of the earlier Dresden CRAM atlas, implementing the mechanical findings of the supplied independent end report and the new tests. It is not a modification to an upstream GitHub checkout.

## Quick start

- Python 3.10+ and SymPy are required for number-theory diagnostics; the primary register operations use standard-library integer arithmetic.
- A C++17 compiler is required only to reproduce the prime census to 100 million.
- Run from the directory containing these files.

```sh
python engine.py demo
python core_tests.py
python winding.py
python carry.py
python induction.py
python cm.py
python spectra.py
python verify_certificates.py
python ladder.py
python closure.py
g++ -O3 -std=c++17 census.cpp -o census
./census > census.json
```

The saved `norm_factors.json` and `spectrum_complete.json` include complete factorization and recursive primality witnesses. The verification script recomputes the resultants and checks those witnesses, then independently re-evaluates every exceptional spectrum. To regenerate prime proofs, run `python spectrum_complete.py` after `spectra.py` (this uses the saved complete norm factorization; SymPy can independently factor each norm).

## Components

- `cram.py`, `route.py`, `atlas.json`: previous bounded residue engine and manuscript program atlas.
- `engine.py`: event-labelled integration and interactive command-line demonstration.
- `readouts.py`: arbitrary compile-time target planning, source/event gate, ring-labelled receipts, and legal projections.
- `winding.py`: scaled winding across noncoprime sister trays, adjacent StarLift fast path.
- `orbit.py`: reversible six-phase/eleven-sheet encoding and explicit transported addition.
- `cm.py`: prime-dependent class polynomial Frobenius reader and million-coefficient test.
- `carry.py`, `induction.py`: rational rank certificates and finite checks of the universal irreversibility induction.
- `spectra.py`, `spectrum_complete.py`, `extension_read.py`, `verify_certificates.py`: cyclotomic spectrum, collision certificate, 44 exceptional characteristics and second-level separation.
- `core_tests.py`: exhaustive orbit and transport tests, fixed and compiled port checks, atlas replay, eclipse fault localization and Page 62 repair search.
- `census.cpp`, `ladder.py`, `closure.py`: independent bounded diagnostic searches.
- JSON files contain machine-readable results; text logs are retained. The source report is retained verbatim as `agent_report.txt`.

The primary Safe Basis and modulus remain unchanged. Diagnostic routines may use exact integer quotients, formal polynomials, finite fields, extension fields, integer factorization or p-adic witness generation. These routines are explicitly separated from the live residue datapath. Source/event labels are caller asserted, not cryptographic attestation. The external prime or lifted-root witness is not inferred from fixed trays.
