"""CY2b: follow-up to CY2.2. At sister 36 the inverse factor pow(M/d, -1, a) = pow(5005, -1, 6) is 1, so the registered guard of CY2.2 (factor left out) could not differ there.
Here the guard is a mutant that does differ: the factor replaced by -1 (5 mod 6). CRAM run: the unchanged contract module is loaded by cram_preflight, which prints the setup and runs the
four controls before any data. Each written state X is loaded directly (State.ingest); K is derived at the read; the integer oracle (floor division) is the reference only."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
from cram_preflight import preflight
import cy_gen

TID = "CY2b"
R = Run(TID, "CRAM run (unchanged contract module; K_overlap guard at sister 36)")
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(cy_gen.prereg_text(TID).encode("utf-8")).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}
M = 30030
SIS_A = (260, 365, 584, 819, 242, 36, 37, 73, 1332)


def f(n):
    return "{:,}".format(n)


XS = set(-10 ** 7 + 500 * i for i in range(40000)) | set(range(-700, 701))
for m in range(-40, 41):
    for t in (-1, 0, 1):
        for d in (36, 37, 1332):
            XS.add(d * m + t)
XS = sorted(XS)

R.node("CY2b.1", N["CY2b.1"][1], N["CY2b.1"][2])
CA, cfgA = preflight("configuration A (as in CY2): agenda + cylinder (36, 37, 73, 1332)", sisters=SIS_A, reads=["K_overlap at sister 36"])
R.gate("preflight returned", True, "coverage and the four controls passed (printed above)")
exceptions = 0
mut_set = set()
for X in XS:
    st = CA.State.ingest(cfgA, X, "cy2b", 0)
    q, a_red = st.K_overlap(36)
    want = (X // M) % 6
    if a_red != 6 or q != want:
        exceptions += 1
    s, g = st.sis[36].val, st.g.val
    if (5 * ((s - g) // 6)) % 6 != want:                  # mutant: the factor replaced by -1 (5 mod 6)
        mut_set.add(X)
want_set = set(X for X in XS if (X // M) % 6 not in (0, 3))
R.eq("distinct X", len(XS), 41870)
R.eq("exceptions to K_overlap(36) = (X // 30030) mod 6", exceptions, 0)
R.eq("pow(5005, -1, 6)", pow(5005, -1, 6), 1)
R.eq("mutant disagrees exactly at the X with (X // 30030) mod 6 not in {0, 3}", mut_set == want_set, True)
R.gate("mutant -1 (5 mod 6) differs from the true factor and disagrees somewhere", len(mut_set) > 0, "disagrees with the oracle at %s of %s X" % (f(len(mut_set)), f(len(XS))))
R.obs("%s X; 0 exceptions; factor 1; the mutant disagrees at %s X, the set equal to the independently defined one (%s X)" % (f(len(XS)), f(len(mut_set)), f(len(want_set))))
R.finish()
