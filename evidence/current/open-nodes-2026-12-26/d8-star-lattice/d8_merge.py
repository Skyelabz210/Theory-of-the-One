# d8_merge.py (latticeD8): merge the six per-prime results into the 102-row table (CSV), exact-tail file and summary.  Integer/Fraction only.
import json, csv, hashlib, sys
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_run as R
SER = R.SERIES; PR = [2, 3, 5, 7, 11, 13]
rows = []; exact_lines = []
for p in PR:
    recs = json.load(open(f'/home/claude/results/latticeD8/D8_tests_p{p}.json'))
    assert [r['series'] for r in recs] == SER
    rows += recs
def fr(v): return None if v is None else Fraction(int(v[0]), int(v[1]))
out = []
for r in rows:
    x = fr(r['X2']); ex = fr(r['EX2']); lo = fr(r['lo']); up = fr(r['up']); exa = fr(r['exact'])
    key = f"{r['series']}|p={r['prime']}"
    if exa is not None:
        exact_lines.append(f"{key}\t{exa.numerator}\t{exa.denominator}")
        tsha = hashlib.sha256(f"{exa.numerator}/{exa.denominator}".encode()).hexdigest()[:16]
        lo_s = up_s = R.sci(exa, 6); l63 = u63 = ''
        tail_kind = 'exact'
    else:
        tsha = ''; lo_s = R.sci(lo, 4); up_s = R.sci(up, 4)
        l63 = f"{lo.numerator * (2**63 // lo.denominator)}" if lo.denominator <= 2**63 else ''
        u63 = f"{up.numerator * (2**63 // up.denominator)}" if up.denominator <= 2**63 else ''
        tail_kind = 'enclosure'
    out.append(dict(series=r['series'], order=r['order'], prime=r['prime'], m_cells=r['m'],
        N_by_residue=' '.join(map(str, r['Ns'])), O_by_residue=' '.join(map(str, r['Os'])),
        X2_numerator=x.numerator, X2_denominator=x.denominator, X2_decimal=R.sci(x, 6), E_X2_exact=f"{ex.numerator}/{ex.denominator}",
        tail_kind=tail_kind, tail_lower=lo_s, tail_upper=up_s, tail_lower_units_2pow63=l63, tail_upper_units_2pow63=u63,
        exact_tail_sha256_16=tsha, grid_D=r.get('D', ''), grid_C=r.get('C', ''),
        dp_encloses_exact=r.get('dp_check', ''), decision=r['decision'],
        baseline_ieee754_chi2_tail_label_baseline_IEEE754=r['baseline_ieee754_chi2_tail']))
with open('/home/claude/results/latticeD8/D8_102_tests.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
open('/home/claude/results/latticeD8/D8_exact_tails_m_le_3.tsv', 'w').write('test\tnumerator\tdenominator\n' + '\n'.join(exact_lines) + '\n')
print('rows written:', len(out))
dec = [o['decision'] for o in out]
print('REACHES', dec.count('REACHES'), ' NOT_REACHED', dec.count('NOT_REACHED'), ' UNSETTLED', dec.count('UNSETTLED'), ' of', len(dec))
for p in PR:
    d = [o['decision'] for o in out if o['prime'] == p]; print(f'  p={p:2d}: REACHES {d.count("REACHES")}, NOT_REACHED {d.count("NOT_REACHED")}')
print('DP enclosure contained the exact tail in every m<=3 test:', all(o['dp_encloses_exact'] is True for o in out if o['m_cells'] <= 3))
print('\nseries  p   m   X2            tail (exact or [lower, upper])                 decision')
for o in out:
    t = o['tail_lower'] if o['tail_kind'] == 'exact' else f"[{o['tail_lower']}, {o['tail_upper']}]"
    print(f"{o['series']:5s} {o['prime']:3d} {o['m_cells']:3d}  {o['X2_decimal']:>13s}  {t:36s}  {o['decision']}")
print('\nthe REACHES tests, series by series:')
for s_ in SER:
    pr = [o['prime'] for o in out if o['series'] == s_ and o['decision'] == 'REACHES']
    print(f'  {s_:5s}: p = {pr}')
for fn in ('D8_102_tests.csv', 'D8_exact_tails_m_le_3.tsv'):
    print(fn, hashlib.sha256(open('/home/claude/results/latticeD8/' + fn, 'rb').read()).hexdigest())
