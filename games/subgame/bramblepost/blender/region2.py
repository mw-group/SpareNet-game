"""Region 2 of Bramblepost, the heather moor and its slate mines: houses, mine, bridge, rocks and plants.

    Blender -b --factory-startup -P region2.py -- [name ...] [--look folder]

Fronts look to +z, as in things.py, whose small helpers (roof, window, door, bricks) are used here. Every size that one can
walk into is written beside its maker as the solids for SHAPES in ../things.ts (x turned round, as placed files are mirrored).
"""

import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, '..', '..', 'art-tool', 'blender')]
import kit  # noqa: E402

run, kit.run = kit.run, lambda *a, **k: None  # things.py makes its own list as soon as it is read; not now
import things  # noqa: E402
from things import CREAM, DARK, GOLD, PLANK, RED, WOOD, blade, cos, crown, door, pi, roof, sin  # noqa: E402

SLATE, SLATE2, PALE, DEEP = '#66718a', '#7f8aa0', '#a3abb8', '#454d63'
HEATH, HEATH2, MOSS, PEAT, RUST = '#8a4f9c', '#d08ad0', '#8f9c5a', '#54382e', '#a8583a'
LAMP = '#ffd98a'


def window(*a, **k):
    """A quiet pane: the game lays the light of the evening over it."""
    things.window(*a, lit=False, shutters=None, **k)


