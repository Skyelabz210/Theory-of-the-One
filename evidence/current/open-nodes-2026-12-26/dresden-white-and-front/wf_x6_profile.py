"""wf_x6_profile.py -- WF-X6: the embedded colour profile of the facsimile page JPEGs and the side strings (whiteFront).
Usage: python3 -I wf_x6_profile.py out.json     (reads wf_measure.py, wf_d1_family.py and wf_d1_family.csv beside it; writes evidence copies of three small profiles to ./evidence/)
Node as written in REPORT.md section 4 before this run: claim: the pixel-by-pixel colour profile (sRGB in the WDL page JPEGs, none in SLUB) does not change the side strings;
test: apply the WDL profile to sRGB and rerun D1's base point and D2's gate; PASS: strings equal to those read as decoded; FAIL: any side letter changes.
Written before the run (PREREG.md, second pass): (a) the verdict path is exact integer arithmetic: the profile bytes are taken from the APP2 segments of each page JPEG, compared with the reference
sRGB IEC61966-2.1 profile by bytes and by tags; if the colorimetric tags are equal the conversion to sRGB is the identity and no pixel changes; the strings are then recomputed from the arrays after that conversion;
(b) a conversion by LittleCMS (Pillow ImageCms) is run beside it as a baseline (IEEE 754) in functions named baseline_ieee754_*; its numbers do not feed the verdict;
(c) the SLUB images carry no profile: nothing is applied to them (an untagged JPEG is read as sRGB by convention) and they are measured as decoded.
Exact integers on the verdict path (Fraction for the rational checks); no floating point except inside the baseline_ieee754_* functions (the library call)."""
import csv, hashlib, io, json, os, struct, sys, time, bisect
from fractions import Fraction
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wf_measure as wm
EVID = os.path.join(HERE, 'evidence')
WORK = '/home/claude/agents/whiteFront/work'
SLUBDIR = '/home/claude/agents/whiteFront/slub'
LEDGER = '/home/claude/results/white_gradient_follow_out.csv'
REFS = [  # (label, path, source)
    ('HP', '/home/claude/agents/whiteFront/icc/skcms_sRGB_HP_2.icc', 'sRGB_HP_2.icc, Hewlett-Packard 1998 profile as stored in the skcms repository of Google Skia: https://skia.googlesource.com/skcms/+/52ea039af6c62d7a40716d371ce54c747c930e0a/profiles/misc/sRGB_HP_2.icc (fetched with ?format=TEXT, base64-decoded)'),
    ('TeX Live', '/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/sRGB.icc', 'TeX Live colorprofiles package, tex/generic/colorprofiles/sRGB.icc (ArgyllCMS build, "Equivalent to www.srgb.com 1998 HP profile")'),
    ('lcms sRGB (pikepdf)', '/usr/local/lib/python3.13/dist-packages/pikepdf/pdfa/data/sRGB.icc', 'pikepdf/pdfa/data/sRGB.icc (a LittleCMS-built "sRGB" profile shipped with the python package pikepdf)'),
    ('ICC sRGB2014 (pdfkit)', '/home/claude/agents/whiteFront/icc/npm/pdfkit_sRGB_IEC61966_2_1.icc', 'package/js/data/sRGB_IEC61966_2_1.icc of the npm package pdfkit 0.21.0 (MIT)'),
]
COLORIMETRIC = ('wtpt', 'rXYZ', 'gXYZ', 'bXYZ', 'rTRC', 'gTRC', 'bTRC')
BASE = dict(wm.BASE)
out = {}
t00 = time.time()

# ------------------------------------------------------------------ pages, ledger, the D1 evaluate() (as wf_d2_slub.py does)
PAGES = json.load(open(f'{WORK}/wdl_pagefiles.json'))
rows = list(csv.DictReader(open(LEDGER)))
order = [int(r['pdf_page']) for r in rows]
runs = {int(r['pdf_page']): r['run'] for r in rows}
ledger_side = {int(r['pdf_page']): r['side_200'] for r in rows}
LONG = ['pdf 32-48', 'pdf 65-78', 'pdf 54-63']
LABEL = {'pdf 32-48': 'F29-F45', 'pdf 54-63': 'F51-F60', 'pdf 65-78': 'F61-F74', 'pdf 49-53': 'F46-F50'}
ONE = 'pdf 49-53'
def run_pages(name):
    return [pg for pg in order if runs[pg] == name]
