"""Pictures for judging a move without the game: python3 look.py out.png move ... (stand-in body, two views, every half beat)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
import body, moves

W, H, S = 150, 230, 105
LIMBS = [('hips', 'spine', .15, 'b'), ('spine', 'chest', .13, 'b'), ('chest', 'neck', .15, 'b'), ('neck', 'head', .05, 's'), ('head', 'crown', .095, 'h')]
for s in 'LR':
    LIMBS += [('neck', 'arm' + s, .05, 'b'), ('arm' + s, 'fore' + s, .045, s), ('fore' + s, 'hand' + s, .036, s), ('hand' + s, 'tip' + s, .03, 's'), ('hips', 'thigh' + s, .09, 'b'), ('thigh' + s, 'shin' + s, .075, s), ('shin' + s, 'foot' + s, .055, s), ('foot' + s, 'toes' + s, .045, 'f'), ('head', 'nose', .02, 's')]
COL = {'b': (60, 60, 75), 's': (225, 170, 140), 'h': (30, 30, 45), 'L': (40, 160, 190), 'R': (205, 60, 130), 'f': (240, 240, 240)}

def cell(X, i, side):
    im = Image.new('RGB', (W, H), (150, 150, 165)); d = ImageDraw.Draw(im); a = np.radians(side); parts = []
    def pr(p): x = p[0] * np.cos(a) - p[2] * np.sin(a); z = p[0] * np.sin(a) + p[2] * np.cos(a); return W / 2 + x * S, H - 14 - p[1] * S + z * 10, z
    d.line([(8, H - 14), (W - 8, H - 14)], fill=(120, 120, 140))
    for p, q, r, c in LIMBS:
        u, v = pr(X[p][i]), pr(X[q][i]); parts.append(((u[2] + v[2]) / 2, u, v, r, c))
    for z, u, v, r, c in sorted(parts, key=lambda p: p[0]):
        k = 1 + z * .25; col = tuple(int(max(0, min(255, e * k))) for e in COL[c]); w = r * S
        d.line([u[:2], v[:2]], fill=col, width=int(2 * w)); [d.ellipse([e[0] - w, e[1] - w, e[0] + w, e[1] + w], fill=col) for e in (u, v)]
    return im

if __name__ == '__main__':
    P = body.standin(); names = sys.argv[2:] or list(moves.M); rows = []
    for name in names:
        D, hips = body.dance(moves.M[name], P); X = body.places(D, hips, P); n = len(hips); row = Image.new('RGB', (W * 9, H * 2)); half = n // 2 if moves.M[name].get('mirror') and moves.M[name]['beats'] == 8 else n
        for k in range(9):
            i = min(int(round(half * k / 8)), n) % n
            for v, side in enumerate((0, 50)): row.paste(cell(X, i, side), (k * W, v * H))
        ImageDraw.Draw(row).text((4, 4), name, fill=(255, 255, 0)); rows.append(row)
    out = Image.new('RGB', (W * 9, H * 2 * len(rows)))
    for k, r in enumerate(rows): out.paste(r, (0, k * H * 2))
    out.save(sys.argv[1])
