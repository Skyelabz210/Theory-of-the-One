"""wf_d3_edges.py -- WF-D3 (the F5 separation), first step: can the leaf edges at the folds be located on the 41 pages of the three long runs? (whiteFront)
Usage: python3 -I wf_d3_edges.py edges.csv evidence_dir
The measurement written in PREREG.md (white per mille by distance from the leaf edge, rim = outside the painted frame line, field = inside) needs a leaf edge on each page. This script tests three automatic edge rules on the facsimile page images
(rows 6-94 % of the height; a 'gap' column has at least a given share of its rows darker than a given max(R,G,B); the edge is the end of the longest gap run of at least 5 columns in the left 25 % / right 25 % of the width):
  rule A (written before the run): max < 70, at least 50 % of the rows;  rule B: max < 110, at least 40 %;  rule C: max < 130, at least 50 %.
Rules B and C were added after looking at column profiles of four pages (Claude's choice; they loosen A). Integers only.
It also writes byte-identical copies of three source page images with sidecars (the pages looked at by eye for the report): facsimile pdf 32 and pdf 56 and the SLUB canvas 32."""
import csv, hashlib, json, os, shutil, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf_measure as wm
LEDGER = '/home/claude/results/white_gradient_follow_out.csv'
PAGES = json.load(open('/home/claude/agents/whiteFront/work/wdl_pagefiles.json'))
rows = list(csv.DictReader(open(LEDGER)))
runs = {int(r['pdf_page']): r['run'] for r in rows}
LONG = [('pdf 32-48', 'F29-F45'), ('pdf 54-63', 'F51-F60'), ('pdf 65-78', 'F61-F74')]
pgs = [pg for pg in sorted(runs) if runs[pg] in [r for r, _ in LONG]]
BASE = wm.BASE
RULES = {'A': (70, 50), 'B': (110, 40), 'C': (130, 50)}
def longest(gap, lo, hi, last):
    best, i = None, lo
    while i < hi:
        if gap[i]:
            j = i
            while j < hi and gap[j]:
                j += 1
            if best is None or j - i > best[1] - best[0] or (last and j - i == best[1] - best[0]):
                best = (i, j)
            i = j
        else:
            i += 1
    return best
