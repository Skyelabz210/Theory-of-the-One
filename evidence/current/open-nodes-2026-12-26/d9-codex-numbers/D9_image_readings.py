#!/usr/bin/env python3
"""D9_image_readings.py  (agent codexD9; register node D9, test D9d image part)
The agent's by-eye readings of bar-and-dot numerals on the unaltered facsimile page images (the JPEG streams embedded in the PDF,
written out unchanged by pdfimages -j; their sha256 are in D9_image_sha256.txt). The digit strings below are typed observations
(dots and bars counted in the view first, compared with the table afterwards); the page hash check, the positional conversion and
the comparisons with the transcribed and corrected values are computed here.
Views used for reading: native size or an integer nearest-neighbour enlargement of the stated pixel box (scratch files, not deliverables, nothing drawn).
Usage: python3 -I D9_image_readings.py <outdir>
"""
import csv, hashlib, os, re, sys

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
PAGES = '/home/claude/agents/codexD9/pages/'
ST = '/home/claude/skyelabz210/dccms/research/dresden_theory_of_one_reading/data/stations_from_his_halfcycle_zip.csv'

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()

rec = open(os.path.join(OUT, 'D9_prediction_sha256.txt')).read().split()[0]
assert sha_file(os.path.join(OUT, 'D9_prediction.md')) == rec
print('prediction sha256 verified:', rec)

recorded = {}
for line in open(os.path.join(OUT, 'D9_image_sha256.txt'), encoding='utf-8'):
    m = re.match(r'PDF page (\d+) \(Forstemann (F\d+)\): sha256 ([0-9a-f]{64})', line)
    if m:
        recorded[int(m.group(1))] = m.group(3)

def place_values(n):
    pv = [1, 20, 360]
    while len(pv) < n:
        pv.append(pv[-1] * 20)
    return pv

def positional(digits):
    pv = place_values(len(digits))
    return sum(d * pv[len(digits) - 1 - i] for i, d in enumerate(digits))

st = {}
for r in csv.DictReader(open(ST, encoding='utf-8')):
    i = int(r['station'])
    st[i] = dict(u=int(r['transcribed_upper']) if r['transcribed_upper'].lstrip('-').isdigit() else None, c=int(r['corrected_upper']),
                 L=int(r['transcribed_lower_step']), a=int(r['corrected_advance']))

