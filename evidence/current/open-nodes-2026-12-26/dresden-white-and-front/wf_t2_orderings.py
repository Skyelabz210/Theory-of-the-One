"""wf_t2_orderings.py -- WF-T2: do the seven winding digits of the lock on lane 37 sit in an order that all 5,040 orderings of the same seven digits do not?
Usage: python3 -I wf_t2_orderings.py out.json
Exact integers only. The class of a step from a to b is (b - a) mod 37 taken in -18..18.
Statistics (written in PREREG.md before the run): (i) sum of |step|; (ii) the most digits in a stretch with one constant nonzero step; (iii) turns = interior digits where the step changes sign.
Reading of the table: 'low' = orderings whose value is <= the written order's, 'high' = orderings whose value is >= the written order's (the written order counts in both);
the smaller tail is used; PASS if the smaller tail is under 50 of 5,040 (at most 1 of 120 for the five readings at 0)."""
import itertools, json, random, sys, time
from collections import Counter
P = 37

def cls(a, b):
    d = (b - a) % P
    return d - P if d > 18 else d

def stats(seq):
    st = [cls(seq[i], seq[i + 1]) for i in range(len(seq) - 1)]
    s_abs = sum(abs(x) for x in st)
    run = best = 1
    for i in range(1, len(st)):
        run = run + 1 if (st[i] == st[i - 1] and st[i] != 0) else 1
        best = max(best, run)
    longest = best + 1 if st and st[0] != 0 else 1
    turns = sum(1 for i in range(1, len(st)) if st[i - 1] * st[i] < 0)
    return s_abs, longest, turns

NAMES = ('sum of |step|', 'most digits on one constant nonzero step', 'turns')

def table(seq, cut):
    allp = list(itertools.permutations(seq))
    n = len(allp)
    cnt = [Counter(), Counter(), Counter()]
    for q in allp:
        for k, v in enumerate(stats(q)):
            cnt[k][v] += 1
    w = stats(seq)
    rows, passed = [], False
    for k in range(3):
        low = sum(c for v, c in cnt[k].items() if v <= w[k])
        high = sum(c for v, c in cnt[k].items() if v >= w[k])
        small = min(low, high)
        ok = small < cut if n == 5040 else small <= cut
        passed |= ok
        rows.append(dict(statistic=NAMES[k], written=w[k], orderings_at_or_below=low, orderings_at_or_above=high, of=n, smaller_tail=small, pass_this_statistic=ok,
                         distribution=sorted(cnt[k].items())))
    return w, rows, passed

def report(label, seq, cut):
    steps = [cls(seq[i], seq[i + 1]) for i in range(len(seq) - 1)]
    w, rows, passed = table(seq, cut)
    print(f'{label}: {seq} | signed steps {steps}', flush=True)
    for r in rows:
        print(f"   {r['statistic']:<42} written {r['written']:>3} | orderings <= it: {r['orderings_at_or_below']:>4} | orderings >= it: {r['orderings_at_or_above']:>4} | of {r['of']} | smaller tail {r['smaller_tail']:>4} | pass: {r['pass_this_statistic']}", flush=True)
        print('      distribution (value: orderings):', ', '.join(f'{v}: {c}' for v, c in r['distribution']), flush=True)
    print(f'   WF-T2 {label}: {"PASS" if passed else "FAIL"} (smaller tail under {cut if len(list(range(1)))==1 and len(seq)==7 else cut + 1} orderings on at least one statistic)', flush=True)
    return dict(label=label, seq=seq, steps=steps, rows=[{k: v for k, v in r.items() if k != 'distribution'} for r in rows], passed=passed)

if __name__ == '__main__':
    t0 = time.time()
    out = {}
    out['digits'] = report('written digits, lift 1 to 7', [7, 28, 21, 30, 4, 17, 26], 50)
    out['readings_at_0'] = report('readings at candidate 0, lift 3 to 7', [3, 36, 27, 13, 9], 1)
    # calibration (Claude's addition): how often does this rule pass for seven digits drawn at random, in a random written order?
    rng = random.Random(20261226)
    trials, hits7 = 1000, 0
    for _ in range(trials):
        seq = rng.sample(range(P), 7)
        if table(seq, 50)[2]:
            hits7 += 1
    rng5, hits5 = random.Random(20261227), 0
    for _ in range(trials):
        seq = rng5.sample(range(P), 5)
        if table(seq, 1)[2]:
            hits5 += 1
    print(f'calibration: {trials} random sets of seven digits, random written order, same rule (smaller tail under 50 of 5,040 on at least one of three statistics): passes {hits7} of {trials}', flush=True)
    print(f'calibration: {trials} random sets of five readings, random written order, same rule (smaller tail at most 1 of 120 on at least one statistic): passes {hits5} of {trials}', flush=True)
    out['calibration'] = dict(trials=trials, pass_seven=hits7, pass_five=hits5, seed7=20261226, seed5=20261227)
    print('total', round(time.time() - t0, 1), 's')
    json.dump(out, open(sys.argv[1], 'w'))
