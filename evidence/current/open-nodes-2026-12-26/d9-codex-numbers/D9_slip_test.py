#!/usr/bin/env python3
"""D9_slip_test.py  (agent codexD9; register node D9, test D9d)
Data-level slip tests for the failing numbers of W1 and W2 (the station table), the chain closure of W3, the structure of N3,
the source rows of the failing W6 numbers, and the sha256 of every page image cited (re-extracted from the unaltered source PDF).
Usage: python3 -I D9_slip_test.py <outdir>
Exact integers only; no floating point.
"""
import csv, hashlib, os, re, subprocess, sys, tempfile

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
R = '/home/claude/skyelabz210/dccms/'
ST = R + 'research/dresden_theory_of_one_reading/data/stations_from_his_halfcycle_zip.csv'
FTF = '/home/claude/results/follow_the_front_report.md'
PPR = R + 'research/dresden_theory_of_one_reading/per_page_reading.csv'
SHC = R + 'research/dresden_shell_tool/data/shell_columns_proposed.csv'
PDF = '/home/claude/agents/_shared/uploads_named/service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf'
PAGES = '/home/claude/agents/codexD9/pages/'

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()

rec = open(os.path.join(OUT, 'D9_prediction_sha256.txt')).read().split()[0]
assert sha_file(os.path.join(OUT, 'D9_prediction.md')) == rec, 'prediction file differs from its recorded hash'
print('prediction sha256 verified:', rec)
print('station CSV sha256:', sha_file(ST))

