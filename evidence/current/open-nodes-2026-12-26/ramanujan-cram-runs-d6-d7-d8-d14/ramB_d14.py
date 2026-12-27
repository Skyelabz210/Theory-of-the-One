"""ramB node D14: the table of sums of 2 s squares at s = 21 (42 squares, five products) by the multiply-add on the trays, with
the coefficients read at the boundary by the contract, and a coefficient that is past the first lift read at the next lift.

Exec()ed into the harness namespace after cram_ramanujan.py ... d1_squares_transduce.py and ramB_bigtray.py.
Pre-registered by the coordinator before any run: with E_21 = 370371188237525 on the left, the last coefficient is 1048576.
Gate: equal, and the line holds on every tray; a coefficient past the first lift is read at the next lift.
The judge (exact integers by a different multiplication, kept outside the tray path) was run in its own cell first; its five raw
coefficients are passed in as JUDGE_RAW and used only to compare with what the contract read."""
import time, json, re, csv
from math import gcd
from functools import reduce
from fractions import Fraction


def setup_lines(B, log):
    log(f'  primary S6 = {S6}, M = {M}, unbroken; extension lanes (declared, d = gcd(M, A) = 1) {EXT}; star pair {ADJ} and its other orientation {LOW}')
    for a in SIS:
        d = gcd(M, a)
        outside = a // d
        log(f'  sister {a}: d = gcd(M, A) = {d}, guards lane {d}, carries the outside lane {outside}')
    log('  coverage of the six lanes by the six sisters: ' + str(sorted(gcd(M, a) for a in SIS)))
    log('  starting offset: address 0 of each series (constant term); the n-th product starts at address n with reading 1 (checked on every tray below); '
        'source: R18-0297 (146), R18-0298 (147) of paper 18, continued to s = 21')
    log('  declared dependent registers: the outside primes 17, 19 (extension trays), 23, 29, 31, 37 (carried by sisters 115, 203, 341, 481); the lifted trays '
        f'P_1 = {RUNG1[0]} with P_1 + 1, P_1 - 1 and, where a coefficient needs it, P_2 = P_1 (P_1 + 1) with P_2 + 1, P_2 - 1; each runs on its own modulus')


