import subprocess, os
from fractions import Fraction as Fr
from math import isqrt, comb
NX, NY, XS, WB, SCREENS = 121, 141, 22, 10, (70, 85, 100)
def pmul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i + j] += x * y
    return r
def pulse(c0, kind="record"):
    p = [1]
    for _ in range(8): p = pmul(p, [1] * (2 * c0))
    if kind == "no steady part": p = pmul(pmul(p, [1] + [0] * (c0 - 1) + [-1]), [1] + [0] * (c0 - 1) + [-1])
    return p
def run(cmap, c0, base=200, kind="record", exe=os.path.join(os.path.dirname(os.path.abspath(__file__)), "lens_step")):
    p = pulse(c0, kind); assert max(map(abs, p)) < 2**62
    cs = min(cmap(x, y - NY // 2) for x in range(NX) for y in range(NY))      # the scale 4^floor(K/cs) needs the smallest multiple
    inp = f"{NX} {NY} {cs} {base*c0} {len(SCREENS)} {' '.join(map(str, SCREENS))}\n" + " ".join(str(cmap(x, y - NY // 2)) for x in range(NX) for y in range(NY)) + f"\n{XS} {WB} {len(p)} " + " ".join(map(str, p)) + "\n"
    out = subprocess.run([exe], input=inp, capture_output=True, text=True, check=True).stdout.split("\n"); over, nm = map(int, out[0].split()); assert over == 0, "word too short"
    res = []; it = iter(out[1:])
    for _ in SCREENS:
        s0 = s1 = 0
        for n in range(nm + 1):
            a, b = next(it).split(); b = int(b, 16); b -= (b >> 1279) << 1280; w = 16**(nm - n); s0 += int(a, 16) * w; s1 += b * w
        res.append((Fr(s1, s0), Fr(s0, 16**nm)))
    return res                                       # per screen: summed sideways position, summed intensity
disc = lambda c0, cin, b, R=7, xc=55: (lambda x, y: cin if (x - xc)**2 + (y - b)**2 <= R * R else c0)
hill = lambda c0, k, b, xc=55, sg=1: (lambda x, y: c0 + sg * isqrt(k * k // max(1, (x - xc)**2 + (y - b)**2)))
def mil(f, p=3):
    v = f * 10**p; q = v.numerator // v.denominator if f >= 0 else -((-v.numerator) // v.denominator); s = "-" if q < 0 else "+"; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
