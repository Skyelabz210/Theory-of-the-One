"""N6b run.py: repair of the N6.2c truncated-signature mutant (successor of N6). Offline exact-integer batch (not a CRAM run).
Integers only. prereg.md (registered) fixes the claims, gates and windows."""
import sys
import time
from collections import Counter

RESULTS = []


def show(x):
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, int):
        return "{:,}".format(x)
    if isinstance(x, (list, tuple)):
        return "(" + ", ".join(show(i) for i in x) + ")"
    return str(x)


class Node:
    def __init__(self, nid, window):
        self.nid, self.ok, self.t0 = nid, True, time.monotonic_ns()
        print("\n== %s [offline exact-integer batch] ==" % nid)
        print("   window: %s" % window)

    def eq(self, label, got, want):
        good = (got == want)
        self.ok = self.ok and good
        print("   gate  %-64s got %s | want %s | %s" % (label, show(got), show(want), "OK" if good else "MISMATCH"))

    def true(self, label, cond, detail=""):
        self.ok = self.ok and bool(cond)
        print("   gate  %-64s %s %s" % (label, "OK" if cond else "FAILED", detail))

    def rec(self, label, value):
        print("   recorded %-58s %s" % (label, show(value)))

    def finish(self):
        st = "PASS" if self.ok else "FAIL"
        print("   elapsed_ms %s" % show((time.monotonic_ns() - self.t0) // 10 ** 6))
        print("RESULT %s %s" % (self.nid, st))
        RESULTS.append((self.nid, st))


X = [W % 77 for W in range(1001)]
Y = [W % 143 for W in range(1001)]
F77 = [(a, b) for a in range(77) for b in range(77)]
F143 = [(a, b) for a in range(143) for b in range(143)]
G285 = sorted({(1, b) for b in range(143)} | {(c, 0) for c in range(143)})


def sig_counters(S):
    s77 = Counter(bytes(((a * X[W] + b) % 77) % 11 for W in S) for (a, b) in F77)
    s143 = Counter(bytes(((a * Y[W] + b) % 143) % 11 for W in S) for (a, b) in F143)
    return s77, s143


def count_set(S):
    s77, s143 = sig_counters(S)
    return sum(s77[k] * s143[k] for k in s77 if k in s143), len(s77), len(s143), s77


def n6b1():
    nd = Node("N6b.1", "S_k = {0..k-1} for k in 1,2,3,4; M_11 = multiples of 11 below 1,001 (91 pairs); the full set; all 5,929 x 20,449 = 121,242,121 map pairs by exact class grouping")
    nd.eq("affine maps of Z/77, Z/143 and pairs", (len(F77), len(F143), len(F77) * len(F143)), (5929, 20449, 121242121))
    full = count_set(range(1001))
    nd.eq("a. count(full) (the N6.2c value) and signature vectors on the 77 side", (full[0], full[1]), (1002001, 121))
    m1 = count_set(range(1))
    mm = count_set(range(0, 1001, 11))
    nd.eq("size of M_11 (multiples of 11 below 1,001)", len(range(0, 1001, 11)), 91)
    nd.eq("b. MUTANT S_1: count and signature vectors (77 side, 143 side)", (m1[0], m1[1], m1[2]), (11022011, 11, 11))
    nd.eq("b. MUTANT M_11: count and signature vectors (77 side, 143 side)", (mm[0], mm[1], mm[2]), (11022011, 11, 11))
    nd.true("b. both mutants are refused: counts exceed 1,002,001", m1[0] > 1002001 and mm[0] > 1002001)
    nd.eq("closed form 11 * 539 * 1,859 (539 = 7*77 maps of Z/77, 1,859 = 13*143 maps of Z/143 per intercept class)", 11 * (7 * 77) * (13 * 143), 11022011)
    for k in (2, 3, 4):
        r = count_set(range(k))
        nd.eq("c. equivalent mutant S_%d: count and signature vectors (77 side, 143 side)" % k, (r[0], r[1], r[2]), (1002001, 121, 121))
    return nd.finish()


def n6b2():
    nd = Node("N6b.2", "slice: f over all 5,929 affine maps of Z/77 x g over 285 maps of Z/143 = 1,689,765 pairs; D2 restricted to S_k, literal with early exit")
    for k, want in ((1, 153615), (2, 13965), (3, 13965)):
        lit = 0
        for (a1, b1) in F77:
            for (a2, b2) in G285:
                ok = True
                for W in range(k):
                    if ((a1 * X[W] + b1) % 77 - (a2 * Y[W] + b2) % 143) % 11:
                        ok = False
                        break
                lit += ok
        s77, _ = sig_counters(range(k))
        grp = sum(s77[bytes(((a2 * Y[W] + b2) % 143) % 11 for W in range(k))] for (a2, b2) in G285)
        nd.eq("S_%d: literal count and grouping count over the slice (285 maps of 143, 1,689,765 pairs)" % k, (lit, grp), (want, want))
    nd.eq("285 * 539 and 285 * 49", (285 * 539, 285 * 49), (153615, 13965))
    return nd.finish()


def main():
    print("N6b run: repair of the N6.2c truncated-signature mutant; offline exact-integer batch (not a CRAM run).")
    for fn in (n6b1, n6b2):
        try:
            fn()
        except Exception as e:
            print("EXCEPTION %r" % (e,))
            RESULTS.append((fn.__name__, "FAIL"))
    print("\n== SUMMARY ==")
    for nid, st in RESULTS:
        print("  %-8s %s" % (nid, st))
    return 1 if any(st == "FAIL" for _, st in RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main())
