"""Find, by exact linear algebra over Q, every linear relation among a family of q-series.

Used for:
  * the 5th-order first group: control (must recover the four relations in the letter);
  * the 5th-order second group: the letter says only "has got similar relations as above";
    we recover them from the coefficients;
  * the 7th order: the letter says the three functions "are not related to each other";
    we test that no linear relation exists among them (with 1 and theta-type products).
All arithmetic is in Python Fractions (exact rationals), no floats.
"""
import sys
from fractions import Fraction
from qseries import *
from mock import *

N = int(sys.argv[1]) if len(sys.argv) > 1 else 400


def nullspace(vectors, names):
    """vectors: list of series (length N+1). Returns basis of {c : sum c_i v_i = 0} over Q."""
    m = len(vectors)
    rows = [[Fraction(vectors[j][i]) for j in range(m)] for i in range(len(vectors[0]))]
    piv_cols, r = [], 0
    for c in range(m):
        p = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                fac = rows[i][c]
                rows[i] = [x - fac * y for x, y in zip(rows[i], rows[r])]
        piv_cols.append(c)
        r += 1
    free = [c for c in range(m) if c not in piv_cols]
    basis = []
    for fc in free:
        vec = [Fraction(0)] * m
        vec[fc] = Fraction(1)
        for i, pc in enumerate(piv_cols):
            vec[pc] = -rows[i][fc]
        basis.append(vec)
    return basis, len(piv_cols)


def show(basis, names):
    from math import lcm
    out = []
    for v in basis:
        L = lcm(*[x.denominator for x in v if x != 0])
        terms = [(int(x * L), n) for x, n in zip(v, names) if x != 0]
        out.append("  0 = " + " ".join(f"{c:+d}*[{n}]" for c, n in terms))
    return out


def qinv(a):
    return shift(a, -1)


def run(title, fam):
    names = [n for n, _ in fam]
    vecs = [v for _, v in fam]
    basis, rank = nullspace(vecs, names)
    print(f"\n== {title}: {len(names)} series, rank {rank}, {len(basis)} independent relation(s), depth q^{N}")
    for line in show(basis, names):
        print(line)
    return basis


one_ = one(N)
th4 = theta4(N)

# ---- group 1 (control) ----
f0_, ph0, ps0, ch0, F0_ = f0(N), phi0(N), psi0(N), chi0(N), F0(N)
fam1 = [("1", one_), ("f0(-q)", neg_q(f0_)), ("f0(q)", f0_), ("phi0(-q)", neg_q(ph0)),
        ("phi0(-q^2)", dilate(neg_q(ph0), 2)), ("psi0(-q)", neg_q(ps0)), ("psi0(q)", ps0),
        ("chi0(q)", ch0), ("F0(q)", F0_), ("F0(q^2)", dilate(F0_, 2)),
        ("theta4(q)G(q)", mul(th4, G_RR(N))),
        ("q psi_R(q^2) H(q^4)", shift(mul(dilate(psi_R(N), 2), dilate(H_RR(N), 4)), 1))]
run("5th order group 1 (control: letter states 4 relations)", fam1)

# ---- group 2 (the letter: 'similar relations as above', none written) ----
f1_, ph1, ps1, ch1, F1_ = f1(N), phi1(N), psi1(N), chi1(N), F1(N)
fam2 = [("1", one_), ("f1(-q)", neg_q(f1_)), ("f1(q)", f1_),
        ("q^-1 phi1(-q)", qinv(neg_q(ph1))), ("q^-2 phi1(-q^2)", shift(dilate(neg_q(ph1), 2), -2)),
        ("psi1(-q)", neg_q(ps1)), ("psi1(q)", ps1), ("chi1(q)", ch1),
        ("F1(q)", F1_), ("F1(q^2)", dilate(F1_, 2)), ("q^2 F1(q^2)", shift(dilate(F1_, 2), 2)),
        ("theta4(q)H(q)", mul(th4, H_RR(N))),
        ("psi_R(q^2) G(q^4)", mul(dilate(psi_R(N), 2), dilate(G_RR(N), 4)))]
run("5th order group 2 (relations recovered from coefficients)", fam2)


def with_shifts(fam, ds=(-2, -1, 0, 1, 2)):
    out = []
    for n, v in fam:
        for d in ds:
            if d < 0 and any(v[:(-d)]):
                continue
            out.append((n if d == 0 else f"q^{d} {n}", shift(v, d)))
    return out


base2 = [("1", one_), ("f1(-q)", neg_q(f1_)), ("phi1(-q)", neg_q(ph1)), ("phi1(-q^2)", dilate(neg_q(ph1), 2)),
         ("psi1(-q)", neg_q(ps1)), ("chi1(q)", ch1), ("F1(q)", F1_), ("F1(q^2)", dilate(F1_, 2)),
         ("theta4(q)H(q)", mul(th4, H_RR(N))), ("psi_R(q^2) G(q^4)", mul(dilate(psi_R(N), 2), dilate(G_RR(N), 4)))]
run("5th order group 2, every q-shift -2..2 allowed", with_shifts(base2))

# ---- seventh order independence ----
A, B, C = F7_0(N), F7_1(N), F7_2(N)
fam7 = [("1", one_), ("F7_0 (i)", A), ("F7_1 (ii)", B), ("F7_2 (iii)", C)]
run("7th order: (i),(ii),(iii) with constants", fam7)
fam7b = fam7 + [("theta3(q)", theta3(N)), ("theta4(q)", th4), ("theta4(q^7)", dilate(th4, 7)),
                ("1/(q;q)_inf", inv_poch_inf(1, 1, N)), ("(q^7;q^7)/(q;q)", mul(euler(N, 7), inv_poch_inf(1, 1, N))),
                ("(q^7;q^7)^2/(q;q)", mul(mul(euler(N, 7), euler(N, 7)), inv_poch_inf(1, 1, N)))]
run("7th order with a few modular forms (theta-type products) added", fam7b)