d1 = open(os.path.join(HERE, 'wf_d1_family.py')).read()
a_, b_ = d1.index('def evaluate(st, p):'), d1.index('# ---------------------------------------------------------------- A.')
ns = dict(np=np, order=order, runs=runs, LONG=['pdf 32-48', 'pdf 54-63', 'pdf 65-78'], ONE=ONE, run_pages=run_pages)
exec(compile(d1[a_:b_], 'wf_d1_family.py:evaluate', 'exec'), ns)
evaluate = ns['evaluate']
wdl_path = lambda pg: PAGES[str(pg)]
slub_path = lambda pg: f'{SLUBDIR}/slub_{pg:03d}.jpg'

# ------------------------------------------------------------------ profile parsing (integers and bytes)
def jpeg_icc(data):
    """ICC profile of a JPEG file: the APP2 segments 'ICC_PROFILE' (sequence number, count) joined in sequence order; None when absent"""
    assert data[:2] == b'\xff\xd8'
    i, chunks, count = 2, {}, None
    while i + 4 <= len(data) and data[i] == 0xFF:
        mk = data[i + 1]
        if mk in (0xD9, 0xDA):
            break
        if mk == 0xFF:
            i += 1
            continue
        if mk == 0x01 or 0xD0 <= mk <= 0xD7:
            i += 2
            continue
        ln = struct.unpack('>H', data[i + 2:i + 4])[0]
        seg = data[i + 4:i + 2 + ln]
        if mk == 0xE2 and seg[:12] == b'ICC_PROFILE\x00':
            chunks[seg[12]] = seg[14:]
            count = seg[13]
        i += 2 + ln
    if not chunks:
        return None
    assert sorted(chunks) == list(range(1, count + 1)), 'ICC chunks incomplete'
    return b''.join(chunks[k] for k in sorted(chunks))

def parse_profile(b):
    hdr = dict(size=struct.unpack('>I', b[:4])[0], cmm=b[4:8].decode('latin1'), version=b[8:12].hex(), cls=b[12:16].decode('latin1'), space=b[16:20].decode('latin1'), pcs=b[20:24].decode('latin1'),
               date=struct.unpack('>6H', b[24:36]), platform=b[40:44].decode('latin1'), manufacturer=b[48:52].decode('latin1'), model=b[52:56].decode('latin1'),
               intent=struct.unpack('>I', b[64:68])[0], illuminant_s15=struct.unpack('>3i', b[68:80]), creator=b[80:84].decode('latin1'))
    n = struct.unpack('>I', b[128:132])[0]
    tags, order_ = {}, []
    for i in range(n):
        sig, off, sz = struct.unpack('>4sII', b[132 + 12 * i:144 + 12 * i])
        tags[sig.decode('latin1')] = b[off:off + sz]
        order_.append(sig.decode('latin1'))
    return hdr, tags, order_

def text_of(tag):
    if tag is None:
        return ''
    if tag[:4] == b'desc':
        cnt = struct.unpack('>I', tag[8:12])[0]
        return tag[12:12 + max(cnt - 1, 0)].decode('latin1')
    if tag[:4] == b'text':
        return tag[8:].rstrip(b'\x00').decode('latin1')
    return f'<{tag[:4].decode("latin1")}>'

def xyz_of(tag):
    assert tag[:4] == b'XYZ '
    return struct.unpack('>3i', tag[8:20])          # s15Fixed16 as integers (value x 65536)

def curve_of(tag):
    assert tag[:4] == b'curv', f'curve type {tag[:4]!r}'
    n = struct.unpack('>I', tag[8:12])[0]
    return list(struct.unpack('>%dH' % n, tag[12:12 + 2 * n]))

def same_colorimetry(ta, tb):
    return all(t in ta and t in tb and ta[t] == tb[t] for t in COLORIMETRIC)