out = []
for pg in pgs:
    rgb = wm.load_rgb(PAGES[str(pg)])
    H, W = rgb.shape[:2]
    band = rgb[H * BASE['y0'] // 100:H * BASE['y1'] // 100]
    mx = band.max(axis=2)
    rec = dict(pdf_page=pg, run=runs[pg], width=W)
    for nm, (thr, share) in RULES.items():
        gap = 100 * (mx < thr).sum(axis=0) >= share * mx.shape[0]
        lr, rr = longest(gap, 0, W * 25 // 100, True), longest(gap, W * 75 // 100, W, False)
        rec[f'{nm}_left'] = (lr[0], lr[1]) if lr and lr[1] - lr[0] >= 5 else None
        rec[f'{nm}_right'] = (rr[0], rr[1]) if rr and rr[1] - rr[0] >= 5 else None
    out.append(rec)
print('1. leaf-edge rules on the 41 pages of the three long runs (a side counts as found when the longest gap run in its 25 % zone is at least 5 columns wide):')
for nm, (thr, share) in RULES.items():
    fl = sum(1 for r in out if r[f'{nm}_left']); fr = sum(1 for r in out if r[f'{nm}_right']); both = sum(1 for r in out if r[f'{nm}_left'] and r[f'{nm}_right'])
    per = []
    for rn, lab in LONG:
        sel = [r for r in out if r['run'] == rn]
        per.append(f'{lab} {sum(1 for r in sel if r[f"{nm}_left"] and r[f"{nm}_right"])} of {len(sel)}')
    print(f'   rule {nm} (max < {thr}, at least {share} % of rows): left edge found {fl} of 41, right edge {fr} of 41, both {both} of 41; both found by run: ' + '; '.join(per))
bothC = [r['pdf_page'] for r in out if r['C_left'] and r['C_right']]
print(f'   pages with both edges under rule C: {bothC}')
print('   the rule width of the gap runs found under rule C (columns), left: ' + str(sorted(r['C_left'][1] - r['C_left'][0] for r in out if r['C_left'])) + '; right: ' + str(sorted(r['C_right'][1] - r['C_right'][0] for r in out if r['C_right'])))
print('2. WF-D3 status: BLOCKED before the rim / field split. The split needs a leaf edge on both sides of each page; no automatic rule written here finds both edges on all 41 pages (rule A: 1 of 41). By eye (copies in the evidence folder): facsimile pdf 32 has a black gap between its leaf and each neighbour; pdf 56 has no black gap on its left, where the fibrous edge strip lies between two painted red bands.')
print('   what unblocks it: a table of the leaf edge x (left and right) for each of the 41 pages, read by eye from the page images, or his rule for where a leaf ends; the split (rim = between the leaf edge and the frame line, field = inside it; frame line = the red earthy column maximum within 12 % of the leaf width; decision rule in PREREG.md) is then a short run.')
with open(sys.argv[1], 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['pdf_page', 'run', 'image_width'] + [f'rule_{nm}_{s}_gap_run_start_end' for nm in RULES for s in ('left', 'right')])
    for r in out:
        w.writerow([r['pdf_page'], r['run'], r['width']] + [('%d-%d' % r[f'{nm}_{s}']) if r[f'{nm}_{s}'] else '' for nm in RULES for s in ('left', 'right')])
ev = sys.argv[2]
os.makedirs(ev, exist_ok=True)
PDF = '/home/claude/agents/_shared/uploads_named/service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf'
sha = lambda pth: hashlib.sha256(open(pth, 'rb').read()).hexdigest()
PDFSHA = sha(PDF)
made = []
for pg in (32, 56):
    src = PAGES[str(pg)]
    dst = os.path.join(ev, f'wdl_pdf{pg:03d}_{os.path.basename(src)}')
    shutil.copyfile(src, dst)
    im = Image.open(dst)
    json.dump(dict(file=os.path.basename(dst), kind='source page image, byte-identical copy', sha256=sha(dst), bytes=os.path.getsize(dst), source_sha256_equal=(sha(dst) == sha(src)),
                   source='WDL 11621 PDF (World Digital Library, Dresden Codex), extracted with pdfimages -j: the JPEG stream as stored in the PDF', pdf_file=os.path.basename(PDF), pdf_sha256=PDFSHA, pdf_page=pg, extracted_name=os.path.basename(src),
                   size_px=list(im.size), embedded_profile=(im.info.get('icc_profile') is not None)), open(dst + '.json', 'w'), indent=1)
    made.append(dst)
slub = '/home/claude/agents/whiteFront/slub/slub_032.jpg'
dst = os.path.join(ev, 'slub_032.jpg')
shutil.copyfile(slub, dst)
urls = {int(l.split('\t')[0]): l.rstrip('\n').split('\t') for l in open('/home/claude/agents/whiteFront/work/slub_urls.tsv')}
json.dump(dict(file='slub_032.jpg', kind='source page image, byte-identical copy', sha256=sha(dst), bytes=os.path.getsize(dst), source_sha256_equal=(sha(dst) == sha(slub)),
               source='SLUB Dresden digital collection, Codex Dresdensis Mscr.Dresd.R.310, IIIF manifest 280742827, medium derivative, Public Domain Mark', url=urls[32][2], label=urls[32][1], canvas_index=32,
               size_px=list(Image.open(dst).size), note='same photograph as the facsimile page pdf 32 with different framing and colour rendering (by eye: same blemishes); not an independent capture'), open(dst + '.json', 'w'), indent=1)
made.append(dst)
print('3. evidence copies written (name, bytes, sha256 equals the source file):', [(os.path.basename(m), os.path.getsize(m), json.load(open(m + '.json'))['source_sha256_equal']) for m in made])
