"""ramB_d6_d7_analysis.py -- nodes D6 and D7 of the friction table (Ramanujan solo papers on the CRAM trays).
Reads the nine named products of paper 18 (R18-0221, R18-0229) on 15 trays at N addresses (files written by
ramB_gen_wide.c, one tray per run, each tray on its own modulus), and asks the lock atlas' question on N addresses.
Integers only.  A float never appears: counts, residues and addresses are integers.
Usage (inside a Claude Science cell):  exec(open('ramB_d6_d7_analysis.py').read())  with WDIR, N, OUT set before.
"""
import numpy as np, csv, os, itertools
from math import gcd

W_TRAYS = (2, 3, 5, 7, 11, 13, 17, 19, 34, 57, 115, 203, 341, 481, 30031)
TRAY_OF = {2: 2, 3: 3, 5: 5, 7: 7, 11: 11, 13: 13, 17: 17, 19: 19, 23: 115, 29: 203, 31: 341, 37: 481}   # the tray that carries each lane
W_LANES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
ATLAS_LANES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
PRODUCTS = ['tau(n): x f(x)^24', 'Psi_2(n): x f(x^12)^2', 'Psi_4(n): x f(x^6)^4', 'Psi_6(n) = chi(n): x f(x^4)^6',
            'Psi_8(n): x f(x^3)^8', 'Psi_12(n) = Omega(n): x f(x^2)^12', 'P(n): x f(x^2)^4 f(x^4)^4',
            'chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4', 'Theta(n): x f(x)^8 f(x^2)^8']
# the names the 2,000-address atlas file uses for the same series
ATLAS_NAME = {'tau(n)': 0, 'Psi_2(n): x f(x^12)^2': 1, 'Psi_4(n): x f(x^6)^4': 2, 'Psi_6(n): x f(x^4)^6': 3, 'chi(n): f^6(x^4)': 3,
              'Psi_8(n): x f(x^3)^8': 4, 'Psi_12(n): x f(x^2)^12': 5, 'Omega(n): f^12(x^2)': 5, 'P(n): f^4(x^2) f^4(x^4)': 6,
              'chi_4(n): f^4(x) f^2(x^2) f^4(x^4)': 7, 'Theta(n): f^8(x) f^8(x^2)': 8}


def load_product(p):
    """the 15 tray readings of product p: dict tray -> int32 array of N values in [0, tray)"""
    return {m: np.fromfile(f'{WDIR}/p{p}_m{m}.u16', dtype=np.uint16).astype(np.int32) for m in W_TRAYS}


def phase_locks(A):
    """T05 on whole arrays: every pair of trays agrees modulo gcd(m_i, m_j) at every address. Returns (pairs tested, violations)"""
    pairs = viol = 0
    for mi, mj in itertools.combinations(W_TRAYS, 2):
        d = gcd(mi, mj)
        if d == 1:
            continue
        pairs += 1
        viol += int(np.count_nonzero((A[mi] - A[mj]) % d))
    return pairs, viol


def lane_reading(A, l):
    return A[TRAY_OF[l]] % l


def live_other(A, l):
    """an address is live for lane l when some tray other than l's own tray reads non-zero there (no judge used)"""
    own = TRAY_OF[l]
    cnt = np.zeros(len(A[own]), dtype=np.int16)
    for m in W_TRAYS:
        if m != own:
            cnt += (A[m] != 0)
    return cnt > 0


def d6_rows(p, A):
    rows = []
    for l in W_LANES:
        v = lane_reading(A, l)
        lv = live_other(A, l)
        mult = v[0::l]
        nzm = int(np.count_nonzero(mult))
        first = int(np.argmax(mult != 0)) * l if nzm else ''
        firstv = int(mult[np.argmax(mult != 0)]) if nzm else ''
        rows.append(dict(product=PRODUCTS[p], lane=l, addresses=len(v), multiples=len(mult), nonzero_readings_at_multiples=nzm,
                         first_multiple_with_nonzero_reading=first, that_reading=firstv,
                         multiples_forced=int(nzm == 0), live_at_multiples=int(np.count_nonzero(lv[0::l])),
                         lane_mod_4=l % 4, lane_mod_3=l % 3))
    return rows


def atlas_rows(p, A, minlen=15):
    """the lock atlas rule of the earlier run, on N addresses: for each value lane l and class modulus c, the classes r of the
    address mod c at which lane l reads 0 at every address (class length >= 15); live = addresses in those classes where
    some other tray reads non-zero."""
    rows = []
    for l in ATLAS_LANES:
        v = lane_reading(A, l)
        nzv = v != 0
        lv = live_other(A, l)
        nz_total = int(np.count_nonzero(nzv))
        if nz_total == 0:
            rows.append(dict(p=p, value_lane=l, class_modulus='', forced_classes='reads 0 at every address', live_addresses=0, nonzero_on_lane=0))
            continue
        for c in ATLAS_LANES:
            forced = [r for r in range(c) if len(nzv[r::c]) >= minlen and not nzv[r::c].any()]
            if forced and len(forced) < c:
                live = sum(int(np.count_nonzero(lv[r::c])) for r in forced)
                rows.append(dict(p=p, value_lane=l, class_modulus=c, forced_classes=' '.join(map(str, forced)), live_addresses=live, nonzero_on_lane=nz_total))
    return rows


def classify(live, thin_below=15):
    return 'lock: non-zero integers that the lane reads as 0' if live >= thin_below else (
        'the integer itself is 0 there (support of the series)' if live == 0 else f'thin: under {thin_below} addresses carry a non-zero integer')