# (group, item, station, kind, pdf page, Forstemann page, place on the page, view pixel box, enlargement, digits read from highest place to lowest, modulus for partial readings, note)
R = [
 ('differs', 'st 1 upper', 1, 'upper', 56, 'F53', 'upper strip a, column 0', (80, 195, 230, 335), 4, [7, 17], None, ''),
 ('differs', 'st 2 upper', 2, 'upper', 56, 'F53', 'upper strip a, column 1', (80, 195, 230, 335), 4, [17, 13], None, 'three dots over two bars in the lower numeral'),
 ('differs', 'st 4 upper', 4, 'upper', 56, 'F53', 'upper strip a, column 3', (60, 225, 625, 350), 2, [15, 14], 360, 'two lower places read; top place not read'),
 ('differs', 'st 6 upper', 6, 'upper', 56, 'F53', 'upper strip a, column 5', (60, 225, 625, 350), 2, [15, 13], 360, 'two lower places read; top place not read'),
 ('differs', 'st 10 upper', 10, 'upper', 57, 'F54', 'upper strip a, column 3', (225, 235, 445, 345), 3, [4, 15, 8], None, 'units place: three dots over a bar'),
 ('differs', 'st 12 upper', 12, 'upper', 57, 'F54', 'upper strip a, column 5', (60, 225, 625, 350), 2, [5, 10, 16], None, 'middle place: two bars, no dots'),
 ('differs', 'st 14 upper', 14, 'upper', 58, 'F55', 'upper strip a, column 0', (250, 185, 625, 250), 3, [8, 13, 2], None, 'top place from this view (three dots over a bar); lower places from box (60, 225, 625, 350) x2'),
 ('differs', 'st 15 upper', 15, 'upper', 58, 'F55', 'upper strip a, column 1', (60, 225, 625, 350), 2, [7, 3, 18], None, 'top place from box (250, 185, 625, 250) x3'),
 ('differs', 'st 24 upper', 24, 'upper', 60, 'F57', 'upper strip a, column 1', (60, 225, 625, 350), 2, [11, 10, 4], None, 'units place: four dots'),
 ('differs', 'st 23 lower step (red digit over black digit)', 23, 'lower', 60, 'F57', 'upper strip a, column 0, bottom numerals', (60, 535, 625, 660), 2, [8, 18], None, 'black digit: three dots over three bars'),
 ('differs', 'st 26 lower step (red digit over black digit)', 26, 'lower', 60, 'F57', 'upper strip a, column 3, bottom numerals', (60, 535, 625, 660), 2, [8, 17], None, 'black digit: two dots over three bars'),
 ('differs', 'st 50 lower step (red digit over black digit)', 50, 'lower', 57, 'F54', 'lower strip b, column 4, bottom numerals', (60, 1170, 625, 1280), 2, [7, 17], None, 'red digit: two dots over a bar'),
 ('calibration', 'st 3 upper', 3, 'upper', 56, 'F53', 'upper strip a, column 2', (80, 150, 330, 345), 3, [1, 7, 2], None, ''),
 ('calibration', 'st 8 upper', 8, 'upper', 57, 'F54', 'upper strip a, column 1', (60, 225, 625, 350), 2, [3, 15, 8], None, ''),
 ('calibration', 'st 9 upper', 9, 'upper', 57, 'F54', 'upper strip a, column 2', (225, 235, 445, 345), 3, [4, 6, 5], None, ''),
 ('calibration', 'st 11 upper', 11, 'upper', 57, 'F54', 'upper strip a, column 4', (225, 235, 445, 345), 3, [5, 5, 19], None, ''),
 ('calibration', 'st 13 upper', 13, 'upper', 57, 'F54', 'upper strip a, column 6', (60, 225, 625, 350), 2, [6, 4, 4], None, ''),
 ('calibration', 'st 16 upper', 16, 'upper', 58, 'F55', 'upper strip a, column 2', (60, 225, 625, 350), 2, [7, 12, 16], None, 'top place from box (250, 185, 625, 250) x3'),
 ('calibration', 'st 17 upper', 17, 'upper', 58, 'F55', 'upper strip a, column 3', (60, 225, 625, 350), 2, [8, 3, 13], None, 'top place from box (250, 185, 625, 250) x3'),
 ('calibration', 'st 25 upper', 25, 'upper', 60, 'F57', 'upper strip a, column 2', (60, 225, 625, 350), 2, [12, 1, 0], None, 'units place: the red zero shell'),
]
F64 = [
 ('F64 group 1-06 (numeral 3.0.16.0, recorded at native x 185, y 112)', 68, 'F64', 'top rows, column at x about 185', (90, 60, 540, 230), 2, [3, 0, 16, 0], 21920),
 ('F64 group 1-07 (numeral 3.0.12.0, recorded at native x 252, y 113)', 68, 'F64', 'top rows, column at x about 252', (90, 60, 540, 230), 2, [3, 0, 12, 0], 21840),
]
rows = []
summ = {}
print('group | item | PDF page (Forstemann) | image sha256 (first 16) | view box, enlargement | digits read | value | transcribed | corrected | page = transcribed | page = corrected')
for grp, item, s, kind, pdf, fp, where, box, k, digits, mod, note in R:
    h = sha_file(f'{PAGES}pdf{pdf}-000.jpg')
    assert h == recorded[pdf], (pdf, h)
    if kind == 'upper':
        val = positional(digits)
        t, c = st[s]['u'], st[s]['c']
    else:
        val = digits[0] * 20 + digits[1]
        t, c = st[s]['L'], st[s]['a']
    if mod:
        eq_t, eq_c = (val == t % mod), (val == c % mod)
        shown = f'{val} (mod {mod})'
    else:
        eq_t, eq_c = (val == t), (val == c)
        shown = str(val)
    assert (grp == 'differs') == (t != c), item
    rows.append([grp, item, pdf, fp, where, h, ' '.join(map(str, box)), k, '.'.join(map(str, digits)), shown, t, c, eq_t, eq_c, note])
    s_ = summ.setdefault(grp, [0, 0, 0, 0])
    s_[0] += 1
    s_[1] += eq_t
    s_[2] += eq_c
    s_[3] += (not eq_t and not eq_c)
    print(f'{grp} | {item} | {pdf} ({fp}) | {h[:16]} | {box} x{k} | {".".join(map(str, digits))} | {shown} | {t} | {c} | {eq_t} | {eq_c}')
f64rows = []
for item, pdf, fp, where, box, k, digits, proposed in F64:
    h = sha_file(f'{PAGES}pdf{pdf}-000.jpg')
    assert h == recorded[pdf]
    val = positional(digits)
    f64rows.append([item, pdf, fp, where, h, ' '.join(map(str, box)), k, '.'.join(map(str, digits)), str(val), proposed, val == proposed])
    print(f'{item} | {pdf} ({fp}) | {h[:16]} | {box} x{k} | {".".join(map(str, digits))} | {val} | proposed value in shell_columns_proposed.csv {proposed} | page = proposed: {val == proposed}')
with open(os.path.join(OUT, 'D9_image_readings.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['group', 'item', 'pdf_page', 'forstemann_page', 'place_on_page', 'page_image_sha256', 'view_box_left_top_right_bottom', 'view_enlargement_nearest_neighbour', 'digits_read_high_to_low', 'value_read', 'transcribed', 'corrected', 'page_equals_transcribed', 'page_equals_corrected', 'note'])
    w.writerows(rows)
    w.writerow([])
    w.writerow(['F64 item', 'pdf_page', 'forstemann_page', 'place_on_page', 'page_image_sha256', 'view_box_left_top_right_bottom', 'view_enlargement_nearest_neighbour', 'digits_read_high_to_low', 'value_read', 'proposed_value', 'page_equals_proposed'])
    w.writerows(f64rows)
print()
d, c = summ['differs'], summ['calibration']
print('readings at places where his transcribed value differs from his corrected value:', d[0], '| page equals transcribed:', d[1], '| page equals corrected:', d[2], '| page equals neither:', d[3])
print('calibration readings at places where his transcribed value equals his corrected value:', c[0], '| page equals transcribed (and corrected):', c[1], '| page equals neither:', c[3])
print('F64 readings equal to the proposed values:', sum(1 for r in f64rows if r[10]), 'of', len(f64rows))
