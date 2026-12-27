# Packs the pictures cut by cut.py into what the game loads: python3 atlas.py <cut folder> <assets/ui folder> <file for the table>
# atlas.png holds everything small that is needed at any time, so that all of it is one draw; things.png the things in the bag, fetched when it is
# first opened. The engine can only cut a sheet into equal frames from its corner, so every piece lies at a multiple of its own size, and each size
# is a sheet of its own over the same file.
# Memory on the graphics card: a picture of its own that is no larger than 512 either way is copied by the base engine into a common one of
# 2048 x 2048 (17 MB) that never goes again. So every single picture here is wider than that, also after it has been halved.
import os
import random
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from kinds import kinds

CUT, OUT, TABLE = sys.argv[1:4]
WIDE, HIGH = 1024, 1536
os.makedirs(os.path.join(OUT, 'big'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'words'), exist_ok=True)


def cut(n):
    return Image.open(os.path.join(CUT, n + '.png')).convert('RGBA')


def small(i, w, h):
    """Smaller without a dark or white rim: the colours are weighed by how much of them there is."""
    a = np.asarray(i).astype(np.float32) / 255
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    b = np.dstack([np.asarray(Image.fromarray(a[..., k]).resize((w, h), Image.LANCZOS)) for k in range(4)])
    al = np.clip(b[..., 3:], 0, 1)
    return Image.fromarray((np.clip(np.dstack([b[..., :3] / np.maximum(al, 1e-3), al]), 0, 1) * 255).astype(np.uint8))


def fit(i, w, h):
    """Whole and undistorted in the middle of a field of this size."""
    k = min(w / i.width, h / i.height)
    j, o = small(i, max(1, round(i.width * k)), max(1, round(i.height * k))), Image.new('RGBA', (w, h))
    o.paste(j, ((w - j.width) // 2, (h - j.height) // 2))
    return o


M = 14  # room for the shadow round a paper


def paper(i, w, h, light=1.0, dark=0.4, m=M):
    j = small(i, w, h)
    if light != 1:
        j = Image.merge('RGBA', (*ImageEnhance.Brightness(j.convert('RGB')).enhance(light).split(), j.getchannel('A')))
    o = Image.new('RGBA', (w + 2 * m, h + 2 * m))
    s = Image.new('L', o.size)
    s.paste(j.getchannel('A'), (m, m + 5))
    s = s.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * dark))
    o.paste(Image.new('RGBA', o.size, (0, 0, 0, 255)), (0, 0), s)
    o.putalpha(s)
    return Image.alpha_composite(o, Image.composite(padded(j, m), Image.new('RGBA', o.size), Image.new('L', o.size, 255)))


def padded(j, m):
    o = Image.new('RGBA', (j.width + 2 * m, j.height + 2 * m))
    o.paste(j, (m, m))
    return o


FILLS = [1, .9, .81, .73, .65, .58, .51, .44, .37, .31, .25, .19, .13, .08]


def dried(i, k):
    """A brush stroke that has dried out from the right: its start stays as it is, its dry tail is moved to where it ends now."""
    a = np.asarray(i).astype(np.float32)
    w = a.shape[1]
    x = np.arange(w)
    c0, c1 = k * .45 * w, k * .75 * w
    left = np.clip((c1 - x) / (c1 - c0), 0, 1)
    right = np.clip((x - c0) / ((c1 - c0) * .4), 0, 1)
    end = round(w * k)
    moved = np.zeros_like(a)
    moved[:, :end] = a[:, w - end:]
    al = 255 * (1 - (1 - a[..., 3] / 255 * left) * (1 - moved[..., 3] / 255 * right))
    use = (a[..., 3] * left >= moved[..., 3] * right)[..., None]
    if k == 1:
        return i
    return Image.fromarray(np.dstack([np.where(use, a[..., :3], moved[..., :3]), al]).astype(np.uint8))


P = {}
slip, tag, card = cut('p1'), cut('p2'), cut('p4')
P['slip'] = paper(slip, 650, 218)
P['tab'], P['tab-dim'] = paper(slip, 240, 110), paper(slip, 240, 110, .84)
P['tag'], P['tag-dim'] = paper(tag, 230, 250), paper(tag, 230, 250, .84)
P['chip'] = paper(card, 100, 100)
P['rope'] = small(cut('p5'), 1020, 40)
red, grey = small(cut('red'), 508, 36), small(cut('grey'), 337, 24)
for n, i in [('red', red), ('grey', grey)]:
    for q, k in enumerate(FILLS):
        P['%s%d' % (n, q)] = dried(i, k)
