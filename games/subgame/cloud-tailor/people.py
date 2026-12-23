"""Prepares the people for the fitting room.

python3 games/subgame/cloud-tailor/people.py
Reads art-tool/build/cloud-tailor/dummy.png and p-<name>.png. Writes for everybody
  assets/who/<name>.png        the person as seen between clothes (underclothes taken away)

and fits.ts: how wide everybody is, row by row, against the dummy the garments were drawn on.
"""
import json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '..', 'art-tool', 'build', 'cloud-tailor')
OUT = os.path.join(HERE, 'assets', 'who')
W, H, STEP, MID = 620, 1240, 10, 309


def load(name):
    im = Image.open(os.path.join(RAW, name + '.png')).convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    pre = np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]])
    out = np.dstack([np.asarray(Image.fromarray(pre[..., i]).resize((W, H), Image.LANCZOS)) for i in range(4)])
    al = np.clip(out[..., 3], 0, 255)
    rgb = np.clip(out[..., :3] / np.maximum(al[..., None], 1) * 255, 0, 255)
    return np.dstack([rgb, al])


def runs(row, least=5):
    e = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
    return [(a, b - 1) for a, b in zip(np.where(e == 1)[0], np.where(e == -1)[0]) if b - a >= least]


def measure(solid):
    """Six edges per row: left arm outer, inner, body left, right, right arm inner, outer. None where not seen."""
    rows = {}
    for y in range(0, H, STEP):
        r = runs(solid[y])
        if not r: continue
        mid = [q for q in r if q[0] <= MID + 3 and q[1] >= MID - 3]
        if y < 600:
            if not mid: continue
            b = mid[0]
            l = [q for q in r if q[1] < b[0]]; rr = [q for q in r if q[0] > b[1]]
            if y > 300 and l and rr: rows[y] = [l[-1][0] if y < 570 else None, l[-1][1], b[0], b[1], rr[0][0], rr[0][1] if y < 570 else None]
            else: rows[y] = [b[0], None, None, None, None, b[1]]
        elif y < 1200:
            l = [q for q in r if q[0] < MID and q[1] > 170]; rr = [q for q in r if q[1] > MID and q[0] < 450]
            if l and rr:
                rows[y] = [l[0][0], l[0][1] if l[0][1] < MID + 12 else None, None, None, rr[-1][0] if rr[-1][0] > MID - 12 else None, rr[-1][1]]
    return rows


def fill(values, r=2):
    """Fills gaps between known rows and smooths."""
    v = np.array([np.nan if x is None else x for x in values], float); ok = ~np.isnan(v); i = np.arange(len(v))
    if not ok.any(): return v
    v = np.interp(i, i[ok], v[ok])
    p = np.pad(v, r, 'edge')
    return np.convolve(p, np.ones(2 * r + 1) / (2 * r + 1), 'valid')


HOLE = [(180, 212), (235, 213), (345, 221)]


def table(name, solid):
    m = measure(solid); rows = list(range(0, H, STEP)); n = len(rows)
    col = [[(m.get(y) or [None] * 6)[k] for y in rows] for k in range(6)]
    out = np.zeros((n, 6))
    # Arms: down to the wrist. Body: where it is seen apart from the arms.
    for e in (0, 5):
        c = [v if 190 <= y <= 560 else None for v, y in zip(col[e], rows)]; out[:, e] = fill(c)
    for e in (1, 2, 3, 4):
        c = [v if 350 <= y <= 590 else None for v, y in zip(col[e], rows)]; out[:, e] = fill(c)
    return out, m, col


dummy = load('dummy'); D, dm, dcol = table('dummy', dummy[..., 3] > 128)
rows = list(range(0, H, STEP)); K = lambda y: y // STEP


def ease(r, free=0.035):
    """Small differences are only how the underclothes sit: leave them."""
    return 1 + np.sign(r - 1) * np.maximum(np.abs(r - 1) - free, 0)