def small_factor(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f

def fstr(f):
    return '*'.join(str(p) if e == 1 else f'{p}^{e}' for p, e in sorted(f.items())) if f else '1'

def fails(n):
    return sorted(p for p in small_factor(abs(n)) if p >= 11 and p % 12 in (5, 7)) if n else []

def vstr(n):
    if n is None:
        return '?'
    fp = fails(n)
    return 'FAIL ' + ','.join(f'{p}({p % 12})' for p in fp) if fp else 'pass'

def toint(s):
    s = s.strip()
    return int(s) if s.lstrip('-').isdigit() else None

st = list(csv.DictReader(open(ST, encoding='utf-8')))
S = {}
for r in st:
    i = int(r['station'])
    S[i] = dict(leaf=r['leaf'], col=int(r['column_0based']), c=toint(r['corrected_upper']), a=toint(r['corrected_advance']),
                u=toint(r['transcribed_upper']), p=toint(r['transcribed_upper_advance']), L=toint(r['transcribed_lower_step']),
                lmc=toint(r['lower_minus_corrected_advance']))
assert len(S) == 69 and all(S[i]['L'] is not None and S[i]['c'] is not None for i in S)

def fwd(i):
    s = S[i]['L']
    j = i - 1
    while j >= 1 and S[j]['u'] is None:
        s += S[j]['L']
        j -= 1
    return (0 if j == 0 else S[j]['u']) + s

def bwd(i):
    s, k = 0, i + 1
    while k <= 69:
        s += S[k]['L']
        if S[k]['u'] is not None:
            return S[k]['u'] - s
        k += 1
    return None

def classify(i):
    ui = S[i]['u']
    if ui is None:
        return 'UNREADABLE'
    f, b = fwd(i), bwd(i)
    li = ui - f
    lo = None if b is None else b - ui
    if b is not None and f == b and f != ui:
        return 'SLIP-SIGNATURE'
    if li == 0 and lo in (0, None):
        return 'INTACT'
    if li != 0 and lo in (0, None):
        return 'IN-ONLY'
    if li == 0 and lo != 0:
        return 'OUT-ONLY'
    return 'BOTH-BROKEN'

print('\n=== D9d (i)-(iii): the station table (his transcription CSV, 69 stations) ===')
readable = [i for i in S if S[i]['u'] is not None]
differ = [i for i in readable if S[i]['u'] != S[i]['c']]
print('stations with a readable transcribed upper:', len(readable), '| unreadable:', [i for i in S if S[i]['u'] is None])
print('stations where transcribed upper differs from his corrected upper:', len(differ))
for i in differ:
    print(f"  station {i} ({S[i]['leaf']} col {S[i]['col']}): transcribed {S[i]['u']} corrected {S[i]['c']} difference {S[i]['u'] - S[i]['c']:+d} | transcribed {vstr(S[i]['u'])} | corrected {vstr(S[i]['c'])}")
mism = []
for i in S:
    if S[i]['p'] is not None and S[i]['u'] is not None:
        prev = 0 if i == 1 else S[i - 1]['u']
        if prev is not None and i > 1 and S[i]['u'] - prev != S[i]['p']:
            mism.append((i, S[i]['p'], S[i]['u'] - prev))
print('printed transcribed_upper_advance disagrees with the difference of the printed uppers at (station, printed, difference):', mism)

F = [i for i in readable if fails(S[i]['u'])]
print('\nfailing W1 numbers (transcribed upper with a prime factor above 7 that is 5 or 7 mod 12):', len(F))
print('st leaf col  number = factorisation | offending | corrected (verdict) | equal | fwd bwd link_in link_out | class')
rows_out = []
for i in sorted(S):
    ui = S[i]['u']
    f, b = (fwd(i), bwd(i)) if ui is not None else (None, None)
    li = None if ui is None else ui - f
    lo = None if (ui is None or b is None) else b - ui
    cl = classify(i)
    rows_out.append([i, S[i]['leaf'], S[i]['col'], S[i]['c'], S[i]['a'], ui, S[i]['p'], S[i]['L'], S[i]['lmc'], f, b, li, lo, cl,
                     vstr(ui), vstr(S[i]['c']), vstr(S[i]['L'])])
    if i in F:
        eq = 'equal' if ui == S[i]['c'] else 'differs'
        print(f"{i:2d} {S[i]['leaf']:>3s} {S[i]['col']}  {ui} = {fstr(small_factor(ui))} | {vstr(ui)} | {S[i]['c']} ({vstr(S[i]['c'])}) | {eq} | {f} {b} {li} {lo} | {cl}")
with open(os.path.join(OUT, 'D9_slip_test_stations.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['station', 'leaf', 'column_0based', 'corrected_upper', 'corrected_advance', 'transcribed_upper', 'printed_upper_advance', 'transcribed_lower_step',
                'lower_minus_corrected_advance', 'forward_vote', 'backward_vote', 'link_in', 'link_out', 'class', 'transcribed_upper_verdict', 'corrected_upper_verdict', 'lower_step_verdict'])
    w.writerows(rows_out)

P1 = [i for i in F if S[i]['u'] != S[i]['c']]
P2 = [i for i in F if S[i]['u'] == S[i]['c']]
def link_in(i):
    return S[i]['u'] - fwd(i)
print('\nprediction part 1: failing numbers that differ from the corrected value:', [(i, S[i]['u']) for i in P1])
p1_lit = [i for i in P1 if link_in(i) != 0]
print('  literal rule (chain broken at the station: upper(i) - upper(i-1) != lower_step(i)): broken at', [(i, link_in(i)) for i in P1], '->', 'holds' if len(p1_lit) == len(P1) else 'FAILS')
print('prediction part 2: failing numbers equal to the corrected value:', len(P2))
p2_bad_lit = [i for i in P2 if link_in(i) != 0]
print('  literal rule: equal-to-corrected failing numbers with the chain broken at the station:', len(p2_bad_lit), [(i, S[i]['u'], link_in(i)) for i in p2_bad_lit])
p2_slip = [i for i in P2 if classify(i) == 'SLIP-SIGNATURE']
print('  refined rule (slip signature = both neighbours vote for one other value): equal-to-corrected failing numbers with a slip signature:', len(p2_slip), [(i, S[i]['u']) for i in p2_slip])
p1_slip = [i for i in P1 if classify(i) == 'SLIP-SIGNATURE']
print('  refined rule: differing failing numbers with a slip signature:', [(i, S[i]['u'], fwd(i)) for i in p1_slip], 'of', len(P1))
print('  vote values at the differing failing numbers (station: forward vote, backward vote, corrected):', [(i, fwd(i), bwd(i), S[i]['c']) for i in P1])
lit_verdict = 'PASS' if (len(p1_lit) == len(P1) and not p2_bad_lit) else 'FAIL'
print('D9d chain-and-corrected test, literal preregistered rule:', lit_verdict)
ref_verdict = 'PASS' if (len(p1_slip) == len(P1) and not p2_slip) else 'FAIL'
print('D9d chain-and-corrected test, refined slip-signature rule:', ref_verdict)

print('\ncross-table of the stations with a readable transcribed upper: (transcribed fails?, corrected fails?)')
ct = {}
for i in readable:
    k = (bool(fails(S[i]['u'])), bool(fails(S[i]['c'])))
    ct[k] = ct.get(k, 0) + 1
print('  transcribed fails & corrected fails:', ct.get((True, True), 0), '| transcribed fails & corrected passes:', ct.get((True, False), 0),
      '| transcribed passes & corrected fails:', ct.get((False, True), 0), '| both pass:', ct.get((False, False), 0))
print('  numbers of the corrected table that fail:', sum(1 for i in S if fails(S[i]['c'])), 'of 69')
slips = [(i, S[i]['u'], fwd(i), S[i]['u'] - fwd(i)) for i in readable if classify(i) == 'SLIP-SIGNATURE']
print('  all stations with a slip signature (station, written, chain value, written - chain value):', slips)
print('  class counts:', {k: sum(1 for i in S if classify(i) == k) for k in ('INTACT', 'SLIP-SIGNATURE', 'IN-ONLY', 'OUT-ONLY', 'BOTH-BROKEN', 'UNREADABLE')})

print('\n=== D9d for W2 (lower steps) ===')
W2f = sorted(set(S[i]['L'] for i in S if fails(S[i]['L'])))
print('distinct lower steps:', sorted(set(S[i]['L'] for i in S)), '| failing:', [(n, fstr(small_factor(n)), vstr(n)) for n in W2f])
for n in W2f:
    for i in S:
        if S[i]['L'] == n:
            print(f"  lower step {n} at station {i} ({S[i]['leaf']} col {S[i]['col']}): corrected advance {S[i]['a']}, upper-strip advance {None if i == 1 or S[i-1]['u'] is None or S[i]['u'] is None else S[i]['u'] - S[i-1]['u']}, lower - corrected = {S[i]['lmc']:+d}")
print('stations where the lower step differs from the corrected advance (station, lower step, corrected advance):', [(i, S[i]['L'], S[i]['a']) for i in S if S[i]['lmc'] != 0])
print('corrected advances present:', sorted(set(S[i]['a'] for i in S)), 'with counts', {a: sum(1 for i in S if S[i]['a'] == a) for a in sorted(set(S[i]['a'] for i in S))}, '|', {a: vstr(a) for a in sorted(set(S[i]['a'] for i in S))})

print('\n=== D9d for W3 (Venus steps and running totals): chain closure ===')
w3 = []
for line in open(FTF, encoding='utf-8').read().splitlines():
    m = re.match(r'^\s*F(4[6-9]|50)\s+(\d)\s+(\d+)\s+(\d+)\s*\|', line)
    if m:
        w3.append(tuple(int(x) for x in m.groups()))
cum, ok = 0, 0
for pg, col, step, total in w3:
    cum += step
    ok += (cum == total)
print('rows read', len(w3), '| totals equal to the running sum of the steps:', ok, '| last total', w3[-1][3], '= 5 x 584:', w3[-1][3] == 5 * 584)
for pg, col, step, total in w3:
    if fails(total):
        print(f'  F{pg} col {col}: step {step} total {total} = {fstr(small_factor(total))} -> {vstr(total)}')

print('\n=== D9d for N3 (F24 corrections): form k x 584 - c ===')
for n in (33280, 35620, 68900, 185120):
    k = -(-n // 584)
    c = 584 * k - n
    print(f'  {n} = {k} x 584 - {c}  = {fstr(small_factor(n))}  | n/260 = {n // 260 if n % 260 == 0 else None} | {vstr(n)}')

print('\n=== D9d for W6: source rows of the failing proposed numerals ===')
shc = list(csv.DictReader(open(SHC, encoding='utf-8')))
for r in shc:
    if r['value'].strip() and int(r['value']) > 0 and fails(int(r['value'])):
        print(f"  value {r['value']} = {fstr(small_factor(int(r['value'])))} | numeral {r['column_digits']} | pdf {r['pdf']} register {r['register']} group {r['group_id']} at native x {r['x_native']} y {r['y_native']} | places {r['n_places']} | {vstr(int(r['value']))}")
    elif r['value'].strip() and int(r['value']) in (21840,):
        print(f"  (neighbour) value {r['value']} | numeral {r['column_digits']} | pdf {r['pdf']} group {r['group_id']} at x {r['x_native']} y {r['y_native']} | {vstr(int(r['value']))}")

print('\n=== image provenance: re-extract the embedded JPEG of each cited page from the unaltered PDF and hash it ===')
print('source PDF sha256:', sha_file(PDF))
lines = ['source PDF: ' + PDF, 'source PDF sha256: ' + sha_file(PDF), 'method: pdfimages -j -f N -l N <pdf> <prefix>  (the JPEG stream embedded in the PDF page, written out unchanged)']
cite = [(24, 'F24'), (54, 'F51'), (55, 'F52'), (56, 'F53'), (57, 'F54'), (58, 'F55'), (59, 'F56'), (60, 'F57'), (61, 'F58'), (68, 'F64')]
tmp = tempfile.mkdtemp(prefix='codexD9_img_')
for pdfp, fp in cite:
    pref = os.path.join(tmp, f'p{pdfp}')
    try:
        subprocess.run(['pdfimages', '-j', '-f', str(pdfp), '-l', str(pdfp), PDF, pref], check=True, capture_output=True, timeout=120)
        fn = pref + '-000.jpg'
        h = sha_file(fn)
        scratch = PAGES + f'pdf{pdfp}-000.jpg'
        same = ''
        if os.path.exists(scratch):
            same = ' | scratch copy ' + scratch + (' identical' if sha_file(scratch) == h else ' DIFFERENT')
        elif pdfp == 68:
            import shutil
            shutil.copyfile(fn, scratch)
            same = ' | copied to ' + scratch
        print(f'  PDF page {pdfp} (Forstemann {fp}): sha256 {h} size {os.path.getsize(fn)} bytes{same}')
        lines.append(f'PDF page {pdfp} (Forstemann {fp}): sha256 {h}  size {os.path.getsize(fn)} bytes  684x1350 expected{same}')
    except Exception as e:
        print(f'  PDF page {pdfp}: BLOCKED ({type(e).__name__})')
        lines.append(f'PDF page {pdfp}: BLOCKED {type(e).__name__}')
rec_res = {24: '58654a8dc8b8d456ff56c345a63a1a6637e46d96c6290a1a15fe1c260d978528'}
lines.append('recorded in /home/claude/results/dresden_page_images_source.txt for PDF page 24: ' + rec_res[24])
with open(os.path.join(OUT, 'D9_image_sha256.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(lines) + '\n')