# ------------------------------------------------------------------ exact checks (rational arithmetic)
def srgb_u16(i, n):
    """round(65535 x sRGB transfer function at x = i / (n - 1)), by exact integer comparisons: for x above 0.04045 the exponent 12/5 makes y^5 = ((x + 0.055) / 1.055)^12 rational"""
    x = Fraction(i, n - 1)
    if x <= Fraction(4045, 100000):
        return int(65535 * x / Fraction(1292, 100) + Fraction(1, 2))
    y5 = ((x + Fraction(55, 1000)) / Fraction(1055, 1000)) ** 12
    lo, hi = 0, 65535
    while lo < hi:                                   # largest r with r = 0 or ((2r - 1) / 131070)^5 <= y5
        mid = (lo + hi + 1) // 2
        if Fraction(2 * mid - 1, 131070) ** 5 <= y5:
            lo = mid
        else:
            hi = mid - 1
    return lo

def trc_forward(tab, i):
    n = len(tab)
    t = Fraction(i * (n - 1), 255)
    j = int(t)
    return Fraction(tab[-1]) if j >= n - 1 else tab[j] + (tab[j + 1] - tab[j]) * (t - j)

def trc_inverse(tab, V):
    j = min(bisect.bisect_right(tab, V) - 1, len(tab) - 2)
    return (j + (V - tab[j]) / (tab[j + 1] - tab[j])) * 255 / (len(tab) - 1)

