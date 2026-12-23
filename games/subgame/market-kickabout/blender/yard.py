"""The covered market after closing: wet stone, four stalls as boards, crates, goals, paper lanterns.

    Blender -b --factory-startup -P yard.py -- [--quick]

Lit once by Cycles, the light kept in pictures. Tools come from the billiards hall (room.py there). Blender's x is the
game's x, its -y the game's z: the stalls stand on the far side.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '../../upstairs-billiards/blender'))
import room as R  # noqa: E402
from room import Stuff, bake, box, export, extrude, join, lathe, look, metal, new, picture, wood  # noqa: E402

R.OUT = os.path.join(here, '../assets')
R.LOOK = os.path.join(here, '../../art-tool/build/p02d-look')
R.TEX = os.path.join(here, 'tex')

LONG, WIDE, GOAL, BAR, DEEP = 11.0, 6.4, 1.65, 1.7, 0.9
FX, FY = 15.0, 10.0  # half of the floor that is drawn
rnd = random.Random(5)


# ───────── the floor: stone setts, worn chalk lines ─────────
def stones(path, w=3072):
    h = int(w * FY / FX)
    y, x = np.mgrid[0:h, 0:w].astype('f')
    x, y = (x + 0.5) / w * 2 * FX - FX, (y + 0.5) / h * 2 * FY - FY
    rng = np.random.default_rng(3)

    def soft(scale, seed):
        g = np.random.default_rng(seed).random((64, 64))
        u, v = (x / scale) % 64, (y / scale) % 64
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        n = lambda p, q: g[p % 64, q % 64]  # noqa: E731
        return n(i, j) * (1 - a) * (1 - b) + n(i + 1, j) * a * (1 - b) + n(i, j + 1) * (1 - a) * b + n(i + 1, j + 1) * a * b
    sx, sy = 0.62, 0.36
    wob = (soft(0.3, 1) - 0.5) * 0.05
    row = np.floor((y + wob) / sy)
    fx = (x + wob) / sx + 0.5 * (row % 2)
    col = np.floor(fx)
    tone = rng.random((97, 89))[(row.astype(int) % 97), (col.astype(int) % 89)]
    hue = rng.random((97, 89))[(col.astype(int) % 97), (row.astype(int) % 89)]
    u, v = (fx - col - 0.5) * sx, ((y + wob) / sy - row - 0.5) * sy
    edge = np.minimum(sx / 2 - np.abs(u), sy / 2 - np.abs(v))
    joint = np.clip((edge - 0.012) / 0.02, 0, 1)
    dome = np.clip(edge / 0.13, 0, 1) ** 0.5
    a = np.stack([0.30 + 0.05 * hue, 0.30 + 0.02 * hue, 0.33 - 0.03 * hue], -1) * (0.98 + 0.15 * tone + 0.08 * dome + 0.1 * (soft(0.09, 4) - 0.5))[..., None]
    wet = np.clip((soft(2.1, 7) * 0.65 + soft(0.8, 8) * 0.35 - 0.52) * 5, 0, 1)
    a = a * (1 - 0.07 * wet)[..., None]
    a = a * joint[..., None] + np.array([0.2, 0.195, 0.21]) * (1 - joint)[..., None]
    # Chalk: the middle, the ring, the keepers' ground.
    t = 0.07
    line = np.abs(x) < t
    r = np.hypot(x, y)
    line |= np.abs(r - 1.7) < t
    line |= r < 0.13
    for s in (-1, 1):
        q = np.hypot((x - s * LONG), y)
        line |= (np.abs(q - 3.1) < t) & (np.abs(x) < LONG)
        line |= (np.abs(x - s * (LONG - 0.03)) < t) & (np.abs(y) < GOAL)
    line &= (np.abs(x) < LONG + 0.05) & (np.abs(y) < WIDE)
    chalk = line * np.clip(0.8 + 0.6 * soft(0.11, 9) - 0.2 * soft(0.5, 10), 0, 0.97) * (0.8 + 0.2 * joint)
    a = a * (1 - chalk[..., None]) + np.array([0.95, 0.94, 0.88]) * chalk[..., None]
    im = bpy.data.images.new('stones', w, h)
    px = np.ones((h, w, 4), 'f')
    px[..., :3] = np.where(a < 0.0031308, a * 12.92, 1.055 * np.clip(a, 1e-6, 1) ** (1 / 2.4) - 0.055)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()


# ───────── things ─────────
def crate(at, size, stuff, inside, turn=0, slats=3, open_=True):
    """A box of slats, `at` in the middle of its foot. Closed ones are one block with slats on it."""
    x, y, z = at
    w, d, h = size
    a = math.radians(turn)
    out = [box((x, y, z + h * 0.48), (w - 0.05, d - 0.05, h * 0.92), inside, turn=turn)]
    for i in range(slats):
        q = z + h * (i + 0.5) / slats
        sh = h / slats * 0.78
        for u, v, sw, sd in ((0, d / 2 - 0.012, w, 0.024), (0, -d / 2 + 0.012, w, 0.024), (w / 2 - 0.012, 0, 0.024, d), (-w / 2 + 0.012, 0, 0.024, d)):
            out.append(box((x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v, q), (sw, sd, sh), stuff, turn=turn))
    for u in (-1, 1):
        for v in (-1, 1):
            px, py = u * (w / 2 - 0.03), v * (d / 2 - 0.03)
            out.append(box((x + math.cos(a) * px - math.sin(a) * py, y + math.sin(a) * px + math.cos(a) * py, z + h / 2 + 0.01), (0.075, 0.075, h + 0.02), stuff, turn=turn))
    return out


def egg(at, r, stuff, squash=1.0, sides=8, rings=5, tall=1.0):
    p = [(math.sin(math.pi * i / rings) * r, -math.cos(math.pi * i / rings) * r * tall) for i in range(rings + 1)]
    return lathe(p, sides, stuff, at=at, squash=squash)


def striped(name, a, b, wide=0.32):
    s = Stuff(name, a, 0.9)
    co, sep = s.node('ShaderNodeTexCoord'), s.node('ShaderNodeSeparateXYZ')
    s.link(co.outputs['Object'], sep.inputs[0])
    m = s.node('ShaderNodeMath')
    m.operation = 'PINGPONG'
    m.inputs[1].default_value = wide
    s.link(sep.outputs['X'], m.inputs[0])
    c = s.node('ShaderNodeMath')
    c.operation = 'GREATER_THAN'
    c.inputs[1].default_value = wide / 2
    s.link(m.outputs[0], c.inputs[0])
    mix = s.node('ShaderNodeMix', data_type='RGBA')
    s.link(c.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value, mix.inputs[7].default_value = (*a, 1), (*b, 1)
    return s.color(mix.outputs[2])


STALLS = {
    'fish': dict(x=-8.05, a=(0.03, 0.17, 0.42), b=(0.75, 0.78, 0.78), front=(0.05, 0.2, 0.4)),
    'greens': dict(x=-2.7, a=(0.06, 0.27, 0.05), b=(0.8, 0.76, 0.52), front=(0.09, 0.25, 0.07)),
    'bakery': dict(x=2.7, a=(0.62, 0.2, 0.025), b=(0.82, 0.72, 0.52), front=(0.5, 0.2, 0.05)),
    'flowers': dict(x=8.05, a=(0.42, 0.04, 0.22), b=(0.82, 0.62, 0.68), front=(0.35, 0.05, 0.2)),
}
WIDTH = 4.7


def stall(kind, stuff):
    o = STALLS[kind]
    x, y0 = o['x'], -WIDE - 0.02
    wood1, dark, steel = stuff['wood'], stuff['dark'], stuff['steel']
    paint = wood('front-' + kind, tuple(c * 1.25 for c in o['front']), tuple(c * 0.6 for c in o['front']), 5, 'x')
    cloth = striped('cloth-' + kind, o['a'], o['b'])
    out = []
    # The counter: its front is the board the ball comes back from.
    for i in range(3):
        out.append(box((x, y0 - 0.03, 0.17 + i * 0.3), (WIDTH, 0.06, 0.275), paint, bevel=0.012, segments=1))
    for u in (-0.5, -0.17, 0.17, 0.5):
        out.append(box((x + u * (WIDTH - 0.1), y0 - 0.0, 0.47), (0.1, 0.05, 0.94), dark, bevel=0.01, segments=1))
    out.append(box((x, y0 - 0.6, 0.98), (WIDTH + 0.12, 1.24, 0.07), wood1, bevel=0.015, segments=1))
    # Posts, the cloth roof and its hanging edge.
    for u in (-1, 1):
        for y, h in ((y0 - 0.14, 2.62), (y0 - 1.95, 3.25)):
            out.append(box((x + u * (WIDTH / 2 - 0.06), y, h / 2), (0.1, 0.1, h), dark, bevel=0.012, segments=1))
    n, v, f = 18, [], []
    for i in range(n + 1):
        px = x + (i / n - 0.5) * (WIDTH + 0.3)
        sag = 0.05 * math.sin(i * math.pi / 3)
        v += [(px, y0 - 2.1, 3.3), (px, y0 - 1.1, 2.92 - sag * 0.6), (px, y0 + 0.12, 2.6 - sag * 0.4), (px, y0 + 0.14, 2.6 - (0.3 if i % 2 else 0.2))]
        if i:
            for k in range(3):
                a, b = (i - 1) * 4 + k, i * 4 + k
                f.append((a, b, b + 1, a + 1))
    roof = new('roof', v, f, cloth, smooth=True)
    m = roof.modifiers.new('t', 'SOLIDIFY')
    m.thickness = 0.02
    R.active(roof)
    bpy.ops.object.modifier_apply(modifier='t')
    # The coordinates of the stripes start at the stall's own middle.
    out.append(roof)
    # Shelves at the back wall.
    out.append(box((x, y0 - 2.15, 1.3), (WIDTH, 0.08, 2.6), dark))
    for z in (1.45, 2.0):
        out.append(box((x, y0 - 1.95, z), (WIDTH - 0.3, 0.36, 0.05), wood1))
    top = 1.015
    C = lambda name, c: stuff.setdefault(name, Stuff(name, c, 0.8))  # noqa: E731
    if kind == 'fish':
        ice, tin = C('ice', (0.62, 0.74, 0.82)), C('tin', (0.36, 0.42, 0.46))
        for i, u in enumerate((-1.72, -0.58, 0.58, 1.72)):
            out.append(box((x + u, y0 - 0.55, top + 0.07), (1.02, 0.82, 0.14), tin, bevel=0.015, segments=1))
            out.append(box((x + u, y0 - 0.55, top + 0.12), (0.94, 0.74, 0.08), ice))
            for k in range(6):
                c = [C('silver', (0.42, 0.52, 0.6)), C('redfish', (0.62, 0.13, 0.08)), C('bluefish', (0.08, 0.2, 0.36)), C('shell', (0.6, 0.38, 0.22))][i]
                px, py = x + u - 0.36 + 0.145 * k, y0 - 0.55 + 0.03 * (k % 2)
                b = egg((px, py, top + 0.19), 0.055, c, 1.0, 7, 5)
                b.scale = (1, 4.4, 0.9)
                out.append(b)
                t = new('tail', [(px, py + 0.2, top + 0.19), (px - 0.05, py + 0.32, top + 0.2), (px + 0.05, py + 0.32, top + 0.2)], [(0, 1, 2), (2, 1, 0)], c)
                out.append(t)
        for z, u in ((1.62, -1.2), (1.62, 0.2), (2.17, -0.6), (2.17, 1.2)):
            out += crate((x + u, y0 - 1.93, z - 0.14), (0.7, 0.3, 0.22), stuff['tray'], ice, slats=2)
    elif kind == 'greens':
        kinds = [(C('cabbage', (0.3, 0.5, 0.12)), 0.12, 1.0), (C('carrot', (0.75, 0.24, 0.03)), 0.075, 1.0), (C('tomato', (0.62, 0.05, 0.03)), 0.08, 0.9), (C('aubergine', (0.13, 0.03, 0.17)), 0.085, 1.4), (C('lemon', (0.78, 0.58, 0.05)), 0.075, 1.1)]
        for i in range(5):
            u = -1.84 + i * 0.92
            out += crate((x + u, y0 - 0.55, top - 0.02), (0.84, 0.8, 0.2), stuff['tray'], dark, slats=1)
            c, r, tall = kinds[i]
            for px in np.arange(-0.31, 0.32, r * 1.85):
                for py in np.arange(-0.28, 0.3, r * 1.85):
                    out.append(egg((x + u + px + rnd.uniform(-0.015, 0.015), y0 - 0.55 + py, top + 0.19 + rnd.uniform(0, 0.04)), r, c, 1, 7, 4, tall))
        for z in (1.6, 2.15):
            for k in range(9):
                c, r, tall = kinds[(k + int(z)) % 5]
                out.append(egg((x - 1.9 + k * 0.47, y0 - 1.93, z), r * 1.3, c, 1, 8, 5, tall))
    elif kind == 'bakery':
        crust, pale, brown = C('crust', (0.6, 0.29, 0.08)), C('loaf', (0.74, 0.46, 0.17)), C('dark-loaf', (0.3, 0.12, 0.04))
        for i in range(4):
            u = -1.72 + i * 1.15
            out.append(box((x + u, y0 - 0.55, top + 0.03), (1.0, 0.82, 0.06), stuff['tray'], bevel=0.01, segments=1))
            for k in range(8):
                px, py = x + u - 0.36 + 0.24 * (k % 4), y0 - 0.36 - 0.38 * (k // 4)
                if i % 2:
                    b = egg((px, py, top + 0.13), 0.07, [crust, brown][i // 2], 1, 8, 5)
                    b.scale = (1, 2.3, 0.95)
                else:
                    b = egg((px, py, top + 0.12), 0.115, [pale, crust][i // 2], 1, 10, 6, 0.75)
                out.append(b)
        for z in (1.58, 2.13):
            for k in range(8):
                b = egg((x - 1.85 + k * 0.53, y0 - 1.93, z), 0.1, [pale, crust, brown][k % 3], 1, 8, 5)
                b.scale = (1.9, 1, 1)
                out.append(b)
    else:
        leaf = C('leaf', (0.07, 0.26, 0.06))
        petals = [C('rose', (0.72, 0.06, 0.12)), C('sun', (0.85, 0.52, 0.03)), C('white', (0.82, 0.8, 0.74)), C('violet', (0.3, 0.1, 0.55)), C('pink', (0.8, 0.25, 0.42))]
        pot = C('pot', (0.42, 0.17, 0.08))
        for i in range(7):
            u = -1.95 + i * 0.65
            out.append(lathe([(0, top), (0.13, top), (0.18, top + 0.24), (0.15, top + 0.22), (0, top + 0.22)], 10, [pot, steel][i % 2], at=(x + u, y0 - 0.5, 0)))
            out.append(egg((x + u, y0 - 0.5, top + 0.3), 0.21, leaf, 1, 8, 5, 0.7))
            for k in range(9):
                a, r = k * 2.4, 0.06 + 0.02 * k
                out.append(egg((x + u + math.cos(a) * r, y0 - 0.5 + math.sin(a) * r, top + 0.5 - r * 0.45), 0.062, petals[i % 5], 1, 7, 4, 0.75))
        for z in (1.62, 2.17):
            for k in range(8):
                px = x - 1.85 + k * 0.53
                out += [egg((px, y0 - 1.93, z), 0.16, leaf, 1, 7, 4, 0.7), egg((px, y0 - 1.86, z + 0.1), 0.1, petals[(k * 2 + int(z)) % 5], 1, 7, 4, 0.7)]
    return out


def lantern(at, r, stuff, tall=1.15):
    x, y, z = at
    p = [(0.35 * r, -r * tall), (0.8 * r, -r * tall * 0.72), (r, -r * tall * 0.25), (r, r * tall * 0.25), (0.8 * r, r * tall * 0.72), (0.35 * r, r * tall)]
    return [lathe(p, 14, stuff['lantern'], at=at), lathe([(0, -r * tall - 0.03), (0.38 * r, -r * tall - 0.03), (0.38 * r, -r * tall + 0.02)], 10, stuff['dark'], at=at), lathe([(0.38 * r, r * tall - 0.02), (0.38 * r, r * tall + 0.03), (0, r * tall + 0.03)], 10, stuff['dark'], at=at)]


LAMPS = [(x, -WIDE + 0.25, 3.15) for x in (-10.6, -5.4, 0, 5.4, 10.6)]


def far(stuff):
    """The stalls, the wall of the hall behind them."""
    out = []
    for k in STALLS:
        out += stall(k, stuff)
    # Between the stalls: closed crates and an iron pillar.
    for x in (-5.375, 0, 5.375, -10.75, 10.75):
        w = 0.64
        out += crate((x, -WIDE - 0.3, 0), (w, 0.55, 0.98), stuff['crate'], stuff['dark'], slats=4)
        out += [lathe([(0.17, 0), (0.17, 0.2), (0.11, 0.3), (0.1, 3.9), (0.16, 4.1), (0.24, 4.3)], 12, stuff['iron'], at=(x, -WIDE - 0.98, 0))]
    brick = stuff['brick']
    out.append(box((0, -WIDE - 3.0, 3.6), (2 * FX + 2, 0.3, 7.2), brick))
    for x in (-10.75, -5.375, 0, 5.375, 10.75):
        out.append(box((x, -WIDE - 2.8, 3.6), (0.5, 0.16, 7.2), stuff['plaster'], bevel=0.02, segments=1))
    out.append(box((0, -WIDE - 2.78, 3.75), (2 * FX + 2, 0.2, 0.22), stuff['plaster'], bevel=0.03, segments=1))
    # The hall ends on both sides with a wall and a closed gate.
    for s in (-1, 1):
        out.append(box((s * (FX + 0.05), 0, 3.6), (0.3, 2 * FY, 7.2), stuff['brick2']))
        out.append(box((s * (FX - 0.12), 0, 3.75), (0.2, 2 * FY, 0.22), stuff['plaster']))
        for y in (-6.4, -3.2, 3.2, 6.4):
            out.append(box((s * (FX - 0.12), y, 3.6), (0.16, 0.5, 7.2), stuff['plaster'], bevel=0.02, segments=1))
        out.append(box((s * (FX - 0.12), 0, 1.7), (0.14, 4.6, 3.4), stuff['plank0']))
        for y in (-1.8, -1.2, -0.6, 0, 0.6, 1.2, 1.8):
            out.append(box((s * (FX - 0.2), y, 1.7), (0.06, 0.08, 3.4), stuff['iron']))
    for i, x in enumerate((-8.05, -2.7, 2.7, 8.05)):
        # Tall windows with the evening in them.
        out += picture(f'window{i % 2}', (x, -WIDE - 2.82, 5.35), (3.4, 2.6), 180, glow=0.9, spare=(0.05, 0.1, 0.26))
        for u in (-0.5, -0.25, 0, 0.25, 0.5):
            out.append(box((x + u * 3.4, -WIDE - 2.8, 5.35), (0.07, 0.08, 2.7), stuff['iron']))
        for z in (4.02, 5.0, 6.0, 6.68):
            out.append(box((x, -WIDE - 2.8, z), (3.5, 0.09, 0.07), stuff['iron']))
        out += picture(('sign-fish', 'sign-greens', 'sign-bakery', 'sign-flowers')[i], (x, -WIDE - 0.02 + 0.17, 2.98), (2.5, 0.62), 180, frame=stuff['dark'], glow=0.25, spare=(0.5, 0.42, 0.28))
    # Lanterns on a line, always the same way apart.
    for a, b in zip(LAMPS, LAMPS[1:]):
        pts = [tuple(a[i] + (b[i] - a[i]) * t - (0.4 * math.sin(math.pi * t) if i == 2 else 0) + (0.42 if i == 2 else 0) for i in range(3)) for t in np.linspace(0, 1, 9)]
        out.append(extrude(pts, 0.012, stuff['dark'], 4))
    for p in LAMPS:
        out += lantern(p, 0.27, stuff)
    return out


def ring(stuff):
    """What stands round the other sides: crates, planks, sacks; and the two goals."""
    out = []
    # Near side: low, so that one looks over it.
    x, i = -LONG - 0.4, 0
    while x < LONG + 0.2:
        w = (1.25, 0.82, 1.0)[i % 3]
        if i % 3 == 1:
            for k in range(2):
                out.append(box((x + w / 2, WIDE + 0.1, 0.16 + 0.3 * k), (w - 0.03, 0.06, 0.27), stuff['plank%d' % (i % 4)], bevel=0.01, segments=1))
            out.append(box((x + w / 2, WIDE + 0.34, 0.3), (w - 0.1, 0.4, 0.6), stuff['sack'], bevel=0.12, segments=3))
        else:
            out += crate((x + w / 2, WIDE + 0.31, 0), (w - 0.04, 0.58, 0.62), stuff['crate' if i % 2 else 'tray'], stuff['dark'], slats=2)
        x, i = x + w, i + 1
    for s in (-1, 1):
        for v in (-1, 1):
            y, k = GOAL + 0.1, 0
            while y < WIDE - 0.05:
                w = min(0.95, WIDE + 0.05 - y)
                out += crate((s * (LONG + 0.33), v * (y + w / 2), 0), (0.62, w - 0.04, 0.98), stuff['crate' if (k + v) % 2 else 'tray'], stuff['dark'], slats=3)
                if k % 2 == (0 if v > 0 else 1) and w > 0.7:
                    c = stuff['load%d' % ((k + 2 * (s > 0) + (v > 0)) % 4)]
                    for q in range(9):
                        out.append(egg((s * (LONG + 0.33) + rnd.uniform(-0.2, 0.2), v * (y + w / 2) + rnd.uniform(-0.32, 0.32), 1.02), 0.12, c, 1, 8, 4))
                y, k = y + w, k + 1
        # The goal: striped poles, a bar, the frame of the net.
        gx = s * LONG
        for v in (-1, 1):
            for k in range(6):
                out.append(lathe([(0.065, k * (BAR + 0.06) / 6), (0.065, (k + 1) * (BAR + 0.06) / 6)], 10, stuff['red' if k % 2 else 'white'], at=(gx, v * (GOAL + 0.06), 0)))
            out.append(extrude([(gx, v * (GOAL + 0.06), BAR), (gx + s * 0.5, v * (GOAL + 0.06), BAR - 0.02), (gx + s * DEEP, v * (GOAL + 0.06), 0.02)], 0.025, stuff['iron'], 6))
        for k in range(10):
            a, b = -GOAL - 0.12 + k * (2 * GOAL + 0.24) / 10, -GOAL - 0.12 + (k + 1) * (2 * GOAL + 0.24) / 10
            out.append(extrude([(gx, a, BAR + 0.03), (gx, b, BAR + 0.03)], 0.065, stuff['red' if k % 2 else 'white'], 10))
        out.append(extrude([(gx + s * DEEP, -GOAL, 0.03), (gx + s * DEEP, GOAL, 0.03)], 0.025, stuff['iron'], 6))
        # Behind the goal: barrels, a hand cart, stacks.
        for y, r in ((-1.3, 0.34), (-0.5, 0.36), (0.45, 0.34), (1.35, 0.36)):
            out.append(lathe([(0, 0), (r * 0.84, 0), (r, 0.42), (r * 0.84, 0.88), (r * 0.8, 0.84), (0, 0.84)], 16, stuff['crate'], at=(s * (LONG + 1.55), y, 0)))
            for z in (0.18, 0.68):
                q = r * (0.9 if z < 0.4 else 0.92)
                out.append(lathe([(q + 0.012, z), (q + 0.03, z + 0.06)], 16, stuff['iron'], at=(s * (LONG + 1.55), y, 0)))
        for y, h in ((-5.4, 1.9), (-4.2, 1.2), (3.6, 1.2), (4.9, 1.8), (6.0, 1.1)):
            for k in range(int(h / 0.6)):
                out += crate((s * (LONG + 1.7), y + rnd.uniform(-0.06, 0.06), k * 0.6), (1.0, 0.9, 0.57), stuff['crate' if k % 2 else 'tray'], stuff['dark'], turn=rnd.uniform(-7, 7), slats=2)
        # Pillars and a lantern over each end.
        for y in (-3.2, 3.2):
            out.append(lathe([(0.17, 0), (0.17, 0.2), (0.11, 0.3), (0.1, 5.2)], 12, stuff['iron'], at=(s * (LONG + 1.0), y, 0)))
            out += lantern((s * (LONG + 0.55), y, 3.3), 0.27, stuff)
            out.append(extrude([(s * (LONG + 1.0), y, 3.72), (s * (LONG + 0.55), y, 3.72), (s * (LONG + 0.55), y, 3.6)], 0.015, stuff['iron'], 5))
    return out


def lights(power=1.0):
    def lamp(kind, at, energy, color, size, down=False):
        l = bpy.data.lights.new('l', kind)
        l.energy, l.color = energy * power, color
        if kind == 'AREA':
            l.shape, l.size, l.size_y = 'RECTANGLE', size[0], size[1]
        else:
            l.shadow_soft_size = size
        o = bpy.data.objects.new('l', l)
        o.location = at
        bpy.context.scene.collection.objects.link(o)
    warm = (1, 0.66, 0.34)
    for x, y, z in LAMPS:
        lamp('POINT', (x, y + 0.35, z - 0.1), 210, warm, 0.28)
    for s in (-1, 1):
        for y in (-3.2, 3.2):
            lamp('POINT', (s * (LONG + 0.2), y, 3.1), 190, warm, 0.28)
    for x in (-8.05, -2.7, 2.7, 8.05):
        lamp('POINT', (x, -WIDE - 1.1, 2.3), 45, (1, 0.78, 0.5), 0.2)
    # Lamps of the hall over the yard, and the evening from above.
    for x in (-7, 0, 7):
        lamp('AREA', (x, 0.5, 7.5), 400, (1, 0.86, 0.68), (3.4, 3.4))
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.2, 0.3, 0.62, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.55


def materials():
    tone = lambda n, l, d, a='x', g=5: wood(n, l, d, g, a)  # noqa: E731
    s = dict(
        wood=tone('wood', (0.42, 0.22, 0.09), (0.2, 0.09, 0.035)), dark=Stuff('dark', (0.1, 0.055, 0.035), 0.9),
        crate=tone('crate', (0.4, 0.21, 0.085), (0.2, 0.09, 0.035)), tray=tone('tray', (0.54, 0.34, 0.15), (0.3, 0.16, 0.06)),
        steel=metal('steel', (0.4, 0.44, 0.48)), iron=metal('iron', (0.07, 0.12, 0.12)), sack=Stuff('sack', (0.42, 0.31, 0.18), 0.95),
        red=Stuff('red', (0.62, 0.045, 0.035), 0.8), white=Stuff('white2', (0.8, 0.78, 0.72), 0.8), plaster=Stuff('plaster', (0.36, 0.27, 0.2), 0.9),
        lantern=Stuff('lantern', (1, 0.5, 0.17), 0.9, glow=1.25))
    for i, c in enumerate(((0.06, 0.22, 0.36), (0.45, 0.3, 0.06), (0.1, 0.27, 0.1), (0.42, 0.09, 0.07))):
        s['plank%d' % i] = tone('plank%d' % i, tuple(v * 1.2 for v in c), tuple(v * 0.6 for v in c))
    for i, c in enumerate(((0.62, 0.06, 0.03), (0.32, 0.5, 0.1), (0.8, 0.5, 0.05), (0.7, 0.26, 0.04))):
        s['load%d' % i] = Stuff('load%d' % i, c, 0.8)
    s['brick'], s['brick2'] = bricks('brick', 0), bricks('brick2', 90)
    return s


def bricks(name, turn):
    b = Stuff(name, (0.3, 0.13, 0.08), 0.95)
    co, t, mp = b.node('ShaderNodeTexCoord'), b.node('ShaderNodeTexBrick'), b.node('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (math.radians(90), 0, math.radians(turn))
    b.link(co.outputs['Object'], mp.inputs['Vector'])
    b.link(mp.outputs['Vector'], t.inputs['Vector'])
    for k, v in (('Scale', 1), ('Brick Width', 0.42), ('Row Height', 0.15), ('Mortar Size', 0.012)):
        t.inputs[k].default_value = v
    t.inputs['Color1'].default_value, t.inputs['Color2'].default_value, t.inputs['Mortar'].default_value = (0.24, 0.1, 0.07, 1), (0.34, 0.16, 0.1, 1), (0.13, 0.1, 0.09, 1)
    return b.color(t.outputs['Color'])


def main(quick):
    R.clear()
    path = os.path.join(R.TEX, 'stones.png')
    if not os.path.exists(path):
        stones(path)
    s = materials()
    floor = picture('stones', (0, 0, 0), (2 * FX, 2 * FY), 0, lie=True)[0]
    R.active(floor)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    a, b = join(far(s), 'far'), join(ring(s), 'ring')
    lights(1.0)
    n = 48 if quick else 400
    q = 1024 if quick else 2048
    bake(floor, (q * 3 // 2, q), n, 'floor', flat=(FX, FY))
    bake(a, (q, q), n, 'far', margin=3)
    bake(b, (q, q), n, 'ring', margin=3)
    export([floor, a, b], 'yard', quality=84)
    look([floor, a, b], 'yard', [((0, 14.5, 9), (0, -0.6, 0.4)), ((-8, 13, 7.5), (-8, -1, 0.4)), ((8, 13, 7.5), (8, -1, 0.4)), ((-5, 5, 1.8), (6, -5, 1.6))], (1280, 720))


main('--quick' in sys.argv)
