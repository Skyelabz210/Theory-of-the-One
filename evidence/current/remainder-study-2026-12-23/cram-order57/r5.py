"""Result (4) through CRAM: R-1 (present-prime closure, same function) and R-5 (the order-3 R-4 form at absent primes,
orders 5 and 7), with the l = 179 (B) lead read in full.
Each coefficient of the family is ingested once (cfg_coef). For every cell, D = Q:X(l^2 n + r) - s Q:Y(n + t) is formed
lanewise from the two trays (A / S operators on every modulus) as its own written state and admitted.
The index sources n and N_Y(n) = den (n + d_Y) are ingested once per family on the index tray (one 22*l sister per
locus prime); the loci l | N_Y(n+t), l | n, l | (n+t) are read by transduce(l). D = 0 is read by zero() on D's trays.
Everything is compared, cell by cell, with the record's r4ext12.json and scan1 rules.
Usage: python3 -I r5.py [family ...]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import lift, DSH, FAMS, isp, present, RS
import trays as T
from configs import cfg_coef, cfg_index, locus_primes

FAM_ARG = sys.argv[1:] or ['A', 'B', 'C', 'G']


def first_true(mask):
    nz = np.nonzero(mask)[0]
    return int(nz[0]) if len(nz) else len(mask)


def run_family(fam):
    t0 = time.time()
    cfg = cfg_coef(); mem = FAMS[fam]
    tr = {Z: T.Trays.ingest(cfg, lift(Z), Z, np.arange(len(lift(Z)), dtype=np.int64)) for Z in mem}
    den = max(DSH[x].denominator for x in mem)
    lp = locus_primes(fam)
    ci = cfg_index(lp)
    nmax = max(len(lift(Z)) for Z in mem) // 49 + 4
    nn = np.arange(nmax, dtype=np.int64)
    tn = T.Trays.ingest(ci, nn, "n", nn)
    tN = {Y: T.Trays.ingest(ci, den * nn + int(den * DSH[Y]), "N:" + Y, nn) for Y in mem}
    r5 = []; r1 = []; lead179 = []
    for X in mem:
        LX = len(lift(X))
        # R-1: present primes, same function, D = 0 on the whole window
        for l in [p for p in range(5, 401) if isp(p) and p not in (5, 7)]:
            for t in (0, 1):
                rr = l * l * (t + DSH[X]) - DSH[X]
                if rr.denominator == 1 and rr >= 0:
                    break
            else:
                continue
            rr = int(rr); K = min((LX - 1 - rr) // (l * l) + 1, LX - t)
            if K < 1:
                continue
            n = np.arange(K, dtype=np.int64)
            A = tr[X].take(l * l * n + rr); B = tr[X].take(n + t)
            best = None
            for s in (1, -1):
                Dz = A.combine(B, -s, "D", event=n).zero()
                zp = first_true(~Dz); nnz = int((~Dz).sum())
                rec = dict(X=X, l=l, r=rr, t=t, s=s, K=K, zero_prefix=zp, nnz=nnz, present=present(fam, l))
                if best is None or zp > best['zero_prefix']:
                    best = rec
            r1.append(best)
        # R-5: absent primes, all Y in the family
        for l in [p for p in range(7, 400) if isp(p) and den % p and not present(fam, p)]:
            best = {}
            for Y in mem:
                LY = len(lift(Y))
                for t in (0, 1):
                    rr = l * l * (t + DSH[Y]) - DSH[X]
                    if rr.denominator != 1 or rr < 0:
                        continue
                    rr = int(rr); K = min((LX - 1 - rr) // (l * l) + 1, LY - t)
                    if K < 8:
                        continue
                    n = np.arange(K, dtype=np.int64)
                    A = tr[X].take(l * l * n + rr); B = tr[Y].take(n + t)
                    loci = {'l|N': tN[Y].take(n + t).transduce(l) == 0,
                            'l|n': tn.take(n).transduce(l) == 0,
                            'l|n+t': tn.take(n + t).transduce(l) == 0}
                    for s in (1, -1):
                        Dt = A.combine(B, -s, "D", event=n)
                        nz = ~Dt.zero()
                        for nm, onL in loci.items():
                            n_off = first_true(nz & ~onL)
                            if nm not in best or n_off > best[nm][0]:
                                best[nm] = (n_off, Y, t, s, K)
                        if l == 179 and fam == 'B':
                            Dv = Dt.boundary_X()
                            lead179.append(dict(X=X, Y=Y, t=t, s=s, K=K, zero_prefix=first_true(nz), nnz=int(nz.sum()),
                                                nonzero_n=[int(i) for i in np.nonzero(nz)[0]],
                                                values=[int(Dv[i]) for i in np.nonzero(nz)[0]],
                                                n_off={nm: first_true(nz & ~onL) for nm, onL in loci.items()}))
            for nm, (n_off, Y, t, s, K) in best.items():
                r5.append(dict(fam=fam, X=X, l=l, locus=nm, n_off=n_off, Y=Y, t=t, s=s, K=K))
    return dict(fam=fam, r1=r1, r5=r5, lead179=lead179, seconds=int(time.time() - t0),
                index_tray_sisters=len(ci.sisters), coef_rows={Z: len(lift(Z)) for Z in mem})


if __name__ == "__main__":
    ref = json.load(open(os.path.join(RS, "r4ext12.json")))
    refk = {(o['fam'], o['X'], o['l'], o['locus']): o for o in ref}
    allout = {}
    for fam in FAM_ARG:
        o = run_family(fam)
        same = diff = 0; diffs = []
        for c in o['r5']:
            rref = refk.get((c['fam'], c['X'], c['l'], c['locus']))
            if rref and rref['n_off'] == c['n_off']:
                same += 1
            else:
                diff += 1; diffs.append((c, rref))
        o['compare_r4ext12'] = dict(cells=len(o['r5']), same_n_off=same, differ=diff, diffs=diffs[:20])
        pres = [c for c in o['r1'] if c['present']]
        o['r1_summary'] = dict(present_cells=len(pres), present_all_zero=all(c['nnz'] == 0 for c in pres),
                               absent_cells=len(o['r1']) - len(pres),
                               absent_max_zero_prefix=sorted(((c['zero_prefix'], c['X'], c['l']) for c in o['r1'] if not c['present']), reverse=True)[:6])
        rows = o['r5']
        for nm in ('l|N', 'l|n', 'l|n+t'):
            rr = [c for c in rows if c['locus'] == nm]
            top = sorted(rr, key=lambda c: -c['n_off'])[:5]
            o.setdefault('top', {})[nm] = dict(cells=len(rr), cells_with_n_off_ge_l=sum(1 for c in rr if c['n_off'] >= c['l']),
                                               top=[(c['X'] + '->' + c['Y'], c['l'], c['s'], c['t'], c['n_off'], c['K']) for c in top])
        print(fam, json.dumps({k: o[k] for k in ('compare_r4ext12', 'r1_summary', 'top', 'seconds')}, default=str)[:3000], flush=True)
        if o['lead179']:
            for c in o['lead179']:
                print('  179', {k: c[k] for k in ('X', 'Y', 't', 's', 'K', 'zero_prefix', 'nnz', 'n_off')}, 'first values', list(zip(c['nonzero_n'][:8], c['values'][:8])), flush=True)
        allout[fam] = o
    json.dump(allout, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "r5_out_" + "".join(FAM_ARG) + ".json"), "w"), indent=0, default=str)
