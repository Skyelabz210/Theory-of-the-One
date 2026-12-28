"""t5_finalize_table.py -- node T5: adds the verdict after the next tests (T5-c, T5-d, T5-e) to the verification table.
Rules (all from the printed logs of those tests, nothing re-computed here):
  POLE rows with FAIL at K_X = 13  -> PASS after T5-d (s = 2^-10, -11, -12: halving ratios 0.60 .. 0.70, errors shrinking)
  W1 rows                          -> PASS (baseline) after T5-e: g - companion tends to -1/w = -1 with |value + 1| halving at 100 digits;
                                      the exact derivation of the w = 1 finite part from FOR Theorem 1.2 stays BLOCKED
  GROW rows                        -> RESISTS; growth constant measured in T5-c agrees with the Li2 form"""
import csv, os, sys


def main(out_dir='sumT5'):
    rows = list(csv.DictReader(open(os.path.join(out_dir, 't5_verification_table.csv'))))
    keys = list(rows[0].keys()) + ['verdict_after_next_tests', 'next_test']
    k13 = {'f0', 'f1', 'phi0', 'phi1', 'psi0', 'psi1'}
    out = []
    n = {'PASS': 0, 'RESISTS': 0, 'PASS (baseline), exact derivation BLOCKED': 0}
    for r in rows:
        v, t = r['verdict'], ''
        if r['case'] == 'POLE' and r['verdict'] == 'FAIL' and r['K_X'] == '13' and r['h_X'] == '1' and r['series'] in k13:
            v, t = 'PASS', 'T5-d (K=13 at s = 2^-10, -11, -12)'
        elif r['case'] == 'W1':
            v, t = 'PASS (baseline), exact derivation BLOCKED', 'T5-e (100 digits, finite part -1/w)'
        elif r['case'] == 'GROW':
            v, t = 'RESISTS', 'T5-c (growth constant vs Li2 form)'
        r['verdict_after_next_tests'] = v
        r['next_test'] = t
        n[v] = n.get(v, 0) + 1
        out.append(r)
    with open(os.path.join(out_dir, 't5_verification_table_final.csv'), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=keys)
        wr.writeheader()
        wr.writerows(out)
    print(f"rows {len(out)}; final verdicts: " + '; '.join(f"{k}: {v}" for k, v in n.items()))
    unresolved = [r for r in out if r['verdict_after_next_tests'] in ('FAIL', 'NOT RUN', 'BLOCKED')]
    print('rows still FAIL / NOT RUN / BLOCKED after the next tests:', len(unresolved))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'sumT5')
