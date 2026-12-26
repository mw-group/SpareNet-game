# Packs the pictures cut by cut.py into what the game loads: python3 atlas.py <cut folder> <assets/ui folder> <file for the table>
# One picture of 2048 x 2048 holds everything small, so that all of it is one draw. The engine can only cut a sheet into equal frames from its
# corner, so every piece lies at a multiple of its own size, and each size is a sheet of its own over the same file.
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

CUT, OUT, TABLE = sys.argv[1:4]
SIDE = 2048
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
P['strap'] = paper(cut('p0'), 480, 74)
P['rope'] = small(cut('p5'), 1020, 40)
red, grey = small(cut('red'), 508, 44), small(cut('grey'), 508, 44)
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
P['ring'], P['brush'], P['tally'], P['dot'], P['hook'] = fit(cut('m0'), 160, 160), small(cut('m2'), 256, 64), fit(cut('m3'), 48, 128), fit(cut('m1'), 48, 48), fit(cut('m4'), 64, 48)
P['seal'], P['worn'], P['half'] = fit(cut('seal0'), 250, 250), fit(cut('seal1'), 96, 96), fit(cut('seal2'), 96, 128)
w = cut('wash')
P['mark'] = small(Image.merge('RGBA', (*Image.new('RGB', w.size, (110, 106, 96)).split(), w.getchannel('A').point(lambda v: int(v * .42)))), 636, 84)
P['wash'] = small(w, 508, 144)
P['dark'], P['blank'] = Image.new('RGBA', (32, 32), (26, 24, 21, 255)), Image.new('RGBA', (32, 32), (233, 228, 217, 255))
font = ImageFont.truetype(os.path.join(CUT, 'body.ttf'), 46)
for c in '0123456789+':
    i = Image.new('RGBA', (32, 64), (36, 33, 30, 0))
    ImageDraw.Draw(i).text((16, 50), c, (36, 33, 30, 255), font, 'ms')
    P['n' + c] = i
things = sorted(f[2:-4] for f in os.listdir(CUT) if f.startswith('t-') and f.endswith('.png'))
for n in things:
    P['t-' + n] = fit(cut('t-' + n), 140, 140)

used, sheet, spots = np.zeros((SIDE // 4, SIDE // 4), bool), Image.new('RGBA', (SIDE, SIDE)), {}
for n, i in sorted(P.items(), key=lambda q: -max(q[1].size) * 10000 - min(q[1].size)):
    # Sizes are rounded up to a multiple of four, with a clear rim so that neighbours never run into each other.
    solid = n in ('dark', 'blank')
    w, h = [(v + (0 if solid or n[0] == 'n' else 4) + 3) // 4 * 4 for v in i.size]
    done = False
    for r in range(SIDE // h):
        for c in range(SIDE // w):
            y, x = r * h // 4, c * w // 4
            if not used[y:y + h // 4, x:x + w // 4].any():
                used[y:y + h // 4, x:x + w // 4] = True
                sheet.paste(i, (c * w + (w - i.width) // 2, r * h + (h - i.height) // 2))
                spots[n] = (w, h, r * (SIDE // w) + c, i.width, i.height)
                done = True
                break
        if done:
            break
    if not done:
        sys.exit('no room for ' + n)
print('atlas filled', round(used.mean() * 100), '%')


def write(i, name, colors=256):
    """A picture of few colours with soft edges; about a quarter of the size."""
    q = i.quantize(colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG) if colors else i
    q.save(os.path.join(OUT, name), optimize=True)


write(sheet, 'atlas.png', 0)
write(paper(card, 340, 313, m=20), 'card.png', 0)
write(paper(cut('ledger'), 1475, 985, dark=.5, m=24), 'ledger.png', 0)
for n in things:
    write(fit(cut('t-' + n), 320, 320), 'big/' + n + '.png', 128)
for f in sorted(os.listdir(CUT)):
    if not f.startswith('w-') or '-' not in f[2:]:
        continue
    word = cut(f[:-4])
    k = min(1100 / word.width, 250 / word.height)
    word = small(word, round(word.width * k), round(word.height * k))
    # The title stands on plain paper, the others lie over the picture.
    w = Image.new('RGBA', (word.width + 300, word.height + 110)) if f.endswith('-title.png') else small(cut('wash'), word.width + 300, word.height + 110)
    w.alpha_composite(word, (150, 55))
    write(w, 'words/' + f[2:])
# Round faces for the engine's own touch buttons.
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
    write(i, n + '.png')
i = c.copy()
i[..., 3] = np.clip(100 - R, 0, 1) * 255 * .55
i = Image.fromarray(i.astype(np.uint8))
i.alpha_composite(small(cut('m0'), 220, 220))
write(i, 'stick.png')
write(small(cut('m1'), 110, 110), 'knob.png')

sizes = {}
for n, (w, h, f, iw, ih) in spots.items():
    sizes.setdefault((w, h), 'u%dx%d' % (w, h))
with open(TABLE, 'w') as o:
    o.write("// Written by art/ui/atlas.py: run art/ui/make.mjs again instead of changing this file.\n")
    o.write("// Where the small pictures of the interface lie in assets/ui/atlas.png: [sheet, frame, width of the frame, height, room for the shadow on each side], in pixels of the file.\n")
    o.write("import type { SheetDef } from '../../../engine/api/core';\n\n")
    o.write('export const FILLS = %s;\n' % FILLS)
    o.write('export const THINGS = %s;\n' % str(things))
    shadowed = ('slip', 'tab', 'tab-dim', 'tag', 'tag-dim', 'chip', 'strap')
    o.write('export const SPOTS: Record<string, [string, number, number, number, number, number]> = {\n')
    for n in sorted(spots):
        w, h, f, iw, ih = spots[n]
        m = M if n in shadowed else 0
        o.write("  '%s': ['%s', %d, %d, %d, %d, %d],\n" % (n, sizes[(w, h)], f, w, h, (w - iw) // 2 + m, (h - ih) // 2 + m))
    o.write('};\n')
    o.write("const frames = (names: string[]): SheetDef['anims'] => Object.fromEntries(names.map((n) => [n, { frames: [SPOTS[n][1]], fps: 1, loop: false }]));\n")
    o.write("export const SHEETS: Record<string, SheetDef> = {};\nfor (const n in SPOTS) { const [s, , w, h] = SPOTS[n]; SHEETS[s] ??= { file: 'ui/atlas.png', frameWidth: w, frameHeight: h, anims: frames(Object.keys(SPOTS).filter((q) => SPOTS[q][0] === s)) }; }\n")
print('sheets', len(sizes), 'pieces', len(spots))
