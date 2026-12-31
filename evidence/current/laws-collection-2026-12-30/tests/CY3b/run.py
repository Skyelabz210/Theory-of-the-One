"""CY3b: follow-up to CY3.7 (corrected gate on the refusing sister). CRAM run: the unchanged contract module is loaded by cram_preflight, which prints the setup and runs the
four controls before any data. Each written state X is loaded directly (State.ingest); the shifted anchor reading is the only change; the refusing sister is parsed from the
contract's own refusal message. The formula is the independent model (no contract code). Exact integers only."""
import hashlib, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
from gatekit import Run
from cram_preflight import preflight
import cy_gen

TID = "CY3b"
R = Run(TID, "CRAM run (unchanged contract module; refusing sister of the edge-class mutants at P = 30,030)")
reg = open(os.path.join(HERE, "prereg.md"), "rb").read()
if hashlib.sha256(reg).hexdigest() != hashlib.sha256(cy_gen.prereg_text(TID).encode("utf-8")).hexdigest():
    raise SystemExit("prereg.md differs from the text the specification generates: refusing to run")
print("preregistration text sha256 %s (the registered file equals the regenerated text)" % hashlib.sha256(reg).hexdigest())
N = {n[0]: n for n in cy_gen.cy_spec_all.T[TID]["nodes"]}
P, A = 30030, 30031
K = P // 2 - 1
LO, HI = -K * P, K * P + P - 1
AGENDA = (260, 365, 584, 819, 242)
ORD = AGENDA + (30029,)
MUT = (365, 260, 584, 819, 242, 30029)


def signed(c, n):
    return c if 2 * c < n else c - n


def first_view(X, d, order):
    q, a = divmod(X, A)
    dp = (a + d) % A - a
    kap = signed((q - dp) % P, P)
    j = (kap - (q - dp)) // P
    for m in order:
        if (P * (dp - A * j)) % m:
            return m
    return None


def f(n):
    return "{:,}".format(n)


R.node("CY3b.1", N["CY3b.1"][1], N["CY3b.1"][2])
C, cfg = preflight("agenda configuration (260, 365, 584, 819, 242)", sisters=AGENDA, reads=["the P - 1 witness classes at P = 30,030 (refusing sister)"])
R.gate("preflight returned", True, "coverage and the four controls passed (printed above)")
cls = [(A * K + a, P - 1) for a in (0, 1)]
for q in (K - 1, K):
    cls += [(A * q + a, P - 1) for a in range(2, A) if LO <= A * q + a <= HI]
cls += [(A * (-K) + a, 2) for a in range(0, P - 1) if LO <= A * (-K) + a <= HI]
samp = [(-450000000 + 450000 * i, d) for i in range(2000) for d in (1, 2, 30029, 30030)]
R.eq("class mutants", len(cls), 60060)
R.eq("sample mutants", len(samp), 8000)
admitted = 0
parse_fail = 0
by_cls, by_samp = Counter(), Counter()
disagree_formula = 0
disagree_order = 0
for tag, pairs in (("class", cls), ("sample", samp)):
    for X, d in pairs:
        st = C.State.ingest(cfg, X, "cy3b", 0)
        m = st.but(adj=C.Reading(A, st.adj.val + d, st.source, st.event))
        try:
            m.admit()
            admitted += 1
            continue
        except Exception as e:
            if type(e).__name__ != "ContractViolation":
                raise
            msg = str(e)
        if "(T03f)" not in msg or "defect D_" not in msg:
            parse_fail += 1
            continue
        got = int(msg.split("defect D_")[1].split()[0])
        if got != first_view(X, d, ORD):
            disagree_formula += 1
        if first_view(X, d, MUT) != got:
            disagree_order += 1
        if tag == "class":
            by_cls[got] += 1
        else:
            by_samp[(d, got)] += 1
R.eq("admitted mutants", admitted, 0)
R.eq("refusals that are not a defect refusal", parse_fail, 0)
R.eq("refusing sister differs from the formula's first non-zero view in", disagree_formula, 0)
R.eq("class mutants: refusing sister counts", dict(by_cls), {260: 60060})
R.eq("sample mutants: counts by (shift, refusing sister)", dict(by_samp), {(1, 260): 2000, (30030, 260): 2000, (2, 365): 2000, (30029, 365): 2000})
R.eq("mutant order (365, 260, 584, 819, 242, 30029): mutants where it names a different sister than the contract", disagree_order, 64060)
R.gate("the reordered mutant differs somewhere (vacuity guard)", disagree_order > 0, "differs at %s of %s mutants" % (f(disagree_order), f(len(cls) + len(samp))))
R.obs("%s mutants, 0 admitted; class mutants %s; sample by (shift, sister) %s; the formula names the refusing sister in all (differences %d); the reordered mutant differs at %s" % (
    f(len(cls) + len(samp)), dict(by_cls), dict(sorted(by_samp.items())), disagree_formula, f(disagree_order)))
R.finish()