P['pale'] = small(cut('pale'), 508, 44)
P['line'] = small(cut('black'), 636, 8)
rod = cut('rod')
for m in (.3, .7, 1):
    t = small(cut('m3'), round(rod.width * .012), round(rod.width * .05))
    rod.alpha_composite(t, (round(rod.width * (.22 + .72 * m - .006)), round(rod.width * .068)))
P['rod'] = small(rod, 636, round(636 * rod.height / rod.width))
P['stone'] = fit(cut('stone'), 96, 96)
P['ring'], P['brush'], P['tally'] = fit(cut('m0'), 160, 160), small(cut('m2'), 256, 64), fit(cut('m3'), 48, 128)
P['seal'], P['worn'], P['half'] = fit(cut('seal0'), 250, 250), fit(cut('seal1'), 96, 96), fit(cut('seal2'), 96, 128)
w = cut('wash')
P['mark'] = small(Image.merge('RGBA', (*Image.new('RGB', w.size, (110, 106, 96)).split(), w.getchannel('A').point(lambda v: int(v * .42)))), 636, 84)
P['dark'], P['blank'] = Image.new('RGBA', (32, 32), (26, 24, 21, 0)), Image.new('RGBA', (32, 32), (233, 228, 217, 0))
for n in ('dark', 'blank'):
    # Always laid far over the edges of the screen, so the clear rim is never seen; without it a line of the colour shows at the edge of a neighbour.
    P[n].paste(P[n].getpixel((0, 0))[:3] + (255,), (2, 2, 30, 30))
font = ImageFont.truetype(os.path.join(CUT, 'body.ttf'), 46)
for c in '0123456789+':
    i = Image.new('RGBA', (32, 64), (36, 33, 30, 0))
    ImageDraw.Draw(i).text((16, 50), c, (36, 33, 30, 255), font, 'ms')
    P['n' + c] = i
things = sorted(f[2:-4] for f in os.listdir(CUT) if f.startswith('t-') and f.endswith('.png'))
for n in ('flask', 'crumb', 'pillow'):
    P['h-' + n] = fit(cut('t-' + n), 92, 92)

P.update(kinds())