def fit(name):
    a = load('p-' + name); solid = a[..., 3] > 128
    r, g, b, al = [a[..., i] for i in range(4)]
    ys, xs = np.mgrid[0:H, 0:W]
    top = np.maximum(r, 1)
    # Cloth or skin? By colour, against a piece of the shirt and a piece of the arms.
    tint = np.dstack([g / top, b / top])
    shirt = (np.abs(xs - MID) < 40) & (ys > 320) & (ys < 420) & (al > 250)
    arm = (np.abs(xs - MID) > 105) & (ys > 280) & (ys < 480) & (al > 250)
    ref = [np.array([np.median(t[m]) for t in (tint[..., 0], tint[..., 1])]) for m in (shirt, arm)]
    light = [np.median(r[m]) for m in (shirt, arm)]
    far = [np.hypot(*(tint[..., k] - q[k] for k in (0, 1))) + 0.25 * np.abs(r - l) / 255 for q, l in zip(ref, light)]
    cream = (al > 40) & (ys > 160) & (ys < 760) & (far[0] < far[1]) & (np.abs(xs - MID) < np.where(ys < 350, 100, 165)) & ((ys > 188) | (np.abs(xs - MID) > 50))
    from PIL import ImageFilter
    c = np.asarray(Image.fromarray(cream).convert('L').filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(11))) > 0
    closed = Image.fromarray((c * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(11))
    c = c | (np.asarray(closed) > 0) & (ys > 240)  # seams and shadows belong to the cloth as well
    hem = max([y for y in range(500, 760) if c[y].sum() > 60] or [650])
    P, pm, pcol = table(name, solid)
    body = ease((P[:, 3] - P[:, 2]) / (D[:, 3] - D[:, 2]))
    out = np.zeros((len(rows), 6))
    legs = {}
    for y in rows:
        if hem + 15 < y < 1130 and dm.get(y) and pm.get(y):
            d, p = dm[y], pm[y]
            if None not in (d[0], d[1], d[4], d[5], p[0], p[1], p[4], p[5]): legs[y] = [p[0] - d[0], p[1] - d[1], p[4] - d[4], p[5] - d[5]]
    first = min(legs)
    at_waist = body[K(430)]
    for i, y in enumerate(rows):
        s = body[i]
        if y < 350: # shoulders: the arm hole lies between neck and arm
            t = max(0, min(1, (y - 200) / 150)); s = 1 + (body[K(350)] - 1) * t
            hole = np.interp(y, [p[0] for p in HOLE], [p[1] for p in HOLE])
            dl, dr = hole, 2 * MID - hole
            pl, pr = MID - (MID - dl) * s, MID + (dr - MID) * s
            d6 = [D[i, 0], dl, dl, dr, dr, D[i, 5]]
            p6 = [P[i, 0], pl, pl, pr, pr, P[i, 5]]
        elif y < 600:
            d6 = list(D[i]); mid = (D[i, 2] + D[i, 3]) / 2
            p6 = [P[i, 0], P[i, 1], mid + (D[i, 2] - mid) * s, mid + (D[i, 3] - mid) * s, P[i, 4], P[i, 5]]
        else:
            d = dm.get(y) or dm.get(min(1190, y)) or [250, 300, None, None, 320, 370]
            lo, li, ri, ro = d[0], d[1] or MID - 2, d[4] or MID + 2, d[5]
            if y >= first: v = legs.get(y) or legs[min(legs, key=lambda q: abs(q - y))]
            else:
                t = (y - 600) / (first - 600); v0 = [out[K(590)][2], 0, 0, out[K(590)][3]]
                v = [v0[e] * (1 - t) + legs[first][e] * t for e in range(4)]
            fade = 1 if y < 1100 else max(0, 1 - (y - 1100) / 80)
            v = [x * fade for x in v]
            d6 = [lo, li, MID, MID, ri, ro]; p6 = [lo + v[0], li + v[1], MID, MID, ri + v[2], ro + v[3]]
        out[i] = [p6[e] - d6[e] for e in range(6)]
        base[i] = d6
    # Smooth downwards, body and legs apart.
    for e in range(6):
        for a0, a1 in ((K(180), K(600)), (K(600), len(rows))) if 0 < e < 5 else ((K(180), K(600)), (K(610), len(rows))): out[a0:a1, e] = fill(list(out[a0:a1, e]), 3)
    neck = lambda t, y: (lambda q: q[-1][1] - q[0][0])(runs(t[y]))
    neckw = neck(solid, 158) / neck(dummy[..., 3] > 128, 158)
    head = runs(solid[95])[0] if len(runs(solid[95])) else (254, 362); dh = runs(dummy[95, :, 3] > 128)[0]
    face = (head[1] - head[0]) / (dh[1] - dh[0])
    # The picture without underclothes: skin in the neckline, nothing elsewhere.
    skin = (al > 200) & ~c & (ys > 175) & (ys < 330) & (np.abs(xs - MID) < 90)
    clean = a.copy()
    neckline = c & (ys < 340)
    level = np.median(r[c & (ys > 200) & (ys < 330)]) if neckline.any() else 220
    tone = np.array([np.median(a[..., k][skin]) for k in range(3)])
    shade = np.clip(r / level, 0.55, 1.12)
    soft = np.asarray(Image.fromarray((neckline * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    for k in range(3): clean[..., k] = clean[..., k] * (1 - soft) + tone[k] * (0.6 + 0.4 * shade) * soft
    clean[..., 3] = np.where(c & (ys >= 340), 0, clean[..., 3])

    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.clip(clean, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.png'))
    print(name, 'hem', hem, 'waist %.2f neck %.2f head %.2f' % (at_waist, neckw, face), 'legs', legs[first])
    return dict(neck=round(float(np.clip(neckw, 0.95, 1.3)), 2), head=round(float(np.clip(face, 0.97, 1.16)), 2), headX=int(round((head[0] + head[1]) / 2 - MID)), rows=[[int(round(v)) for v in r] for r in out[K(180):]])


base = np.zeros((len(rows), 6))
names = sorted(f[2:-4] for f in os.listdir(RAW) if f.startswith('p-') and f.endswith('.png'))
fits = {n: fit(n) for n in names}
with open(os.path.join(HERE, 'fits.ts'), 'w') as f:
    f.write('// Written by people.py: do not change by hand. From row 180 on, every 10th row of the figure:\n'
            '// left arm outer and inner edge, body left and right, right arm inner and outer edge (below row 600: the legs).\n'
            'export interface Fit { neck: number; head: number; headX: number; rows: number[][] }\n'
            '/** The dummy: where the edges are. */\nexport const BASE: number[][] = ' + json.dumps([[int(round(v)) for v in r] for r in base[K(180):]]) + ';\n'
            '/** Everybody: how far each edge lies from that of the dummy. */\nexport const FITS: Record<string, Fit> = {\n' + ''.join('  %s: %s,\n' % (n, json.dumps(v).replace('"', '')) for n, v in fits.items()) + '};\n')
