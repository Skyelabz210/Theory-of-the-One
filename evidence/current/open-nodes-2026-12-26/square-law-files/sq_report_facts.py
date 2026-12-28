#!/usr/bin/env python3
"""sq_report_facts.py (agent squareFiles): facts the report quotes that are not printed by the other scripts:
 (a) the three readings of "pair" (V1, V2, V3) at N = 3,000,000 on lanes 5, 7, 13 and the forced-zero counts (casebook B-09, B-11);
 (b) the category lines and the first differing item of the one-term law on the excluded pairs, from pairs_run_log.txt;
 (c) sha256 of the two uploaded files; (d) a scan of the own sources for floating-point tokens (A1); (e) the inventory of the folder with sizes.
usage: python3 -I sq_report_facts.py PAIRS_CSV LADDER_CSV BIN_DIR TAB_DIR OUT_DIR
"""
import sys, os, re, hashlib, subprocess

def main():
    pairs_csv, ladder_csv, BIN, TAB, OUT = sys.argv[1:6]
    print('(a) THREE READINGS OF "PAIR" at N = 3,000,000 (p(n) tables exist for every pair here); V1 = categories 0+1+2, V2 = category 0, V3 = categories 0+1')
    print('    category 0: no prime of m divides A; 1: some prime of m divides A, none squared; 2: some prime q of m has q^2 dividing A')
    exp = {5: (62675, 5854), 7: (93049, 23516), 13: (121366, 6114)}
    for l in (5, 7, 13):
        o = subprocess.run(['nice', '-n', '10', f'{BIN}/sq_pairs', str(l), '3000000', f'{TAB}/p{l}.bin', '3000000', '1', '5'], capture_output=True, text=True).stdout
        cat = {}; forced = None
        for line in o.splitlines():
            t = line.split()
            if t[0] == 'CAT': cat[int(t[1])] = {t[i]: int(t[i + 1]) for i in range(2, len(t), 2)}
            if t[0] == 'FORCED': forced = {t[1]: int(t[2]), t[3]: int(t[4]), t[5]: int(t[6])}
        v1 = sum(cat[c]['pairs'] for c in (0, 1, 2)); v2 = cat[0]['pairs']; v3 = cat[0]['pairs'] + cat[1]['pairs']
        mism = {c: (cat[c]['mism'], cat[c]['checked']) for c in (0, 1, 2)}
        print(f"    lane {l:2d}: pairs V1 {v1:,}  V2 {v2:,}  V3 {v3:,} ({('casebook B-09: ' + format(exp[l][0], ',')) if l in (5, 7) else 'no casebook number for lane 13'})   forced-zero targets V1 {forced['V1']:,}  V2 {forced['V2']:,}  V3 {forced['V3']:,} (casebook B-11: {exp[l][1]:,})   one-term law mismatches / pairs: cat 0 {mism[0][0]}/{mism[0][1]:,}, cat 1 {mism[1][0]}/{mism[1][1]:,}, cat 2 {mism[2][0]}/{mism[2][1]:,}")
    print('\n(b) FROM pairs_run_log.txt (first block of each of the four file rows)')
    log = open(f'{OUT}/pairs_run_log.txt').read().split('### ')
    for blk in log:
        if blk.startswith('sq_pairs lane') and 'counting only' not in blk.split('\n')[0]:
            lines = blk.split('\n'); print('   ', lines[0])
            for x in lines[1:]:
                if x.startswith(('FIRSTMISM', 'CAT ', 'FORCED')): print('      ', x)
    print('\n(c) SHA-256 of the uploaded files')
    for p in (pairs_csv, ladder_csv): print('   ', hashlib.sha256(open(p, 'rb').read()).hexdigest(), os.path.basename(p))
    print('\n(d) FLOATING-POINT SCAN of the own sources (A1): lines with float tokens outside comments')
    pat = re.compile(r'\bfloat\b|\bdouble\b|\*\*\s*0?\.5|math\.(sqrt|log|exp|pow)|np\.(sqrt|log|exp|float)|\bsqrt\s*\(|\blog\s*\(|mpmath|sympy|mpf')
    for fn in sorted(os.listdir(OUT)):
        if fn.endswith(('.py', '.c')):
            hits = []
            for i, line in enumerate(open(f'{OUT}/{fn}').read().splitlines(), 1):
                code = line.split('#')[0] if fn.endswith('.py') else line.split('//')[0]
                if pat.search(code): hits.append((i, line.strip()[:110]))
            print(f'    {fn}: {len(hits)} line(s)')
            for h in hits: print('        line', h[0], ':', h[1])
    print('\n(e) INVENTORY of', OUT)
    tot = 0
    for fn in sorted(os.listdir(OUT)):
        sz = os.path.getsize(f'{OUT}/{fn}'); tot += sz
        print(f'    {sz:>9,} bytes  {fn}' + ('   (OVER 2 MB)' if sz > 2_000_000 else ''))
    print(f'    {tot:,} bytes in {len(os.listdir(OUT))} files')

if __name__ == '__main__':
    main()
