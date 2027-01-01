import os, sys
TESTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TESTS)
from mkresult import build
import cy_gen
try:
    from cy_rids import lookup
except Exception:
    lookup = None
title, kind, sp, dag, fr = cy_gen.mk_spec("CY0", lookup)
fr = fr + [
    "F-run. First run: CY0.2 reported FAIL because the gate counted the three bytes literals of the owner's sieve (b'\\1', b'\\0\\0', b'\\0', lines 22, 23, 26) as non-integer constants. The preregistration asks for no float literal; the gate was corrected to float and complex constants and the test was rerun. "
    "The first run's files are kept (out_first_run.txt, run_console_first_run.txt, run_meta_first_run.json); every other node gave the same numbers in both runs.",
    "F-extra. Mutants (e) and (f) of the owner's script (depth digit; ladder) were run in addition to the four registered ones and are recorded only: both are refused at the check they break.",
    "F-label. The receipt's sign labels map to the paper's words as quadratic_residue = positive (332,041) and quadratic_nonresidue = negative (332,526).",
]
build("CY0", title, kind, sp, dag, fr)