def lay(order):
    """Where each piece goes when they are laid down in this order, or None."""
    used, at = np.zeros((HIGH // 4, WIDE // 4), bool), {}
    for n in order:
        w, h = cell[n]
        for f in range((HIGH // h) * (WIDE // w)):
            y, x = f // (WIDE // w) * h // 4, f % (WIDE // w) * w // 4
            if not used[y:y + h // 4, x:x + w // 4].any():
                used[y:y + h // 4, x:x + w // 4] = True
                at[n] = f
                break
        else:
            return None
    return at


# Sizes are rounded up to a multiple of four, with a clear rim so that neighbours never run into each other.
cell = {n: [(v + (0 if n in ('dark', 'blank') or n[0] == 'n' else 4) + 3) // 4 * 4 for v in i.size] for n, i in P.items()}
# Pieces of one size stay together; the order of the sizes is tried until all of them have room.
dice, kinds, at = random.Random(1), sorted({tuple(c) for c in cell.values()}, key=lambda c: -c[0] * c[1]), None
for go in range(400):
    order = kinds if not go else sorted(kinds, key=lambda c: -c[0] * c[1] * dice.uniform(0.2, 1))
    at = lay([n for c in order for n in sorted(P) if tuple(cell[n]) == c])
    if at:
        break
if not at:
    sys.exit('no room')
sheet, spots = Image.new('RGBA', (WIDE, HIGH)), {}
for n, i in P.items():
    w, h = cell[n]
    sheet.paste(i, (at[n] % (WIDE // w) * w + (w - i.width) // 2, at[n] // (WIDE // w) * h + (h - i.height) // 2))
    spots[n] = (w, h, at[n], i.width, i.height)
print('atlas filled', round(sum(w * h for w, h in cell.values()) / WIDE / HIGH * 100), '%, order', go)
bag = Image.new('RGBA', (WIDE, -(-len(things) // 7) * 144))
for i, n in enumerate(things):
    bag.paste(fit(cut('t-' + n), 140, 140), (i % 7 * 144 + 2, i // 7 * 144 + 2))
    spots['t-' + n] = (144, 144, i, 140, 140)


BIG = 1040  # width of a single picture


def write(i, name, colors=256):
    """A picture of few colours with soft edges; about a quarter of the size."""
    q = i.quantize(colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG) if colors else i
    q.save(os.path.join(OUT, name), optimize=True)


write(sheet, 'atlas.png', 0)
write(bag, 'things.png', 0)
write(paper(card, 640, 313, m=20), 'card.png', 0)
write(paper(cut('ledger'), 1475, 985, dark=.5, m=24), 'ledger.png', 0)
for n in things:
    i = Image.new('RGBA', (BIG, 320))
    i.paste(fit(cut('t-' + n), 320, 320), ((BIG - 320) // 2, 0))
    write(i, 'big/' + n + '.png', 128)
for f in sorted(os.listdir(CUT)):
    if not f.startswith('w-') or '-' not in f[2:] or f == 'w-en-title.png':
        continue
    word = cut(f[:-4])
    k = min(1100 / word.width, 250 / word.height)
    word = small(word, round(word.width * k), round(word.height * k))
    # The title and the last sentence stand on plain paper, the others lie over the picture.
    w = Image.new('RGBA', (word.width + 300, word.height + 110)) if f.endswith(('-title.png', '-end.png')) else small(cut('wash'), word.width + 300, word.height + 110)
    w.alpha_composite(word, (150, 55))
    if w.width < BIG:
        i = Image.new('RGBA', (BIG, w.height))
        i.paste(w, ((BIG - w.width) // 2, 0))
        w = i
    write(w, 'words/' + f[2:])
# Round faces for the engine's own touch buttons, drawn wide; the button makes them round again and never halves them.
Y, X = np.mgrid[0:220, 0:220]
R = np.hypot(X - 109.5, Y - 109.5)
c = np.asarray(small(card, 220, 220)).astype(np.float32)
for n, ring, a in [('pad', 'm0', .86), ('pad-big', 'm5', .92)]:
    i = c.copy()
    i[..., 3] = np.clip(100 - R, 0, 1) * 255 * a
    i = Image.fromarray(i.astype(np.uint8))
    if n == 'pad-big':
        q = cut('m0')
        i.alpha_composite(small(q, 220, 220))
    i.alpha_composite(small(cut('m0'), 220, 220))
    write(i.resize((520, 220), Image.LANCZOS), n + '.png')
i = c.copy()
i[..., 3] = np.clip(100 - R, 0, 1) * 255 * .55
i = Image.fromarray(i.astype(np.uint8))
i.alpha_composite(small(cut('m0'), 220, 220))
write(i.resize((520, 220), Image.LANCZOS), 'stick.png')
write(small(cut('m1'), 520, 110), 'knob.png')

sizes = {}
for n, (w, h, f, iw, ih) in spots.items():
    sizes.setdefault((n[:2] == 't-', w, h), 'ui-things' if n[:2] == 't-' else 'u%dx%d' % (w, h))
with open(TABLE, 'w') as o:
    o.write("// Written by art/ui/atlas.py: run it again instead of changing this file.\n")
    o.write("// Where the small pictures of the interface lie in assets/ui/atlas.png, and in things.png those that begin with t-: [sheet, frame, width of the frame, height, room for the shadow on each side], in pixels of the file.\n")
    o.write("import type { SheetDef } from '../../../engine/api/core';\n\n")
    o.write('export const FILLS = %s;\n' % FILLS)
    o.write('export const THINGS = %s;\n' % str(things))
    o.write('/** How much wider than high the large picture of a thing is; the thing stands in the middle. */\nexport const BIG = %s;\n' % (BIG / 320))
    shadowed = ('slip', 'tab', 'tab-dim', 'tag', 'tag-dim', 'chip')
    o.write('export const SPOTS: Record<string, [string, number, number, number, number, number]> = {\n')
    for n in sorted(spots):
        w, h, f, iw, ih = spots[n]
        m = M if n in shadowed else 0
        o.write("  '%s': ['%s', %d, %d, %d, %d, %d],\n" % (n, sizes[(n[:2] == 't-', w, h)], f, w, h, (w - iw) // 2 + m, (h - ih) // 2 + m))
    o.write('};\n')
    o.write("const frames = (names: string[]): SheetDef['anims'] => Object.fromEntries(names.map((n) => [n, { frames: [SPOTS[n][1]], fps: 1, loop: false }]));\n")
    o.write("export const SHEETS: Record<string, SheetDef> = {};\nfor (const n in SPOTS) { const [s, , w, h] = SPOTS[n]; SHEETS[s] ??= { file: s === 'ui-things' ? 'ui/things.png' : 'ui/atlas.png', frameWidth: w, frameHeight: h, anims: frames(Object.keys(SPOTS).filter((q) => SPOTS[q][0] === s)) }; }\n")
print('sheets', len(sizes), 'pieces', len(spots))
