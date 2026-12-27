"""Wide-window follow-up of the lock atlas: the same forced-class reading on 20,000 addresses, for tau and the
named products of paper 18 (R18-0221, R18-0229).  Residue-native throughout: every tray holds the series
reduced on its own modulus (exact integer convolution, reduced after each product); an address is called
live when some tray other than the lane's reads non-zero there, so a lock is "this lane reads 0 while the
integer is visibly non-zero elsewhere".  No judge and no integer read is needed for the classes."""
import numpy as np

W_LANES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
W_TRAY_OF = {2: 2, 3: 3, 5: 5, 7: 7, 11: 11, 13: 13, 17: 17, 19: 19, 23: 115, 29: 203, 31: 341, 37: 481}
W_TRAYS = (2, 3, 5, 7, 11, 13, 17, 19, 34, 57, 115, 203, 341, 481, 30031)


def w_f(m, n):
    a = np.zeros(n, dtype=np.int64)
    a[0] = 1
    k = 1
    while k * (3 * k - 1) // 2 < n:
        s = -1 if k % 2 else 1
        for e in (k * (3 * k - 1) // 2, k * (3 * k + 1) // 2):
            if e < n:
                a[e] = (a[e] + s) % m
        k += 1
    return a


def w_mul(a, b, m, n):
    return np.convolve(a[:n], b[:n])[:n] % m


def w_pow(a, k, m, n):
    out = None
    base = a[:n].copy()
    while k:
        if k & 1:
            out = base.copy() if out is None else w_mul(out, base, m, n)
        k >>= 1
        if k:
            base = w_mul(base, base, m, n)
    return out


def w_dil(a, d, n):
    out = np.zeros(n, dtype=np.int64)
    k = (n + d - 1) // d
    out[::d] = a[:k]
    return out


def w_shift(a):
    return np.concatenate([np.zeros(1, dtype=np.int64), a[:-1]])


def w_products(m, n):
    f = w_f(m, n)
    fp = lambda k, d=1: w_dil(w_pow(f, k, m, (n + d - 1) // d + 1), d, n)
    out = {}
    out['tau(n): x f(x)^24'] = w_shift(w_pow(f, 24, m, n))
    out['Psi_2(n): x f(x^12)^2'] = w_shift(fp(2, 12))
    out['Psi_4(n): x f(x^6)^4'] = w_shift(fp(4, 6))
    out['Psi_6(n) = chi(n): x f(x^4)^6'] = w_shift(fp(6, 4))
    out['Psi_8(n): x f(x^3)^8'] = w_shift(fp(8, 3))
    out['Psi_12(n) = Omega(n): x f(x^2)^12'] = w_shift(fp(12, 2))
    out['P(n): x f(x^2)^4 f(x^4)^4'] = w_shift(w_mul(fp(4, 2), fp(4, 4), m, n))
    out['chi_4(n): x f(x)^4 f(x^2)^2 f(x^4)^4'] = w_shift(w_mul(w_mul(fp(4), fp(2, 2), m, n), fp(4, 4), m, n))
    out['Theta(n): x f(x)^8 f(x^2)^8'] = w_shift(w_mul(fp(8), fp(8, 2), m, n))
    return out


def run_wide(n=20000):
    per_tray = {m: w_products(m, n) for m in W_TRAYS}
    names = list(per_tray[2].keys())
    rows = []
    for name in names:
        nz_any = {m: per_tray[m][name] != 0 for m in W_TRAYS}
        for l in W_LANES:
            tray = W_TRAY_OF[l]
            v = per_tray[tray][name] % l
            live = np.zeros(n, dtype=bool)
            for m in W_TRAYS:
                if m != tray:
                    live |= nz_any[m]
            sq = {(a * a) % l for a in range(l)}
            forced, live_by = [], {}
            for r in range(l):
                cls = v[r::l]
                lv = int(np.count_nonzero(live[r::l]))
                if not np.count_nonzero(cls) and lv:
                    forced.append(r)
                    live_by[r] = lv
            nonres = [r for r in range(1, l) if r not in sq]
            rows.append(dict(sequence=name, lane=l, addresses=n,
                             reading_at_address_equal_to_the_lane=int(v[l]),
                             forced_classes=' '.join(map(str, forced)),
                             live_addresses_by_class=' '.join(f'{r}:{live_by[r]}' for r in forced),
                             multiples_forced=int(0 in forced), live_at_multiples=live_by.get(0, 0),
                             nonresidues_forced=int(bool(nonres) and all(r in forced for r in nonres)),
                             live_at_nonresidues=sum(live_by.get(r, 0) for r in nonres) if all(r in forced for r in nonres) else 0,
                             lane_mod_4=l % 4, lane_mod_3=l % 3))
    return rows, per_tray
