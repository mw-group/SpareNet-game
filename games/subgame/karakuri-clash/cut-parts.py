#!/usr/bin/env python3
"""Cut the drawn sheets of puppet pieces (art/<id>_parts.png) into single pictures and measure their joints.

    python3 games/subgame/karakuri-clash/cut-parts.py [--look]

Writes assets/<id>_<piece>.png and parts.ts, which look.ts reads. A leg piece is cut once more at the ankle,
so that the foot can stay flat on the floor. --look also writes art/<id>_check.png with the joints marked.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
# Pieces in reading order, two rows of four.
NAMES = {
    'sao': ['head', 'body', 'arm', 'fore', 'thigh', 'shin', 'tail', 'pole'],
    'iwao': ['head', 'body', 'arm', 'fore', 'thigh', 'shin', 'belt', 'gear'],
    'tsubame': ['head', 'body', 'arm', 'fore', 'thigh', 'shin', 'wing', 'tail'],
    'hibana': ['head', 'body', 'arm', 'fore', 'thigh', 'shin', 'belt', 'ball'],
}
# Files are three times the size on the screen; a puppet of 200 units is drawn 200 high.
TALL = 3


def pieces(alpha):
    """Boxes of the separate pieces, found on a picture a quarter the size."""
    small = alpha[::4, ::4] > 40
    seen = np.zeros(small.shape, int)
    boxes, n = [], 0
    for y, x in zip(*np.nonzero(small)):
        if seen[y, x]:
            continue
        n += 1
        stack, seen[y, x] = [(y, x)], n
        x0 = x1 = x
        y0 = y1 = y
        count = 0
        while stack:
            cy, cx = stack.pop()
            count += 1
            x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
            for ny in range(max(0, cy - 1), min(small.shape[0], cy + 2)):
                for nx in range(max(0, cx - 1), min(small.shape[1], cx + 2)):
                    if small[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = n
                        stack.append((ny, nx))
        boxes.append((count, n, x0, y0, x1, y1))
    boxes = sorted(boxes, reverse=True)
    big = [b for b in boxes if b[0] > boxes[0][0] * 0.015]
    return big, seen


def lift(img, seen, n):
    """One piece alone, trimmed."""
    mask = Image.fromarray(((seen == n) * 255).astype('uint8')).resize((seen.shape[1] * 4, seen.shape[0] * 4), Image.NEAREST)
    m = np.zeros((img.height, img.width), bool)
    a = np.array(mask)[: img.height, : img.width] > 0
    m[: a.shape[0], : a.shape[1]] = a
    for _ in range(5):
        m[1:] |= m[:-1]; m[:-1] |= m[1:]; m[:, 1:] |= m[:, :-1]; m[:, :-1] |= m[:, 1:]
    px = np.array(img)
    px[~m] = 0
    out = Image.fromarray(px)
    return out.crop(out.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox())


def widths(img):
    a = np.array(img)[:, :, 3] > 90
    w = a.sum(1)
    mid = np.array([np.nonzero(r)[0].mean() if r.any() else img.width / 2 for r in a])
    return w, mid


def joint(img, end):
    """The round disc at the upper (0) or lower (1) end of a limb: its centre."""
    w, mid = widths(img)
    if end:
        w, mid = w[::-1], mid[::-1]
    part = w[: max(4, int(len(w) * 0.16))]
    r = part.max() / 2
    at = int(min(r, len(w) * 0.2))
    return float(mid[: 2 * at + 1].mean()), (img.height - at if end else at)


def main():
    lines = ['// Made by cut-parts.py from the drawn sheets: size of every piece in its file, and its joints as shares of it.', '',
             'export interface Cut { w: number; h: number; a: [number, number]; b: [number, number] }', '',
             'export const CUTS: Record<string, Cut> = {']
    for who, names in NAMES.items():
        file = HERE / 'art' / f'{who}_parts.png'
        if not file.exists():
            continue
        img = Image.open(file).convert('RGBA')
        big, seen = pieces(np.array(img)[:, :, 3])
        # Two rows; within a row from left to right.
        big = sorted(big, key=lambda b: (b[3] + b[5]) / 2)
        rows = [sorted(big[:4], key=lambda b: b[2]), sorted(big[4:], key=lambda b: b[2])]
        print(who, 'pieces', len(big), [(b[4] - b[2] + 1, b[5] - b[3] + 1) for r in rows for b in r])
        if len(big) != 8:
            print('  not eight pieces: look at the sheet')
        for name, b in zip(names, [b for r in rows for b in r]):
            p = lift(img, seen, b[1])
            todo = [(name, p)]
            if name == 'shin':
                w, _ = widths(p)
                usual = np.median(w[int(len(w) * 0.3): int(len(w) * 0.65)])
                cut = next((y for y in range(int(len(w) * 0.62), len(w)) if w[y] > usual * 1.25), int(len(w) * 0.8))
                foot = p.crop((0, max(0, cut - 6), p.width, p.height))
                foot = foot.crop(foot.getchannel('A').getbbox())
                todo = [('shin', p.crop((0, 0, p.width, min(p.height, cut + 10)))), ('foot', foot)]
                todo[0] = ('shin', todo[0][1].crop(todo[0][1].getchannel('A').getbbox()))
            if name == 'pole' and p.width > p.height:
                todo = [(name, p.rotate(90, expand=True))]
            for n, q in todo:
                a, bb = joint(q, 0), joint(q, 1)
                q.save(HERE / 'assets' / f'{who}_{n}.png')
                # The same piece in dusk colours, for a puppet that meets its own kind.
                px = np.array(q).astype('float32')
                grey = px[:, :, :3] @ np.array([0.3, 0.55, 0.15], 'float32')
                px[:, :, :3] = np.stack([grey * 0.42 + px[:, :, 0] * 0.16 + 14, grey * 0.4 + px[:, :, 1] * 0.14 + 10, grey * 0.62 + px[:, :, 2] * 0.2 + 34], 2)
                Image.fromarray(px.clip(0, 255).astype('uint8')).save(HERE / 'assets' / f'{who}_{n}_x.png')
                lines.append(f"  {who}_{n}: {{ w: {q.width}, h: {q.height}, a: [{a[0] / q.width:.3f}, {a[1] / q.height:.3f}], b: [{bb[0] / q.width:.3f}, {bb[1] / q.height:.3f}] }},")
                if '--look' in sys.argv:
                    c = Image.new('RGBA', q.size, '#7f8fa0')
                    c.alpha_composite(q)
                    d = ImageDraw.Draw(c)
                    for x, y in (a, bb):
                        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill='#ff00ff')
                    c.save(HERE / 'art' / f'check_{who}_{n}.png')
    lines.append('};')
    (HERE / 'parts.ts').write_text('\n'.join(lines) + '\n')


main()
