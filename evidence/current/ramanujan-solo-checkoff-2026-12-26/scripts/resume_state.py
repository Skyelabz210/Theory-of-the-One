"""After a restart of the kernel: rebuild what the report reads, from the saved rows and tables.  No test is run again.
Run after run_core.py, tests_wide.py, tests_more.py and after B.rows and LOG are loaded from the saved files."""
import csv, re


def resume_state(B, outd):
    PL, split = [], []
    for t in B.rows:
        m = re.match(r'extension of R28-0010 \[(\w+), lane (\d+)\]', t['ids'])
        if m:
            key = {'phi': 'n', 'psi': '8n + 1', 'f': '24n + 1'}[m.group(1)]
            live = int(re.search(r'\[(\d+) of \d+ addresses read non-zero', t['text']).group(1))
            PL.append((m.group(1) + ':', int(m.group(2)), key, t['addresses'], t['judge_mismatch'], live))
        m = re.match(r'extension of R30-0032 to tau \[lane (\d+)\]', t['ids'])
        if m:
            tray = int(re.search(r'read on tray (\d+)', t['text']).group(1))
            nz = int(re.search(r'\[(\d+) addresses read non-zero\]', t['text']).group(1))
            split.append((int(m.group(1)), tray, t['judge_mismatch'], nz))
    WROWS = [dict(r, lane=int(r['lane']), multiples_forced=int(r['multiples_forced']), live_at_multiples=int(r['live_at_multiples']))
             for r in csv.DictReader(open(f'{outd}/lock_atlas_wide_window_20000.csv'))]
    AT2 = [dict(r, value_lane=int(r['value_lane']), live_addresses=int(r['live_addresses'] or 0))
           for r in csv.DictReader(open(f'{outd}/lock_atlas_ramanujan_sequences.csv'))]
    BN = bernoulli_ramanujan(240)
    full = [n for n in range(2, 241, 2) if BN[n].denominator % 30030 == 0]
    PAPERS = list(csv.DictReader(open(f'{outd}/ramanujan_solo_papers.csv')))
    return PL, split, WROWS, AT2, BN, full, PAPERS