def courses(f, w, h, d, at=(0, 0, 0), step=0.7):
    """A wall laid of flat slates: narrow rows, every second one a finger further out."""
    x, y, z = at
    n = max(1, round(h / step))
    for i in range(n):
        k = 0.1 if i % 2 else 0.0
        f.block((x, y + h * (i + 0.5) / n, z), (w + k, h / n + 0.01, d + k), (SLATE2, '#8b95a9', '#747e94')[(i * 2 + i // 3) % 3], 0.04, vary=0.1)


# ── houses ──
def cottage(a, b, h, ridge, doors, wide):
    """Low and thick, dark roof of slate, chimneys at the ends, peat stacked at the wall."""
    def make(f, c):
        courses(f, 2 * a, h + 1, 2 * b, (0, -1, 0), 0.8)
        roof(f, a + 0.3, b + 0.45, h - 0.1, ridge, DEEP, '#535c75', PALE, 5)
        door(f, -a * 0.35, b + 0.05, doors)
        for x in ((a * 0.25, a * 0.72) if wide else (a * 0.45,)):
            window(f, x, 1.45, b + 0.05, 0.7, 0.75)
        window(f, 0, 1.45, -b - 0.05, 0.7, 0.75, 180)
        for s in (-1, 1) if wide else (1,):
            f.block((s * (a - 0.35), ridge - 0.2, 0), (0.8, 1.9, 1.0), SLATE2, 0.05)
            f.lathe((s * (a - 0.35), ridge + 0.7, 0), [(0.2, 0), (0.16, 0.45)], RUST, 7)
        # Peat for the winter, and a slate with the number of the house.
        for i in range(3):
            f.block((a + 0.35, 0.18 + 0.3 * i, -0.5), (0.55, 0.28, 2.0 - 0.4 * i), PEAT, 0.05, rough=0.04)
        f.block((-a * 0.35, 2.32, b + 0.12), (1.5, 0.2, 0.3), SLATE, 0.03)
    return make


def far_cottage(a, b, y0, ridge):
    return things.plain(a, b, y0, ridge, PALE, DEEP)


# ── the mine ──
def winder(f, c):
    """The winding tower in three steps, each a ledge to rest on; the great wheel (its own model) hangs before the top step."""
    courses(f, 8, 6.2, 7.4, (0, -1, 0), 1.0)
    f.block((0, 5.2, 0), (8.5, 0.24, 7.9), DEEP, 0.03)
    door(f, 0, 3.75, RUST, 1.8, 2.6)
    for s in (-1, 1):
        window(f, 2.6 * s, 2.3, 3.75, 0.8, 1.2)
        window(f, 4.05 * s, 2.3, 0, 0.8, 1.2, 90 * s)
    # Planked shafts, a post at every corner, braces laid over the planks.
    for y, h, a in ((5.3, 6.2, 2.9), (11.5, 5.9, 2.0)):
        n = 5
        for i in range(n):
            f.block((0, y + h * (i + 0.5) / n, 0), (2 * a + 0.08 * (i % 2), h / n + 0.01, 2 * a + 0.08 * (i % 2)), '#7d5a44' if i % 2 else '#8b674d', 0, vary=0.08)
        for sx in (-1, 1):
            for sz in (-1, 1):
                f.block((sx * a, y + h / 2, sz * a), (0.34, h + 0.1, 0.34), DARK, 0)
        lean = 57.3 * things.math.atan2(2 * a - 0.4, h - 0.4)
        long = things.math.hypot(2 * a - 0.4, h - 0.4)
        for k in range(4):
            q = k * pi / 2
            f.block(((a + 0.08) * sin(q), y + h / 2, (a + 0.08) * cos(q)), (0.26, long, 0.12), DARK, 0, (0, k * 90, lean if k % 2 else -lean))
        f.block((0, y + h, 0), (2 * a + 0.6, 0.22, 2 * a + 0.6), PLANK if a < 2.5 else DEEP, 0.03)
    # Slanting props from the ground to the first ledge of the shaft.
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.pipe([(5.6 * sx, -1, 4.9 * sz), (2.9 * sx, 11.2, 2.9 * sz)], 0.24, DARK, 5)
    for s in (-1, 1):
        f.block((0.55 * s, 14.3, 2.5), (0.26, 0.5, 1.7), DARK, 0.02)
    # The lamp for those who come home late stands at a corner, so that the top stays free.
    f.block((-1.75, 18.4, -1.75), (0.2, 1.9, 0.2), DARK, 0)
    f.lathe((-1.75, 19.3, -1.75), [(0.3, 0), (0.42, 0.55), (0.1, 0.95)], GOLD, 7, smooth=False)
    f.lathe((-1.75, 20.2, -1.75), [(0.5, 0), (0, 0.4)], DEEP, 7, smooth=False)


def wheel(f, c):
    """Its axle is the origin and lies along z."""
    f.hoop((0, 0, 0), 2.6, 0.2, RUST, (90, 0, 0), 18, 5)
    for i in range(4):
        f.block((0, 0, 0), (0.17, 5.1, 0.13), DARK, 0, (0, 0, i * 45))
    f.lathe((0, 0, -0.2), [(0.4, 0), (0.4, 0.4)], CREAM, 8, (90, 0, 0), smooth=False)


def mouth(f, c):
    """The mouth of a gallery in a hump of slate: two posts, a beam, darkness behind."""
    for i, (x, y, z, w, h, d, r) in enumerate(((-3.0, 1.6, -1.6, 3.0, 5.0, 4.4, 7), (3.0, 1.9, -1.8, 3.0, 5.6, 4.4, -9), (0, 4.5, -2.0, 5.4, 2.0, 4.0, 3), (-4.6, 0.4, 0, 2.2, 2.8, 3.0, 14), (4.7, 0.5, -0.2, 2.2, 3.0, 3.0, -16), (0.6, 5.7, -2.6, 3.2, 1.4, 2.8, -6))):
        f.block((x, y, z), (w, h, d), SLATE if i % 2 else SLATE2, 0.18, (4 * sin(i), 10 * cos(i * 2), r), MOSS if i in (2, 5) else PALE, 0.86, rough=0.14)
    f.block((0, 1.6, -0.9), (3.1, 4.2, 0.2), '#1d1a26', 0)
    for s in (-1, 1):
        f.block((1.45 * s, 1.4, 0.55), (0.34, 3.9, 0.36), WOOD, 0.03, (0, 0, 3 * s))
    f.block((0, 3.3, 0.6), (3.9, 0.42, 0.46), WOOD, 0.03, (0, 0, 1.5))
    f.block((0, 3.95, 0.75), (1.5, 0.75, 0.1), CREAM, 0.02, (0, 0, -2))
    f.lathe((0, 3.95, 0.82), [(0.2, -0.03), (0.2, 0.03)], RED, 8, (90, 0, 0), smooth=False)
    f.lathe((1.45, 2.35, 0.85), [(0.1, 0), (0.17, 0.12), (0.15, 0.4), (0, 0.55)], DEEP, 6, smooth=False)
    for x in (-0.45, 0.45):
        f.block((x, 0.1, 1.2), (0.09, 0.12, 4.2), RUST, 0)


def rail(f, c):
    """Six metres along z, to be set end to end."""
    for i in range(6):
        f.block((0, 0.02, -2.5 + i), (1.5, 0.16, 0.26), WOOD, 0, (0, 5 * sin(i * 2), 0))
    for x in (-0.45, 0.45):
        f.block((x, 0.15, 0), (0.09, 0.12, 6.0), RUST, 0)


def tub(full):
    def make(f, c):
        f.block((0, 0.85, 0), (1.05, 0.8, 1.6), RUST, 0.03, taper=1.22, color2='#7d4030')
        f.block((0, 1.22, 0), (1.36, 0.1, 2.02), DARK, 0.02)
        f.block((0, 0.42, 0), (0.8, 0.12, 1.5), DARK, 0)
        for s in (-1, 1):
            for z in (-0.5, 0.5):
                f.lathe((0.45 * s, 0.36, z), [(0.24, -0.05), (0.24, 0.05)], DEEP, 8, (0, 0, 90), smooth=False)
        if full:
            for i, (x, z) in enumerate(((-0.25, -0.5), (0.3, -0.2), (-0.2, 0.25), (0.25, 0.6))):
                f.block((x, 1.33 + 0.05 * (i % 2), z), (0.7, 0.3, 0.62), SLATE if i % 2 else PALE, 0.05, (14 * sin(i * 2), i * 40, 16 * cos(i)), rough=0.06)
        else:
            f.block((0, 1.28, 0), (1.1, 0.02, 1.76), '#2d2027', 0)
    return make


def crane(f, c):
    """A slate yard's hoist with a slab on its rope."""
    f.block((0, 0.1, 0), (2.0, 0.5, 2.0), SLATE2, 0.06)
    f.block((0, 2.4, 0), (0.34, 5.0, 0.34), DARK, 0.03)
    f.pipe([(0, 1.6, 0), (0, 4.9, 3.1)], 0.13, WOOD, 5)
    f.pipe([(0, 4.8, 0), (0, 4.95, 3.1)], 0.05, DARK, 4)
    f.pipe([(0, 4.9, 3.1), (0, 2.3, 3.1)], 0.035, DARK, 4)
    f.block((0, 1.95, 3.1), (1.5, 0.75, 0.2), PALE, 0.03, (0, 24, 4))
    f.lathe((0.17, 1.4, 0), [(0.34, 0), (0.34, 0.12)], RUST, 8, (0, 0, -90), smooth=False)


def saw(f, c):
    """A splitting bench: slates standing in a row like letters in a box."""
    f.block((0, 0.62, 0), (2.8, 0.18, 1.1), PLANK, 0.02)
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.block((1.2 * sx, 0.2, 0.4 * sz), (0.16, 0.9, 0.16), WOOD, 0)
    for i in range(8):
        f.block((-1.1 + 0.2 * i, 1.0, 0), (0.07, 0.62, 0.86 - 0.05 * (i % 3)), (SLATE2, PALE, SLATE)[i % 3], 0, (0, 0, -9 - i % 3))
    f.block((0.95, 0.82, 0.1), (0.5, 0.2, 0.7), SLATE, 0.03)


# ── on the way ──
def arch(f, c):
    """A bridge of stone, 12 m along z, its back at 1.9 m; the water goes through below."""
    top = lambda z: 1.9 - (z / 6) ** 2  # noqa: E731
    over = [(-6 + 1.5 * i, top(-6 + 1.5 * i)) for i in range(9)]
    under = [(3.6 * cos(pi * i / 8), -1.3 + 2.6 * sin(pi * i / 8)) for i in range(9)]
    f.plate((0, 0, 0), [(-6, -1.3)] + over + [(6, -1.3)] + under, 2.5, SLATE2, 0, (0, -90, 0), SLATE)
    for i in range(12):
        z = -5.5 + i
        lean = 57.3 * z / 18
        f.block((0, top(z), z), (2.1, 0.16, 0.88), (PALE, '#8b95a9', SLATE2)[i % 3], 0, (lean, 0, 0), vary=0.1)
        for s in (-1, 1):
            f.block((1.42 * s, top(z) + 0.1, z), (0.36, 1.05, 1.0), ('#8b95a9', SLATE2)[(i + (s > 0)) % 2], 0, (lean, 0, 0), PALE, vary=0.1)


def gatepost(f, c):
    """Two slates with a third on them: the old miners' way mark, tall enough to climb and to see."""
    for s in (-1, 1):
        f.block((1.5 * s, 1.7, 0), (0.7, 5.4, 1.3), SLATE if s > 0 else SLATE2, 0.12, (0, 6 * s, -2 * s), PALE, 0.85, rough=0.08)
    f.block((0, 4.65, 0), (4.6, 0.6, 1.5), SLATE2, 0.12, (0, 0, 2), PALE, rough=0.08)
    f.plate((1.5, 2.4, 0.68), [(-0.17, 0), (0.17, 0), (0.17, 0.24), (0, 0.42), (-0.17, 0.24)], 0.05, CREAM, 0)


def slab(w, h, n, seed):
    """Slate stands in leaves, one behind the other: a rock with a flat, climbable face."""
    def make(f, c):
        for i in range(n):
            k = 1 - 0.2 * abs(i - n / 2 + 0.5)
            hi = h * (0.62 + 0.38 * abs(sin(seed + i * 1.9))) if i != n // 2 else h
            f.block((0.16 * w * sin(seed * 3 + i * 2), hi / 2 - 0.5, (i - (n - 1) / 2) * 0.62), (w * k, hi + 1, 0.72), (SLATE, SLATE2, DEEP)[(i + seed) % 3], 0.1, (-5, 4 * sin(i), 5 * sin(seed + i)), '#8590a3' if i % 2 else '#76805f', 0.8, rough=0.12)
    return make


def heap(f, c):
    """What was no good for roofs: a long hill of broken slate."""
    f.lathe((0, 0, 0), [(4.6, -0.6), (3.0, 1.2), (0.9, 2.7), (0, 2.8)], SLATE, 9, smooth=False, color2=PALE, squash=0.8)
    for i in range(1, 12):
        a, r = i * 2.4, 1.4 + 0.26 * i
        f.block((r * sin(a), 2.75 - 0.55 * r, 0.8 * r * cos(a)), (0.95, 0.16, 0.6), (SLATE2, PALE, DEEP)[i % 3], 0, (24 * cos(a), i * 47, -24 * sin(a)))


def peat(f, c):
    """Turves set up to dry, as a little house."""
    for y, n, r in ((0.2, 7, 0.62), (0.56, 6, 0.46), (0.9, 4, 0.26)):
        for i in range(n):
            a = 2 * pi * i / n + y
            f.block((r * sin(a), y, r * cos(a)), (0.5, 0.34, 0.24), PEAT if i % 2 else '#6b4a3a', 0, (-14, a * 180 / pi, 0))
    f.block((0, 1.08, 0), (0.5, 0.2, 0.4), PEAT, 0, (4, 20, 0))


def lamp(f, c):
    """Stands along the miners' way; lit when the heart near it is healed."""
    f.block((0, 0.05, 0), (0.8, 0.5, 0.8), SLATE, 0.06)
    f.pipe([(0, 0, 0), (0, 2.5, 0), (0, 2.75, 0.35)], 0.07, DARK, 5)
    f.lathe((0, 2.3, 0.4), [(0.16, -0.08), (0.2, 0.0), (0.2, 0.05)], DARK, 6, smooth=False)
    f.lathe((0, 2.72, 0.4), [(0.22, 0), (0, 0.22)], DEEP, 6, smooth=False)


def flame(f, c):
    """The light in that lamp, a model of its own."""
    f.lathe((0, 2.34, 0.4), [(0.12, 0), (0.17, 0.18), (0.13, 0.38)], LAMP, 6, shine=True)


# ── plants ──
def heather(n, r, h):
    """A low green cushion full of upright flower spikes."""
    def make(f, c):
        f.lathe((0, 0, 0), [(r, -0.08), (r * 0.7, h * 0.2), (0, h * 0.34)], '#56703f', 6, smooth=False, color2='#6a5a78')
        for i in range(n):
            a, d = i * 2.4, r * 0.86 * ((i + 0.5) / n) ** 0.5
            blade(f, d * sin(a), d * cos(a), h * (0.86 + 0.2 * sin(i * 3)), 0.07 + 0.11 * r, 26 * d / r, a, (HEATH2, '#b866bd', '#efb4e2')[i % 3], '#5d6b45')
    return make


def cotton(f, c):
    """Cotton grass: says from afar that the ground is wet."""
    for i in range(6):
        a, d = i * 2.4, 0.08 + 0.05 * i
        x, z, h = d * sin(a), d * cos(a), 0.55 + 0.1 * ((i * 5) % 3)
        blade(f, x, z, h, 0.025, 6, a, '#7d8f4c', '#b7bf74')
        f.lathe((x + 0.1 * h * sin(a), h, z + 0.1 * h * cos(a)), [(0, -0.08), (0.085, 0.02), (0, 0.12)], '#fbf7ee', 4, smooth=False)


def gorse(f, c):
    crown(c, [(0, 0.5, 0, 0.72), (0.6, 0.4, 0.1, 0.5), (-0.5, 0.42, -0.2, 0.52)], '#3f5f38', '#6d8a3c')
    for i in range(16):
        a, y = i * 2.4, 0.3 + 0.8 * ((i * 7) % 16) / 16
        d = 0.78 * (1 - ((y - 0.45) / 0.85) ** 2) ** 0.5
        f.lathe((1.12 * d * sin(a), y, 0.9 * d * cos(a)), [(0.11, 0), (0, 0.13)], '#f6cf3c', 4, (50 * cos(a), 0, -50 * sin(a)), smooth=False)


def bent(f, c):
    """A birch the west wind has bent."""
    p = [(0, -0.4, 0), (0.15, 1.2, 0), (0.7, 2.5, 0.05), (1.6, 3.3, 0.1)]
    for i in range(3):
        c.rod(p[i], p[i + 1], 0.2 - 0.04 * i, 0.16 - 0.04 * i, '#ece6d6', 'a', 0.06)
    c.egg((0.12, 0.9, 0.15), (0.09, 0.05, 0.08), '#4a4542', 'a', 0.01)
    c.egg((0.42, 1.9, 0.13), (0.09, 0.05, 0.08), '#4a4542', 'a', 0.01)
    crown(c, [(1.5, 3.7, 0.1, 0.85), (2.4, 3.6, 0.1, 0.8), (3.1, 3.35, 0, 0.55), (1.9, 4.2, -0.1, 0.62)], '#9a8f3c', '#e8c65a')


def far_bent(f, c):
    f.pipe([(0, -0.4, 0), (0.3, 1.8, 0), (1.3, 3.1, 0)], [0.2, 0.16, 0.12], '#ece6d6', 3)
    f.lathe((1.3, 0, 0), [(0.7, 2.7), (1.3, 3.5), (0, 4.8)], '#e0bd55', 5, (0, 0, -16), '#9a8f3c', smooth=False)


def far_slab(f, c):
    f.block((0, 1.9, 0), (2.6, 5.8, 2.0), SLATE, 0, (-5, 0, 4), PALE, 0.72)


def far_winder(f, c):
    """The landmark as one sees it from the next region: three steps, props, the wheel."""
    f.block((0, 2.1, 0), (8.3, 6.4, 7.7), SLATE2, 0)
    f.block((0, 8.4, 0), (5.9, 6.3, 5.9), '#84614a', 0)
    f.block((0, 14.5, 0), (4.1, 6.1, 4.1), '#84614a', 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.pipe([(5.6 * sx, -1, 4.9 * sz), (2.9 * sx, 11.2, 2.9 * sz)], 0.3, DARK, 3)
    f.hoop((0, 14.3, 3.1), 2.6, 0.24, RUST, (90, 0, 0), 9, 3)
    f.block((-1.75, 18.9, -1.75), (0.6, 2.6, 0.6), DEEP, 0)


# ── the pump house, a ruin on the measures of the first land ──
def ruin(w, h, d=1.0, teeth=2):
    def make(f, c):
        courses(f, w, h + 0.4, d, (0, -1, 0), 0.72)
        for i in range(teeth):
            f.block((-w / 2 + w * (i + 0.5) / teeth, h - 0.3 - 0.2 * (i % 2), 0), (w / teeth - 0.1, 0.6, d), ('#8b95a9', SLATE)[i % 2], 0.05, rough=0.05)
    return make


def pier(f, c):
    """A square pillar of stacked slates."""
    for i in range(8):
        k = 0.12 * (i % 2)
        f.block((0, -0.65 + 0.68 * i, 0), (1.0 + k, 0.67, 1.0 + k), (SLATE2, '#747e94', '#8b95a9')[i % 3], 0, (0, 5 * sin(i * 2), 0), vary=0.1)
    f.block((0, 4.2, 0), (1.35, 0.4, 1.35), PALE, 0.04)


def trough(f, c):
    """Six metres of water channel along z; the water itself is drawn by the game at 0.55 m."""
    f.block((0, 0.05, 0), (2.4, 0.5, 6.0), SLATE, 0)
    for s in (-1, 1):
        for i in range(4):
            f.block((1.05 * s, 0.5, -2.25 + 1.5 * i), (0.36, 0.9, 1.48), ('#8b95a9', SLATE2)[(i + (s > 0)) % 2], 0.03, vary=0.1)


def sluice(f, c):
    """The frame of a sluice across that channel, with the golden wheel that lifts its board."""
    for s in (-1, 1):
        f.block((1.1 * s, 1.4, 0), (0.36, 3.2, 0.5), DARK, 0.03)
    f.block((0, 3.0, 0), (3.0, 0.36, 0.56), DARK, 0.03)
    f.block((1.55, 1.1, 0.35), (0.5, 2.2, 0.3), SLATE2, 0.04)


def sluice_wheel(f, c):
    """Turns round z in the middle of its hub; stands at (1.55, 1.55, 0.6) of the frame in this file, so at -1.55 in the game."""
    f.hoop((0, 0, 0), 0.42, 0.06, GOLD, (90, 0, 0), 12, 5)
    for i in range(3):
        f.block((0, 0, 0), (0.07, 0.8, 0.06), GOLD, 0, (0, 0, i * 60))
    f.lathe((0, 0, -0.14), [(0.1, 0), (0.1, 0.24)], '#c98f2e', 7, (90, 0, 0), smooth=False)


def board(f, c):
    """The board in the frame, foot at 0.2; the game lifts it by 1.4 m."""
    for i in range(3):
        f.block((-0.6 + 0.6 * i, 0.9, 0), (0.58, 1.5, 0.16), PLANK if i % 2 else WOOD, 0.02)
    f.block((0, 0.55, 0.1), (1.8, 0.14, 0.06), DARK, 0)
    f.block((0, 1.3, 0.1), (1.8, 0.14, 0.06), DARK, 0)
    f.pipe([(0, 1.6, 0), (0, 2.9, 0)], 0.06, DARK, 5)


def pump(f, c):
    """The engine that kept the mine dry: a plinth, a round boiler, a stout post for the beam (a model of its own)."""
    f.block((0, 0.2, 0), (3.4, 1.4, 5.4), SLATE, 0.06)
    f.lathe((0, 0.9, 1.5), [(1.05, 0), (1.1, 0.2), (1.1, 1.5), (0.85, 1.9), (0, 2.1)], RUST, 12, color2='#7d4030')
    f.hoop((0, 1.5, 1.5), 1.11, 0.06, DARK, (0, 0, 0), 12, 4)
    f.hoop((0, 2.2, 1.5), 1.11, 0.06, DARK, (0, 0, 0), 12, 4)
    for s in (-1, 1):
        f.pipe([(0.75 * s, 0.8, -0.1), (0.32 * s, 4.3, -0.1)], 0.16, DARK, 5)
    f.pipe([(-0.5, 4.3, -0.1), (0.5, 4.3, -0.1)], 0.14, CREAM, 6)
    f.lathe((0, 0.9, -1.9), [(0.6, 0), (0.6, 0.25), (0.42, 0.3), (0.42, 1.2), (0.52, 1.3)], '#7d8a92', 10, smooth=False)
    f.pipe([(0, 1.6, 2.5), (0, 2.0, 2.9), (0, 0.4, 3.0)], 0.2, RUST, 6)


def beam(f, c):
    """Rocks on its axle, which is the origin: (0, 4.3, -0.1) of the engine."""
    f.plate((0, 0, 0), [(-2.0, -0.12), (0, -0.34), (1.8, -0.12), (1.8, 0.14), (0, 0.36), (-2.0, 0.14)], 0.3, DARK, 0.03, (0, -90, 0))
    f.pipe([(0, -0.1, -1.8), (0, -2.3, -1.8)], 0.07, '#a3abb8', 5)
    f.pipe([(0, -0.1, 1.6), (0, -1.5, 1.6)], 0.07, '#a3abb8', 5)


SOFT = dict(soft=True)
if __name__ == "__main__":
    run({
        'm2-house-a': (cottage(3.6, 2.6, 2.5, 5.0, '#8a4f9c', False), 0, 10), 'm2-house-b': (cottage(5.0, 2.7, 2.5, 5.2, '#4f8f82', True), 0, 12),
        'm2-winder': (winder, 0, 25), 'm2-wheel': (wheel, 0, 6.5), 'm2-mouth': (mouth, 0, 13), 'm2-rail': (rail, 0, 7), 'm2-tub': (tub(False), 0, 2.8), 'm2-tub-full': (tub(True), 0, 2.8),
        'm2-crane': (crane, 0, 7.5), 'm2-saw': (saw, 0, 3.6), 'm2-arch': (arch, 0, 14), 'm2-gatepost': (gatepost, 0, 7),
        'm2-slab-a': (slab(2.6, 4.2, 4, 1), 0, 6), 'm2-slab-b': (slab(1.7, 2.2, 3, 2), 0, 4), 'm2-slab-c': (slab(4.6, 6.6, 6, 4), 0, 11), 'm2-heap': (heap, 0, 10), 'm2-peat': (peat, 0, 2.2), 'm2-lamp': (lamp, 0, 3.8), 'm2-flame': (flame, 0, 3.8),
        'm2-heather-a': (heather(18, 0.62, 0.62), 0, 1.8), 'm2-heather-b': (heather(8, 0.36, 0.45), 0, 1.2), 'm2-cotton': (cotton, 0, 1.4), 'm2-gorse': (gorse, 90, 2.6, SOFT), 'm2-bent': (bent, 210, 7, SOFT),
        'm2-wall-long': (ruin(6, 3.4, 1, 5), 0, 7), 'm2-wall-low': (ruin(5, 1.5, 1, 4), 0, 6), 'm2-wall-end': (ruin(3.2, 4.6, 1, 2), 0, 6.5), 'm2-pier': (pier, 0, 6),
        'm2-trough': (trough, 0, 7), 'm2-sluice': (sluice, 0, 5), 'm2-sluice-wheel': (sluice_wheel, 0, 1.4), 'm2-board': (board, 0, 4), 'm2-pump': (pump, 0, 8), 'm2-beam': (beam, 0, 5.5),
        'm2-far-house-a': (far_cottage(3.6, 2.6, 2.5, 5.0), 0, 10), 'm2-far-house-b': (far_cottage(5.0, 2.7, 2.5, 5.2), 0, 12), 'm2-far-bent': (far_bent, 0, 7), 'm2-far-slab': (far_slab, 0, 7), 'm2-far-winder': (far_winder, 0, 25),
    }, os.path.join(here, '..', 'assets'), view=332)
