"""wf_measure.py -- the measuring transform TONE5_v1 of white_field.py rebuilt with every threshold a parameter (whiteFront).
Integers only: 8-bit R, G, B of the page JPEG as decoded (no profile applied, no rescaling, no filter), exactly as white_field.py reads it.
classes (order of assignment, later wins): beige = rest; grey = spread <= gsp, mx >= ink, mn < wmn; white = mn >= wmn and spread <= wsp; red earthy = R - B >= redw and R - G >= redrg; blue = B - R >= blue; ink = mx < ink.
ROI: x from x0 % to x1 % of the width, y from y0 % to y1 % of the height (integer floor). Grid rows x cols with floor cell boundaries."""
import numpy as np
from PIL import Image

BASE = dict(wmn=200, wsp=30, ink=80, redw=45, redrg=20, blue=10, gsp=22, x0=12, x1=88, y0=6, y1=94, rows=24, cols=12, cell=300, mid=500)

def load_rgb(path):
    return np.asarray(Image.open(path).convert('RGB'))

def roi(rgb, p):
    H, W = rgb.shape[:2]
    return rgb[H * p['y0'] // 100:H * p['y1'] // 100, W * p['x0'] // 100:W * p['x1'] // 100]

def classes(sub, p):
    R, G, B = (sub[..., i].astype(np.int16) for i in range(3))
    mx = np.maximum(np.maximum(R, G), B)
    mn = np.minimum(np.minimum(R, G), B)
    w = R - B
    cls = np.full(R.shape, 5, dtype=np.int8)
    cls[(mx - mn <= p['gsp']) & (mx >= p['ink']) & (mn < p['wmn'])] = 4
    cls[(mn >= p['wmn']) & (mx - mn <= p['wsp'])] = 3
    cls[(w >= p['redw']) & (R - G >= p['redrg'])] = 2
    cls[(B - R >= p['blue'])] = 1
    cls[mx < p['ink']] = 0
    return cls, w.astype(np.int64)

def measure(sub, p):
    cls, w = classes(sub, p)
    h, wd = cls.shape
    white, ink, red = cls == 3, cls == 0, cls == 2
    ground = ~(ink | white)
    ys = np.array([h * r // p['rows'] for r in range(p['rows'])])
    xs = np.array([wd * c // p['cols'] for c in range(p['cols'])])
    def cell(a):
        return np.add.reduceat(np.add.reduceat(a.astype(np.int64), ys, axis=0), xs, axis=1)
    colw = white.sum(axis=0, dtype=np.int64)
    roww = white.sum(axis=1, dtype=np.int64)
    cnt = int(colw.sum())
    cx = int((colw * np.arange(wd)).sum()) * 1000 // (cnt * wd) if cnt else -1
    cy = int((roww * np.arange(h)).sum()) * 1000 // (cnt * h) if cnt else -1
    gcol_px = ground.sum(axis=0, dtype=np.int64)
    gcol_w = (w * ground).sum(axis=0, dtype=np.int64)
    hl, ht = wd * 6 // 12, h // 3
    out = dict(interior=h * wd, counts=[int((cls == i).sum()) for i in range(6)], cx=cx, cy=cy,
               white_left=int(colw[:hl].sum()), white_right=int(colw[hl:].sum()),
               g_px=int(gcol_px.sum()), g_w=int(gcol_w.sum()),
               gl_px=int(gcol_px[:hl].sum()), gl_w=int(gcol_w[:hl].sum()), gr_px=int(gcol_px[hl:].sum()), gr_w=int(gcol_w[hl:].sum()),
               white_third=[int(roww[:ht].sum()), int(roww[ht:2 * ht].sum()), int(roww[2 * ht:].sum())],
               g_third_px=[int(ground[:ht].sum()), int(ground[ht:2 * ht].sum()), int(ground[2 * ht:].sum())],
               g_third_w=[int((w * ground)[:ht].sum()), int((w * ground)[ht:2 * ht].sum()), int((w * ground)[2 * ht:].sum())],
               W=cell(white), I=cell(ink), R=cell(red), G=cell(ground), S=cell(w * ground), Z=cell(np.ones_like(cls)))
    out['rowband_px'] = out['W'].sum(axis=1).tolist()
    return out

def hist_spread_mn(sub, wsp):
    """histogram of mn over the pixels with spread <= wsp (white at any threshold t is the sum of the bins from t up)"""
    R, G, B = (sub[..., i].astype(np.int16) for i in range(3))
    mx = np.maximum(np.maximum(R, G), B)
    mn = np.minimum(np.minimum(R, G), B)
    return np.bincount(mn[(mx - mn) <= wsp].ravel(), minlength=256)