def mat_inverse(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    adj = [[e * i - f * h, c * h - b * i, b * f - c * e], [f * g - d * i, a * i - c * g, c * d - a * f], [d * h - e * g, b * g - a * h, a * e - b * d]]
    return [[x / det for x in r] for r in adj]

def exact_identity_demo(tags):
    """for a matrix / TRC profile: each curve strictly increasing, the table inverse after the table forward returns every 8-bit code, and (colorant matrix)^-1 x (colorant matrix) = I, all in rational arithmetic"""
    res = {}
    for ch in 'rgb':
        tab = curve_of(tags[ch + 'TRC'])
        res[ch + 'TRC strictly increasing'] = all(tab[k] < tab[k + 1] for k in range(len(tab) - 1))
        res[ch + 'TRC round trip on 256 codes'] = all(trc_inverse(tab, trc_forward(tab, i)) == i for i in range(256))
    cols = [xyz_of(tags[c]) for c in ('rXYZ', 'gXYZ', 'bXYZ')]
    m = [[Fraction(cols[c][r], 65536) for c in range(3)] for r in range(3)]
    inv = mat_inverse(m)
    prod = [[sum(inv[r][k] * m[k][c] for k in range(3)) for c in range(3)] for r in range(3)]
    res['matrix inverse x matrix = I'] = prod == [[Fraction(int(r == c)) for c in range(3)] for r in range(3)]
    return res

def identity_conversion(rgb, src_tags, dst_tags):
    """exact profile-to-profile conversion of two matrix/TRC profiles with byte-equal colorimetric tags (white point, colorants, curves): the destination's inverse map after the source's map is the identity on
    every pixel value (same curves, same colorant matrix), so the array is returned unchanged"""
    if not same_colorimetry(src_tags, dst_tags):
        raise ValueError('colorimetric tags differ: not the identity')
    return rgb

# ------------------------------------------------------------------ baseline (IEEE 754): LittleCMS through Pillow
def baseline_ieee754_icc_convert(path, src_bytes, dst_bytes):
    """baseline (IEEE 754): the page decoded as RGB, converted by LittleCMS from the embedded profile to dst_bytes (None = LittleCMS's built-in sRGB), relative colorimetric; returns a uint8 array"""
    from PIL import ImageCms
    src = ImageCms.ImageCmsProfile(io.BytesIO(src_bytes))
    dst = ImageCms.createProfile('sRGB') if dst_bytes is None else ImageCms.ImageCmsProfile(io.BytesIO(dst_bytes))
    im = Image.open(path).convert('RGB')
    return np.asarray(ImageCms.profileToProfile(im, src, dst, renderingIntent=1, outputMode='RGB'))

def baseline_ieee754_diff(a, b):
    """baseline (IEEE 754) comparison of two uint8 arrays: (pixels with any channel different, largest channel difference)"""
    d = np.abs(a.astype(np.int16) - b.astype(np.int16))
    return int(np.count_nonzero(d.any(axis=2))), int(d.max())

# ------------------------------------------------------------------ A. the profiles embedded in the facsimile page JPEGs
print('A. the colour profile embedded in each of the 78 facsimile page JPEGs (APP2 segments read by my own parser, compared with Pillow\'s)', flush=True)
emb, emb_files, exif = {}, {}, {}
agree_pil = 0
for pg in order:
    pth = wdl_path(pg)
    data = open(pth, 'rb').read()
    prof = jpeg_icc(data)
    with Image.open(pth) as im:
        agree_pil += (im.info.get('icc_profile') == prof)
        exif[pg] = im.getexif().get(0x0112)
    h = hashlib.sha256(prof).hexdigest() if prof else None
    emb.setdefault(h, prof)
    emb_files.setdefault(h, []).append(pg)
print(f'   distinct profiles among the 78 page files: {len(emb)} | my parser equals Pillow\'s info["icc_profile"] on {agree_pil} of 78 | EXIF orientation tag on the pages: {sorted({str(v) for v in exif.values()})}')
EH = max(emb_files, key=lambda h: len(emb_files[h]))
EBYTES = emb[EH]
if len(emb) > 1:
    print('   more than one distinct profile:', {h[:12]: len(v) for h, v in emb_files.items()})
ehdr, etags, eorder = parse_profile(EBYTES)
print(f'   profile sha256 {EH} | {len(EBYTES)} bytes | on {len(emb_files[EH])} of 78 pages')
print(f'   header: {ehdr}')
print(f'   description: {text_of(etags.get("desc"))!r} | copyright: {text_of(etags.get("cprt"))!r}')
print('   tags (signature, size, sha256 of the tag data, first 12 hex digits):', ', '.join(f'{t} {len(etags[t])} {hashlib.sha256(etags[t]).hexdigest()[:12]}' for t in eorder))
out['A'] = dict(sha256=EH, size=len(EBYTES), pages=len(emb_files[EH]), header={k: str(v) for k, v in ehdr.items()})

# ------------------------------------------------------------------ B. the standard profile: bytes and tags
print('B. the embedded profile against sRGB reference profiles (bytes, then the seven colorimetric tags: white point, three colorants, three curves)', flush=True)
refs = {}
for label, pth, src in REFS:
    b = open(pth, 'rb').read()
    hdr, tags, ord_ = parse_profile(b)
    refs[label] = (b, hdr, tags)
    print(f'   [{label}] {src}')
    print(f'       {len(b)} bytes, sha256 {hashlib.sha256(b).hexdigest()} | description {text_of(tags.get("desc"))!r} | cmm {hdr["cmm"]!r}, version {hdr["version"]}, creator {hdr["creator"]!r}, date {hdr["date"][:3]}')
    print(f'       whole file equal to the embedded profile: {b == EBYTES}')
    diffs = []
    for t in COLORIMETRIC:
        if t not in tags:
            diffs.append(f'{t}: absent')
        elif tags[t] == etags[t]:
            diffs.append(f'{t}: equal')
        elif t.endswith('XYZ') or t == 'wtpt':
            a_x, b_x = xyz_of(etags[t]), xyz_of(tags[t])
            diffs.append(f'{t}: differs by {[x - y for x, y in zip(a_x, b_x)]} (s15Fixed16 units of 1/65536)')
        else:
            try:
                ca, cb = curve_of(etags[t]), curve_of(tags[t])
                diffs.append(f'{t}: differs (embedded {len(ca)} entries, reference {len(cb)}; ' + (f'max |difference| {max(abs(x - y) for x, y in zip(ca, cb))} in 1/65535 units)' if len(ca) == len(cb) else 'lengths differ)'))
            except AssertionError as e:
                diffs.append(f'{t}: differs ({e})')
    print('       ' + ' | '.join(diffs))
    print(f'       all seven colorimetric tags byte-equal: {same_colorimetry(etags, tags)}')
tab = curve_of(etags['rTRC'])
srgb_ok = [tab[i] == srgb_u16(i, len(tab)) for i in range(len(tab))]
dmax = max(abs(tab[i] - srgb_u16(i, len(tab))) for i in range(len(tab)))
print(f'   IEC 61966-2-1 transfer function, exact: the embedded red curve ({len(tab)} entries) equals round(65535 x f(i / {len(tab) - 1})) at {sum(srgb_ok)} of {len(tab)} entries, largest |difference| {dmax} (units of 1/65535); green and blue curve tags equal the red one: {etags["gTRC"] == etags["rTRC"] and etags["bTRC"] == etags["rTRC"]}')
ref_hp = refs['HP']
identical = same_colorimetry(etags, ref_hp[2])
print(f'   verdict of B: the embedded profile\'s colorimetric tags equal those of the HP profile: {identical}; whole file equal: {EBYTES == ref_hp[0]}')
demo = exact_identity_demo(etags)
print('   exact check (rational arithmetic) that converting a pixel from this profile to a profile with the same curves and colorants is the identity:', demo, '->', all(demo.values()))
out['B'] = dict(identical_tags=identical, same_file=(EBYTES == ref_hp[0]), srgb_formula_entries=sum(srgb_ok), srgb_formula_max_diff=dmax, demo=demo)
os.makedirs(EVID, exist_ok=True)
def save_evidence(name, data, meta):
    with open(os.path.join(EVID, name), 'wb') as f:
        f.write(data)
    meta = dict(meta, file=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    with open(os.path.join(EVID, name + '.json'), 'w') as f:
        json.dump(meta, f, indent=1)
save_evidence('wdl_embedded_srgb_profile.icc', EBYTES, dict(source='ICC profile extracted from the APP2 segments of the page JPEGs of the WDL 11621 facsimile PDF (the same bytes in all 78 page files); first page file ' + os.path.basename(wdl_path(order[0])), pages_with_these_bytes=len(emb_files[EH])))
for label, pth, src in REFS[:2]:
    save_evidence('ref_' + ('hp_skcms_sRGB_HP_2' if label == 'HP' else 'texlive_colorprofiles_sRGB') + '.icc', refs[label][0], dict(source=src))
print('   evidence copies written: evidence/wdl_embedded_srgb_profile.icc, evidence/ref_hp_skcms_sRGB_HP_2.icc, evidence/ref_texlive_colorprofiles_sRGB.icc (each with a .json sidecar)', flush=True)

# ------------------------------------------------------------------ C. the side strings before and after
def measure_all(get_rgb):
    return {pg: wm.measure(wm.roi(get_rgb(pg), BASE), BASE) for pg in order}
side = lambda st, pg: 'R' if st[pg]['cx'] > BASE['mid'] else 'L'
sstr = lambda st, pgs: ''.join(side(st, pg) for pg in pgs)
fmt = lambda res, k: '/'.join(str(x) for x in (res[k] if not isinstance(res[k][0], tuple) else sum(res[k], ())))
d1row = [r for r in csv.DictReader(open(os.path.join(HERE, 'wf_d1_family.csv'))) if r['axis'] == 'wmn' and r['value'] == '200'][0]
variants = {}
variants['decoded (no profile applied; how D1 and D2 read)'] = measure_all(lambda pg: wm.load_rgb(wdl_path(pg)))
conv_same = 0
def get_identity(pg):
    global conv_same
    rgb = wm.load_rgb(wdl_path(pg))
    conv = identity_conversion(rgb, etags, ref_hp[2]) if identical else None
    conv_same += int(conv is rgb or np.array_equal(conv, rgb))
    return conv
if identical:
    variants['exact identity conversion to sRGB (colorimetric tags equal)'] = measure_all(get_identity)
print(f'C. side letters before and after; the exact identity conversion leaves the pixel arrays equal on {conv_same} of 78 pages', flush=True)
slub = measure_all(lambda pg: wm.load_rgb(slub_path(pg)))
print('   control: the side letters as decoded equal the earlier ledger side_200 on all 78 pages:', all(ledger_side[pg] == side(variants["decoded (no profile applied; how D1 and D2 read)"], pg) for pg in order))
# baseline (IEEE 754) conversions beside
conv_stats = {}
for name, dst in (('baseline (IEEE 754): LittleCMS, embedded -> the embedded profile itself', EBYTES), ('baseline (IEEE 754): LittleCMS, embedded -> the HP reference profile', ref_hp[0]), ('baseline (IEEE 754): LittleCMS, embedded -> LittleCMS built-in sRGB', None)):
    chg, mx = 0, 0
    st = {}
    for pg in order:
        a = baseline_ieee754_icc_convert(wdl_path(pg), EBYTES, dst)
        c, m_ = baseline_ieee754_diff(a, wm.load_rgb(wdl_path(pg)))
        chg += c
        mx = max(mx, m_)
        st[pg] = wm.measure(wm.roi(a, BASE), BASE)
    variants[name] = st
    conv_stats[name] = (chg, mx)
total_px = sum(Image.open(wdl_path(pg)).size[0] * Image.open(wdl_path(pg)).size[1] for pg in order)
print(f'   pixels in the 78 pages: {total_px}')
for name, (chg, mx) in conv_stats.items():
    print(f'   {name}: pixels changed {chg} of {total_px}, largest channel difference {mx} (baseline (IEEE 754) counts)')
base_name = 'decoded (no profile applied; how D1 and D2 read)'
EXACT = 'exact identity conversion to sRGB (colorimetric tags equal)'
print('   side strings (R = white centre right of the midline) of the long runs and of F46-F50:')
verd = {name: {} for name in variants}
for rn in LONG + [ONE]:
    pgs = run_pages(rn)
    print(f'   {LABEL[rn]} ({rn}, {len(pgs)} pages):')
    for name, st in variants.items():
        s_ = sstr(st, pgs)
        eq_ = s_ == sstr(variants[base_name], pgs)
        verd[name]['strings ' + LABEL[rn]] = eq_
        print(f'      {name}: {s_} | equal to decoded: {eq_}')
    print(f'      SLUB (no profile, as decoded): {sstr(slub, pgs)}')
print('   D1 base point H1-H11: pass vectors, the control against the D1 table row, and how many of the 78 side letters equal the decoded ones:')
pv0 = None
for name, st in variants.items():
    res, ok, _ = evaluate(st, BASE)
    pv = ''.join('1' if ok[f'H{i}'] else '0' for i in range(1, 12))
    pv0 = pv if pv0 is None else pv0
    same = all(fmt(res, k) == d1row[f'{k}_counts'] for k in res)
    allp = sum(1 for pg in order if side(st, pg) == side(variants[base_name], pg))
    print(f'      {name}: pass vector {pv} | all 11 result counts equal the D1 base row: {same} | pages with the same side letter as decoded: {allp} of 78')
    verd[name]['78 side letters'] = (allp == 78)
    verd[name]['D1 pass vector'] = (pv == pv0)
    verd[name]['D1 base row counts'] = same
print('   D2 gate (SLUB as decoded against the facsimile after the conversion):')
for name, st in variants.items():
    flags = [sstr(st, run_pages(rn)) == sstr(slub, run_pages(rn)) for rn in LONG]
    print(f'      {name}: the three long-run strings identical to SLUB: {flags} (the earlier D2 gate: [True, True, False])')
    verd[name]['D2 gate flags'] = (flags == [True, True, False])
exact_ok = all(verd[EXACT].values()) if identical else None
base_ok = {k: all(v for kk, v in d.items() if kk.startswith('strings') or kk == '78 side letters') for k, d in verd.items() if k.startswith('baseline')}
print(f'WF-X6 as written before the run: strings (and every side letter) equal to those read as decoded after applying the profile to sRGB: exact identity path {exact_ok} (all of: {verd.get(EXACT)}) | baseline (IEEE 754) paths: {base_ok}')
print('   verdict:', 'PASS by identity' if exact_ok else 'not decided by identity: see B')
out['C'] = dict(verdict=verd, conv_stats={k: list(v) for k, v in conv_stats.items()}, exact_ok=exact_ok, base_ok=base_ok)
print('total', round(time.time() - t00, 1), 's')
json.dump(out, open(sys.argv[1], 'w'), default=str)
