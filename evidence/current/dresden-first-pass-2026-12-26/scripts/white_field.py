"""Follow the white through the connected pages of the Dresden Codex (WDL 11621 facsimile, the copy attached to the chat).

Transform name: TONE5_v1.  Integers only (8-bit R, G, B of the embedded page JPEG; no rescaling of the page, no filter).
  page image     the JPEG stream embedded in the PDF for that page, written out unchanged by pdfimages -j (684 x 1350)
  ROI            interior of the leaf: x from 12% to 88% of the width, y from 6% to 94% of the height (fixed for every page).
                 His framing: surface loss is at the page edges; pale areas in page interiors are intended. The ROI is the interior.
  classes        mx = max(R,G,B), mn = min(R,G,B), w = R - B (warmth)
                   ink     mx < 80
                   blue    B - R >= 10 (and not ink)
                   red     w >= 45 and R - G >= 20            "red earthy"
                   white   mn >= 200 and mx - mn <= 30
                   grey    mx - mn <= 22 and 80 <= mx and mn < 200   (neutral, darker than white)
                   beige   everything else (warm, light)
  grid           24 rows x 12 columns of cells inside the ROI; per cell the white share in per mille (integer division)
Order: the order of pages in his stitched video, found by matching a centre band of sampled frames to the page images
(sum of absolute differences on small grey images, integers)."""
import os, re, csv, json, subprocess, sys
import numpy as np
from PIL import Image

PDF = '/path/to/service-gdc-gdcwdl-wd-l_-11-62-1-wdl_11621-wdl_11621.pdf'
VIDEO = '/path/to/Dresden_Codex_Continuous_Stitched_Cycle.mp4'
OUT = '/home/claude/ram/dresden'
ROWS, COLS = 24, 12
X0, X1, Y0, Y1 = 12, 88, 6, 94          # per cent
CLASSES = ('ink', 'blue', 'red', 'white', 'grey', 'beige')


def extract_pages():
    os.makedirs(f'{OUT}/pages', exist_ok=True)
    if not os.path.exists(f'{OUT}/pages/p-000.jpg'):
        subprocess.run(['pdfimages', '-j', PDF, f'{OUT}/pages/p'], check=True)
    lst = subprocess.run(['pdfimages', '-list', PDF], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    page_file = {}
    for ln in lst:
        f = ln.split()
        page, num, typ, wd, enc = int(f[0]), int(f[1]), f[2], int(f[3]), f[8]
        if typ == 'image' and enc == 'jpeg' and wd > 500:
            page_file[page] = f'{OUT}/pages/p-{num:03d}.jpg'
    return page_file


def classify(rgb):
    R, G, B = (rgb[..., i].astype(np.int16) for i in range(3))
    mx = np.maximum(np.maximum(R, G), B); mn = np.minimum(np.minimum(R, G), B)
    w = R - B
    cls = np.full(R.shape, 5, dtype=np.int8)                     # beige
    cls[(mx - mn <= 22) & (mx >= 80) & (mn < 200)] = 4           # grey
    cls[(mn >= 200) & (mx - mn <= 30)] = 3                       # white
    cls[(w >= 45) & (R - G >= 20)] = 2                           # red earthy
    cls[(B - R >= 10)] = 1                                       # blue
    cls[mx < 80] = 0                                             # ink
    return cls, w, (R + G + B) // 3


def page_metrics(path):
    rgb = np.asarray(Image.open(path).convert('RGB'))
    H, W = rgb.shape[:2]
    x0, x1, y0, y1 = W * X0 // 100, W * X1 // 100, H * Y0 // 100, H * Y1 // 100
    cls, w, br = classify(rgb[y0:y1, x0:x1])
    h, wd = cls.shape
    n = h * wd
    share = {c: int(np.count_nonzero(cls == i)) * 1000 // n for i, c in enumerate(CLASSES)}
    white = cls == 3
    grid = np.zeros((ROWS, COLS), dtype=np.int32)
    warm = np.zeros((ROWS, COLS), dtype=np.int32)
    for r in range(ROWS):
        for c in range(COLS):
            ys, ye, xs, xe = h * r // ROWS, h * (r + 1) // ROWS, wd * c // COLS, wd * (c + 1) // COLS
            cell = white[ys:ye, xs:xe]
            grid[r, c] = int(np.count_nonzero(cell)) * 1000 // cell.size
            ok = cls[ys:ye, xs:xe] >= 2                           # paint ground only: red, white, grey, beige
            warm[r, c] = int(w[ys:ye, xs:xe][ok].sum()) // max(1, int(np.count_nonzero(ok)))
    cnt = int(np.count_nonzero(white))
    yy, xx = np.nonzero(white)
    cx = int(xx.sum()) * 1000 // (cnt * wd) if cnt else -1
    cy = int(yy.sum()) * 1000 // (cnt * h) if cnt else -1
    return dict(share=share, grid=grid, warm=warm, cx=cx, cy=cy, size=(W, H), mask=white, cls=cls)


def video_order(page_file, step_s=1, th=100, band=20):
    """for frames sampled every step_s seconds: which page image the centre band of the frame matches best"""
    tmp = f'{OUT}/video/frames'
    os.makedirs(tmp, exist_ok=True)
    if not os.path.exists(f'{tmp}/f_0001.png'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VIDEO, '-vf', f'fps=1/{step_s},scale=-2:{th},format=gray', f'{tmp}/f_%04d.png'], check=True)
    thumbs = {}
    for p, path in page_file.items():
        im = Image.open(path).convert('L')
        thumbs[p] = np.asarray(im.resize((im.width * th // im.height, th), Image.BILINEAR)).astype(np.int32)
    seq = []
    for fn in sorted(os.listdir(tmp)):
        fr = np.asarray(Image.open(f'{tmp}/{fn}')).astype(np.int32)
        c = fr.shape[1] // 2
        b = fr[:, c - band // 2:c + band // 2]
        best = None
        for p, t in thumbs.items():
            for off in range(0, t.shape[1] - band + 1, 2):
                sad = int(np.abs(t[:, off:off + band] - b).sum())
                if best is None or sad < best[0]:
                    best = (sad, p, off * 1000 // t.shape[1])
        seq.append(best)
    return seq


if __name__ == '__main__':
    page_file = extract_pages()
    print('pages with one embedded 684 x 1350 JPEG:', len(page_file), 'of 78', flush=True)
    seq = video_order(page_file)
    order, last = [], None
    for sad, p, off in seq:
        if p != last:
            order.append(p); last = p
    json.dump(dict(samples=[(int(a), int(b), int(c)) for a, b, c in seq], order=order), open(f'{OUT}/video_order.json', 'w'))
    print('video: frames sampled', len(seq), '| pages in the order they pass the centre of the frame:', flush=True)
    print(order, flush=True)
