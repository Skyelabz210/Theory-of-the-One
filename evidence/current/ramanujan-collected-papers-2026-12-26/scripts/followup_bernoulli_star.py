"""Follow-up of the star-adjacency signal in P01-R28 (his eq (23)): X(m) = 2(2^m-1)B_m/(m/2), m = 4n+2.
His theorem pins X = 1 on lanes 2, 3, 5. Measured here: on lanes 7, 11, 13 the reading of X is periodic in m with
period p - 1, so X = 1 (mod 30030), i.e. X sits at +1 beside the star M*K, on fixed classes of m mod 60.
Also measured: for 4 | m, X4(m) = 2(2^m-1)B_m/(m/2^v), v = v2(m), equals 2^(v-2) (mod 15)."""
import sys, os, json
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cram_contract as C
from cram_match import SISTERS
def bernoulli_upto(N):                     # B_0..B_N exact, B_1 = -1/2 (only even indices used)
    A = [0] * (N + 1); B = []
    for m in range(N + 1):
        A[m] = Fraction(1, m + 1)
        for j in range(m, 0, -1): A[j - 1] = j * (A[j - 1] - A[j])
        B.append(A[0])
    return B
if __name__ == "__main__":
    ROOT = sys.argv[1]; NMAX = 1202
    B = bernoulli_upto(NMAX)
    cfg = C.Config(SISTERS)
    lane = {7: {}, 11: {}, 13: {}}; one = []; cls = set(); bad_period = 0
    for m in range(2, NMAX + 1, 4):
        X = 2 * (2 ** m - 1) * B[m] / Fraction(m // 2)
        assert X.denominator == 1; X = X.numerator
        st = C.State.ingest(cfg, X, "P01-R28", m)            # written state, CRAM readings
        g = st.g.val
        assert g % 30 == 1
        for p in (7, 11, 13):
            key = m % (p - 1); v = st.lanes[p].val
            if lane[p].setdefault(key, v) != v: bad_period += 1
        if g == 1: one.append(m); cls.add(m % 60)
    pred = sorted(c for c in range(2, 60, 4) if all(lane[p][c % (p - 1)] == 1 for p in (7, 11, 13)))
    law = {}
    for m in range(4, NMAX + 1, 4):
        v = (m & -m).bit_length() - 1
        X = 2 * (2 ** m - 1) * B[m] / Fraction(m >> v)
        assert X.denominator == 1
        law.setdefault(v, set()).add((X.numerator % 15, pow(2, v - 2, 15)))
    out = dict(m_range=f"m = 2..{NMAX}, m = 2 mod 4", lane_period_violations=bad_period,
               lane_tables={p: {k: lane[p][k] for k in sorted(lane[p])} for p in lane},
               m_with_X_equal_1_mod_30030=one, classes_mod_60_observed=sorted(cls), classes_mod_60_predicted=pred,
               four_divides_m_law={v: sorted(s) for v, s in sorted(law.items())})
    json.dump(out, open(os.path.join(ROOT, "outputs", "followup_bernoulli_star.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("lane_period_violations", "classes_mod_60_observed", "classes_mod_60_predicted")}),
          len(one), "hits;", {v: s for v, s in out["four_divides_m_law"].items()})