def orders_at_cusps(sx):
    """order of q^(n) f^b(-q) f^a(q^2) at the cusps infinity, 0, 1/2 of Gamma_0(4), as eta(tau)^(-b) eta(2 tau)^(3b + a) eta(4 tau)^(-b);
    exact fractions (orders in the cusp's local parameter times its width, the usual (N/24) sum)"""
    out = []
    nt = (sx - 1) // 4
    for n in range(1, nt + 1):
        b, a = 4 * sx - 24 * n, 24 * n - 2 * sx
        r = {1: -b, 2: 3 * b + a, 4: -b}
        def order(d):
            return Fraction(4, 24) * sum(Fraction(gcd(d, dl) ** 2 * rr, gcd(d, 4 // d) * d * dl) for dl, rr in r.items())
        out.append((n, b, a, order(4), order(1), order(2)))
    return out


def run_d14(B, SIGT, JUDGE_RAW, log, sx=21):
    t00 = time.time()
    N = B.N
    c = c_delta(sx)
    num = c.numerator
    nt = (sx - 1) // 4
    log(f'node D14: s = {sx}, 2s = {2 * sx} squares, {nt} products, E_{sx} = {num}; N = {N} addresses; trays of the shell run: {len(TRAYS)}')
    B.tns = make_ns(T, SIGT)
    log(f'  small-tray namespace built ({time.time() - t00:.1f} s)')
    r = native_line(B, sx)                                           # multiply-add on the 20 trays; reads at the shell and the first lift
    log(f'  multiply-add on the {len(TRAYS)} trays of the harness done ({time.time() - t00:.1f} s): non-zero residues of V - sum k_n P_n over {len(TRAYS)} trays x {N} addresses: {r["tray_bad"]}; '
        f'every product starts with reading 1 at its own address on every tray: {r["unit"]}')
    log(f'  coefficients read by the contract at the shell / first lift: lift per coefficient (None = past the first lift) {r["rungs"]}')
    k = r['k']
    KT = T.const(0)
    for m in TRAYS:
        for n in range(1, nt + 1):
            KT.c[m][n] = k[m][n - 1]
    raw = list(r['raw'])
    rungs = list(r['rungs'])
    unread = [n for n in range(1, nt + 1) if raw[n - 1] is None]
    log(f'  coefficients past the first lift: addresses {unread}')
    bigs = []
    big_bad = {}
    big_secs = {}
    t = 2
    while unread and t <= 6:
        t1 = time.time()
        mods = star_moduli(t)
        log(f'  next lift t = {t}: P_{t} = {mods[0]}  (= P_{t - 1} (P_{t - 1} + 1));  trays P_{t}, P_{t} + 1, P_{t} - 1 run the same map on their own moduli ({mods[0].bit_length()} bits)')
        ch = chain_on_trays(sx, mods)
        bigs.append((t, ch['KT']))
        big_bad[t] = ch['bad']
        big_secs[t] = round(time.time() - t1, 1)
        log(f'    rung {t} chain: {big_secs[t]} s; non-zero residues of V - sum k_n P_n over 3 trays x {N} addresses: {ch["bad"]}; products start with reading 1: {ch["unit"]}')
        for n in list(unread):
            rung, X = ladder_read(B, KT, bigs, n, f'coefficient {n} of f_{2 * sx}')
            if rung is not None and rung >= 2:
                raw[n - 1] = X
                rungs[n - 1] = rung
                unread.remove(n)
        t += 1
    log(f'  lifts that read the five coefficients: {rungs}')
    still = [n for n in range(1, nt + 1) if raw[n - 1] is None]
    if still:
        log(f'  BLOCKED: addresses {still} not read by lift 6')
        return dict(raw=raw, rungs=rungs, blocked=still)
    differ = [n for n in range(1, nt + 1) if raw[n - 1] != JUDGE_RAW[n - 1]]
    log(f'  reads that differ from the judge\'s integers: {len(differ)} {differ}')
    log(f'  rung the contract\'s interval test gives for each judge integer: {[needed_rung(B, x) for x in JUDGE_RAW]}  (equal to the lift that read it: {[needed_rung(B, x) for x in JUDGE_RAW] == rungs})')
    raw_left = 2 * num
    g = reduce(gcd, raw, raw_left)
    left, coefs = raw_left // g, [x // g for x in raw]
    exps = [(4 * sx - 24 * n, 24 * n - 2 * sx) for n in range(1, nt + 1)]
    line = f'{left} f_{2 * sx}(q) = ' + ' + '.join(f'{kk} f^{b}(-q) f^{a}(q^2)' for kk, (b, a) in zip(coefs, exps))
    log('  line: ' + line)
    log(f'  pre-registered: E_21 on the left: {left == 370371188237525}; last coefficient 1048576: {coefs[-1] == 1048576} (last = {coefs[-1]})')
    total_bad = r['tray_bad'] + sum(big_bad.values())
    log(f'  the line holds on every tray: {len(TRAYS)} trays of the shell run + {3 * len(bigs)} trays above the first lift, {N} addresses each; non-zero residues in all: {total_bad}')
    # the lane criterion on the small trays (the repo's transduction_lane_iff with the multiplier)
    cs, ag, st = lane_criterion(r)
    log(f'  lane criterion on the multiply-add: {cs} shifted cases on {len(TRAYS)} trays, {ag} agree with d = 0 mod b / gcd(m, b), the coefficient stayed right in {st}')
    log(f'  multipliers m_ni used: {r["multipliers"][1:]}')
    log(f'node D14 total {time.time() - t00:.1f} s')
    r.update(raw=raw, rungs=rungs, left=left, coefs=coefs, exps=exps, line=line, big_bad=big_bad, big_secs=big_secs, differ=differ, total_bad=total_bad,
             lane_criterion=(cs, ag, st), ladder=[t for t, _ in bigs])
    return r
