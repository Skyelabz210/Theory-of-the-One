"""Build <TID>/result.json for a cylinder test from the printed out.txt and the registered prereg.md (mkresult.build).
Usage (from the tests directory): python3 -I mk_cy.py CY1.   Extra frictions found during the run go in <TID>/extra_frictions.txt (one per line)."""
import os, sys
TESTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TESTS)
os.chdir(TESTS)
from mkresult import build
import cy_gen
try:
    from cy_rids import lookup
except Exception:
    lookup = None
tid = sys.argv[1]
title, kind, sp, dag, fr = cy_gen.mk_spec(tid, lookup)
extra = os.path.join(TESTS, tid, "extra_frictions.txt")
if os.path.exists(extra):
    fr = fr + [l.strip() for l in open(extra, encoding="utf-8") if l.strip()]
build(tid, title, kind, sp, dag, fr)
