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
# Joints read off the drawn sheets, as shares of each piece: the one it hangs from, then the next one.
JOINTS = {
    'sao_arm': (.48, .145, .48, .90), 'sao_fore': (.41, .09, .56, .87), 'sao_thigh': (.62, .085, .48, .92), 'sao_shin': (.59, .08, .435, .87),
    'sao_foot': (.36, .10, .5, .9), 'sao_head': (.615, .875, .5, .1), 'sao_body': (.50, .62, .5, .03), 'sao_tail': (.85, .08, .3, .95),
    'tsubame_arm': (.50, .16, .46, .885), 'tsubame_fore': (.19, .07, .75, .87), 'tsubame_thigh': (.30, .10, .42, .91), 'tsubame_shin': (.45, .08, .37, .83),
    'tsubame_foot': (.36, .10, .5, .9), 'tsubame_head': (.725, .91, .5, .1), 'tsubame_body': (.52, .92, .45, .03), 'tsubame_wing': (.84, .07, .28, .97),
    'hibana_arm': (.52, .10, .51, .91), 'hibana_fore': (.42, .10, .5, .85), 'hibana_thigh': (.50, .10, .41, .91), 'hibana_shin': (.45, .10, .33, .83),
    'hibana_foot': (.40, .10, .5, .9), 'hibana_head': (.61, .93, .5, .1), 'hibana_body': (.50, .93, .5, .03), 'hibana_belt': (.35, .15, .3, .9), 'hibana_ball': (.45, .13, .5, .9),
    'iwao_arm': (.77, .18, .43, .89), 'iwao_fore': (.445, .095, .55, .80), 'iwao_thigh': (.54, .10, .50, .90), 'iwao_shin': (.47, .12, .40, .87),
    'iwao_foot': (.36, .10, .5, .9), 'iwao_head': (.497, .89, .5, .1), 'iwao_body': (.51, .915, .5, .03), 'iwao_belt': (.45, .20, .7, .9),
}
# Parts of a piece that are drawn separately and must not show twice.
ERASE = {'sao_head': [(0, 0), (.43, 0), (.40, .10), (.345, .20), (.285, .30), (.265, .42), (.25, .75), (0, .75)]}
# Limbs of the far side are a little darker.
FAR = ('arm', 'fore', 'thigh', 'shin', 'foot', 'wing')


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
                key = f'{who}_{n}'
                if key in ERASE:
                    hole = Image.new('L', q.size, 0)
                    ImageDraw.Draw(hole).polygon([(x * q.width, y * q.height) for x, y in ERASE[key]], fill=255)
                    q.paste((0, 0, 0, 0), (0, 0), hole)
                a, bb = joint(q, 0), joint(q, 1)
                if key in JOINTS:
                    j = JOINTS[key]
                    a, bb = (j[0] * q.width, j[1] * q.height), (j[2] * q.width, j[3] * q.height)
                q.save(HERE / 'assets' / f'{who}_{n}.png')
                # The same piece in dusk colours, for a puppet that meets its own kind.
                px = np.array(q).astype('float32')
                grey = px[:, :, :3] @ np.array([0.3, 0.55, 0.15], 'float32')
                px[:, :, :3] = np.stack([grey * 0.42 + px[:, :, 0] * 0.16 + 14, grey * 0.4 + px[:, :, 1] * 0.14 + 10, grey * 0.62 + px[:, :, 2] * 0.2 + 34], 2)
                Image.fromarray(px.clip(0, 255).astype('uint8')).save(HERE / 'assets' / f'{who}_{n}_x.png')
                lines.append(f"  {who}_{n}: {{ w: {q.width}, h: {q.height}, a: [{a[0] / q.width:.3f}, {a[1] / q.height:.3f}], b: [{bb[0] / q.width:.3f}, {bb[1] / q.height:.3f}] }},")
                if n in FAR:
                    px = np.array(q).astype('float32')
                    px[:, :, :3] *= np.array([0.68, 0.66, 0.74], 'float32')
                    Image.fromarray(px.astype('uint8')).save(HERE / 'assets' / f'{who}_{n}_b.png')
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

# Portraits for the health bars, cut from the full figures: how much of the height the head takes.
for who, share in {'sao': .22, 'tsubame': .17, 'iwao': .20, 'hibana': .25}.items():
    whole = HERE / 'assets' / f'{who}.png'
    if whole.exists():
        im = Image.open(whole).convert('RGBA')
        l, t, r, b = im.getbbox()
        size = round((b - t) * share)
        xs = np.where(np.array(im)[t:t + size, :, 3] > 60)[1]
        # The face looks to the right, so the front of the head decides.
        x = int(xs.max()) - round(size * .93)
        im.crop((x, t - round(size * .03), x + size, t - round(size * .03) + size)).resize((162, 162), Image.LANCZOS).save(HERE / 'assets' / f'{who}_face.png')
