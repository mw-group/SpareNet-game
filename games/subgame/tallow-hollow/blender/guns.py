"""What the player holds: three guns, each with the hands that hold it.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P guns.py -- [name ...] [--look folder]

Writes assets/hold-<name>.glb (with hands) and assets/gun-<name>.glb (lying about). The muzzle points are in models.ts.
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sculpt as S  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import Clay, bake, picture, save  # noqa: E402

WOOD, WOOD2 = '#8a4f2b', '#54301c'
BRASS, BRASS2 = '#d3a048', '#8f6428'
STEEL, STEEL2, IRON = '#8490a0', '#565f6d', '#3c414d'
SKIN, SKIN2 = '#d3a07c', '#a8704f'
COAT, COAT2, CUFF = '#41526a', '#2a3547', '#d8c8a4'
F = (90, 0, 0)  # what stands along y lies along the barrel, its top to the front


def sleeve(c, wrist, to):
    a = [wrist[i] + (to[i] - wrist[i]) * 0.2 for i in range(3)]
    b = [wrist[i] + (to[i] - wrist[i]) * 0.34 for i in range(3)]
    c.rod(a, b, 0.047, 0.05, CUFF, 'hand', 0.004)
    c.rod(b, to, 0.056, 0.078, COAT, 'hand', 0.006, COAT2)
    m = [b[i] + (to[i] - b[i]) * 0.1 for i in range(3)]
    c.egg(m, (0.064, 0.05, 0.05), COAT, 'hand', 0.03)


def right(c, y=0.0, z=0.0, finger=True):
    """The right hand round an upright grip whose middle is at x 0, y -0.09, z -0.03."""
    P = lambda a, b, d: (a, b + y, d + z)  # noqa: E731
    c.egg(P(0.026, -0.085, -0.062), (0.034, 0.056, 0.036), SKIN, 'hand', 0.02)
    c.rod(P(0.02, -0.045, -0.085), P(0.034, -0.12, -0.075), 0.026, 0.026, SKIN, 'hand', 0.03)
    for i in range(1 if finger else 0, 4):
        h, back = -0.04 - i * 0.025, -0.006 * i
        c.rod(P(0.046, h, -0.045 + back), P(0.05, h, 0.012 + back), 0.0145, 0.0135, SKIN, 'hand', 0.008)
        c.rod(P(0.05, h, 0.012 + back), P(0.018, h - 0.002, 0.036 + back), 0.0135, 0.0125, SKIN, 'hand', 0.006)
        c.rod(P(0.018, h - 0.002, 0.036 + back), P(-0.028, h - 0.004, 0.022 + back), 0.0125, 0.011, SKIN, 'hand', 0.005, SKIN2)
    if finger:
        c.rod(P(0.044, -0.03, -0.04), P(0.046, -0.014, 0.03), 0.0145, 0.013, SKIN, 'hand', 0.01)
        c.rod(P(0.046, -0.014, 0.03), P(0.02, -0.018, 0.072), 0.0128, 0.011, SKIN, 'hand', 0.006, SKIN2)
    c.rod(P(0.004, -0.045, -0.092), P(-0.034, -0.03, -0.05), 0.019, 0.016, SKIN, 'hand', 0.016)
    c.rod(P(-0.034, -0.03, -0.05), P(-0.046, -0.026, 0.004), 0.0155, 0.0125, SKIN, 'hand', 0.006, SKIN2)
    wrist = P(0.034, -0.12, -0.12)
    c.rod(P(0.03, -0.095, -0.085), wrist, 0.032, 0.03, SKIN, 'hand', 0.03)
    sleeve(c, wrist, P(0.1, -0.36, -0.7))


def left(c, y=0.0, z=0.36, wide=0.045):
    """The left hand under the front part, fingers up its right side."""
    P = lambda a, b, d: (a, b + y, d + z)  # noqa: E731
    c.egg(P(-0.008, -0.038, -0.005), (0.05, 0.022, 0.05), SKIN, 'hand', 0.02)
    for i in range(4):
        d = 0.042 - i * 0.027
        c.rod(P(0.01, -0.038, d), P(wide, -0.026, d + 0.004), 0.014, 0.0135, SKIN, 'hand', 0.01)
        c.rod(P(wide, -0.026, d + 0.004), P(wide + 0.006, 0.014, d + 0.006), 0.013, 0.0108, SKIN, 'hand', 0.006, SKIN2)
    c.rod(P(-0.035, -0.036, -0.035), P(-wide - 0.008, -0.01, 0.0), 0.0185, 0.0155, SKIN, 'hand', 0.014)
    c.rod(P(-wide - 0.008, -0.01, 0.0), P(-wide - 0.004, 0.016, 0.034), 0.015, 0.0118, SKIN, 'hand', 0.006, SKIN2)
    wrist = P(-0.05, -0.075, -0.09)
    c.rod(P(-0.02, -0.042, -0.03), wrist, 0.03, 0.03, SKIN, 'hand', 0.03)
    sleeve(c, wrist, P(-0.23, -0.46, -1.0))


def guard(f, y, z, r=0.036, color=BRASS):
    f.pipe([(0, y + 0.012, z + r + 0.012), (0, y - r * 0.55, z + r * 0.9), (0, y - r, z), (0, y - r * 0.7, z - r * 0.8), (0, y + 0.006, z - r)], 0.0048, color, 6)
    f.pipe([(0, y + 0.01, z + 0.004), (0, y - 0.012, z), (0, y - 0.024, z + 0.009)], [0.005, 0.0045, 0.003], STEEL2, 6)


def pistol(f):
    """A revolver of the night watch: brass frame, blue steel, walnut grip."""
    grip = [(0.036, 0.0), (0.03, -0.035), (0.034, -0.08), (0.05, -0.135), (0.044, -0.158), (-0.012, -0.158), (-0.024, -0.13), (-0.026, -0.07), (-0.03, -0.02), (-0.022, 0.012)]
    f.plate((0, 0.0, -0.022), [(-x, y) for x, y in grip], 0.036, WOOD, 0.011, (0, 90, 0), WOOD2)
    f.block((0, -0.155, -0.064), (0.038, 0.012, 0.058), BRASS, 0.005, (8, 0, 0))
    f.lathe((0.0195, -0.06, -0.022), [(0.0085, 0), (0.0085, 0.003), (0.004, 0.005), (0, 0.005)], BRASS, 8, (0, 0, -90))
    f.lathe((-0.0195, -0.06, -0.022), [(0.0085, 0), (0.0085, 0.003), (0.004, 0.005), (0, 0.005)], BRASS, 8, (0, 0, 90))
    # Frame, open where the cylinder sits.
    f.plate((0, 0, 0), [(-x, y) for x, y in [(-0.052, 0.012), (-0.05, 0.066), (-0.02, 0.088), (0.0, 0.09), (0.0, 0.026), (0.108, 0.026), (0.112, 0.092), (0.14, 0.09), (0.146, 0.02), (0.125, 0.0), (-0.02, -0.008)]], 0.034, BRASS, 0.005, (0, 90, 0), BRASS2)
    f.block((0, 0.093, 0.052), (0.026, 0.012, 0.13), BRASS, 0.004)
    f.lathe((0, 0.06, 0.004), [(0.018, 0), (0.0335, 0.003), (0.0345, 0.008), (0.0345, 0.09), (0.032, 0.097), (0.016, 0.099)], STEEL2, 18, F)
    for i in range(6):
        a = i / 6 * 2 * math.pi
        f.lathe((math.sin(a) * 0.0225, 0.06 + math.cos(a) * 0.0225, 0.0), [(0.0085, 0), (0.0085, 0.005), (0, 0.005)], BRASS, 8, F)
        b = a + math.pi / 6
        f.block((math.sin(b) * 0.034, 0.06 + math.cos(b) * 0.034, 0.075), (0.011, 0.004, 0.05), IRON, 0.0015, (0, 0, -math.degrees(b)))
    # Barrel, eight-sided at the root, with a rib and a ring at the mouth.
    f.lathe((0, 0.062, 0.138), [(0.026, 0), (0.026, 0.085), (0.0215, 0.095), (0.0195, 0.24), (0.026, 0.245), (0.027, 0.268), (0.024, 0.274), (0.0135, 0.274), (0.0125, 0.24)], STEEL, 8, F, STEEL2, smooth=False)
    f.lathe((0, 0.062, 0.4), [(0.0135, 0), (0, 0.001)], '#0c0c12', 8, F)
    f.block((0, 0.087, 0.25), (0.009, 0.01, 0.23), STEEL2, 0.002)
    f.lathe((0, 0.034, 0.142), [(0.0095, 0), (0.0095, 0.16), (0.013, 0.165), (0.013, 0.18), (0, 0.186)], BRASS, 8, F)
    f.block((0, 0.102, 0.39), (0.006, 0.02, 0.018), '#ffe2a0', 0.002, shine=True)
    f.block((0.0095, 0.104, -0.012), (0.008, 0.014, 0.01), IRON, 0.002)
    f.block((-0.0095, 0.104, -0.012), (0.008, 0.014, 0.01), IRON, 0.002)
    # Hammer.
    f.plate((0, 0.072, -0.052), [(-x, y) for x, y in [(0.012, -0.03), (0.018, 0.01), (0.01, 0.024), (-0.018, 0.04), (-0.026, 0.034), (-0.008, 0.014), (-0.01, -0.03)]], 0.012, STEEL, 0.003, (0, 90, 0))
    guard(f, -0.006, 0.05)


def coach(f):
    """The coachman's gun: two barrels, two cocks, a short stock."""
    stock = [(-0.29, -0.062), (-0.3, -0.175), (-0.285, -0.185), (-0.14, -0.108), (-0.06, -0.062), (-0.01, -0.03), (0.03, -0.022), (0.03, 0.046), (-0.03, 0.05), (-0.08, 0.026), (-0.14, -0.008)]
    f.plate((0, 0, 0), [(-x, y) for x, y in stock], 0.05, WOOD, 0.016, (0, 90, 0), WOOD2)
    f.plate((0, 0, 0), [(-x, y) for x, y in [(-0.288, -0.06), (-0.302, -0.06), (-0.314, -0.178), (-0.292, -0.19)]], 0.054, BRASS2, 0.004, (0, 90, 0))
    # Lock plates and frame.
    f.plate((0, 0, 0), [(-x, y) for x, y in [(-0.06, -0.012), (-0.056, 0.05), (0.0, 0.075), (0.02, 0.105), (0.05, 0.108), (0.055, 0.045), (0.15, 0.04), (0.155, -0.004), (0.1, -0.024), (0.0, -0.03)]], 0.074, BRASS, 0.007, (0, 90, 0), BRASS2)
    for s in (-1, 1):
        f.lathe((0.036 * s, 0.022, 0.03), [(0.017, 0), (0.017, 0.004), (0.01, 0.008), (0, 0.008)], STEEL2, 10, (0, 0, -90 * s))
        f.lathe((0.036 * s, 0.01, 0.11), [(0.01, 0), (0.01, 0.004), (0.005, 0.006), (0, 0.006)], STEEL2, 8, (0, 0, -90 * s))
        f.plate((0.03 * s, 0.075, -0.004), [(-x, y) for x, y in [(0.014, -0.045), (0.02, 0.012), (0.038, 0.034), (0.03, 0.046), (0.004, 0.034), (-0.02, 0.05), (-0.03, 0.04), (-0.006, 0.014), (-0.008, -0.045)]], 0.012, STEEL, 0.003, (0, 90, 0))
        f.lathe((0.0325 * s, 0.07, 0.05), [(0.034, 0), (0.0345, 0.07), (0.029, 0.1), (0.0265, 0.6), (0.0295, 0.605), (0.0295, 0.628), (0.022, 0.63), (0.02, 0.58)], '#6f7b8b', 14, F, '#454d5a')
        f.lathe((0.0325 * s, 0.07, 0.655), [(0.022, 0), (0, 0.001)], '#0b0b10', 12, F)
    f.block((0, 0.094, 0.36), (0.012, 0.012, 0.6), STEEL2, 0.003)
    f.lathe((0, 0.106, 0.655), [(0.007, 0), (0.006, 0.006), (0, 0.009)], '#ffe2a0', 8, shine=True)
    # Wood under the barrels and three brass bands.
    f.plate((0, 0, 0), [(-x, y) for x, y in [(0.158, 0.05), (0.158, -0.002), (0.2, -0.014), (0.42, -0.004), (0.46, 0.022), (0.46, 0.055)]], 0.078, WOOD, 0.014, (0, 90, 0), WOOD2)
    for z in (0.2, 0.455):
        f.block((0, 0.058, z), (0.132, 0.084, 0.018), BRASS, 0.018)
    guard(f, -0.026, 0.035)


def arc(f):
    """The arc lamp of the church tower: a coil in glass, a horn with a lens, a clock that shows how hot it is."""
    f.plate((0, -0.0, -0.02), [(-x, y) for x, y in [(0.034, 0.0), (0.03, -0.05), (0.036, -0.13), (0.03, -0.15), (-0.02, -0.15), (-0.028, -0.12), (-0.024, -0.04), (-0.03, 0.0)]], 0.04, WOOD2, 0.011, (0, 90, 0), '#301c14')
    f.block((0, -0.15, -0.026), (0.042, 0.012, 0.06), BRASS, 0.005)
    f.lathe((0, 0.065, -0.07), [(0.05, 0), (0.07, 0.004), (0.074, 0.015), (0.074, 0.11), (0.066, 0.12), (0.066, 0.135), (0.072, 0.14), (0.072, 0.15), (0.03, 0.152)], BRASS, 18, F, BRASS2)
    for z in (-0.045, -0.015, 0.015):
        f.hoop((0, 0.065, z), 0.075, 0.0045, BRASS2, F, 18, 5)
    # Coil and bars instead of a closed glass.
    f.lathe((0, 0.065, 0.08), [(0.02, 0), (0.024, 0.02), (0.024, 0.14), (0.02, 0.16)], '#d8fbff', 10, F, shine=True)
    turns = [(math.sin(a) * 0.037, 0.065 + math.cos(a) * 0.037, 0.09 + a / (2 * math.pi) * 0.028) for a in (i * math.pi / 4 for i in range(37))]
    f.pipe(turns, 0.006, '#d0793c', 4)
    for i in range(6):
        a = (i + 0.5) / 6 * 2 * math.pi
        x, y = math.sin(a) * 0.063, 0.065 + math.cos(a) * 0.063
        f.pipe([(x, y, 0.075), (x, y, 0.245)], 0.0055, STEEL, 6)
    f.lathe((0, 0.065, 0.24), [(0.03, 0), (0.07, 0.002), (0.072, 0.01), (0.062, 0.02), (0.05, 0.05), (0.052, 0.09), (0.068, 0.135), (0.092, 0.165), (0.096, 0.175), (0.09, 0.18), (0.082, 0.172)], BRASS, 20, F, BRASS2)
    f.lathe((0, 0.065, 0.405), [(0.083, 0), (0.06, 0.016), (0.03, 0.024), (0, 0.026)], '#bdf3ff', 18, F, shine=True)
    # Two cells on top with their wires.
    for s in (-1, 1):
        f.lathe((0.032 * s, 0.13, 0.0), [(0.021, 0), (0.021, 0.015), (0.019, 0.017)], BRASS, 10)
        f.lathe((0.032 * s, 0.147, 0.0), [(0.0185, 0), (0.0185, 0.05), (0.012, 0.062)], '#7fe6ff', 10, shine=True)
        f.lathe((0.032 * s, 0.206, 0.0), [(0.0185, 0), (0.0185, 0.012), (0.008, 0.018), (0, 0.018)], BRASS, 10)
        f.pipe([(0.032 * s, 0.222, 0.0), (0.035 * s, 0.245, 0.03), (0.04 * s, 0.215, 0.12), (0.034 * s, 0.13, 0.245)], 0.0055, '#7c2f2f', 6)
    # The clock looks at the one who holds it.
    f.lathe((0, 0.065, -0.069), [(0.052, 0), (0.054, 0.01), (0.048, 0.014)], STEEL2, 18, (-90, 0, 0))
    f.lathe((0, 0.065, -0.0838), [(0.046, 0), (0, 0.0005)], '#e8f4ee', 18, (-90, 0, 0), shine=True)
    f.block((0.008, 0.074, -0.086), (0.005, 0.044, 0.002), '#b8322c', 0, (0, 0, -28), shine=True)
    for i in range(7):
        a = math.radians(-120 + i * 40)
        f.block((math.sin(a) * 0.036, 0.065 + math.cos(a) * 0.036, -0.0855), (0.004, 0.011, 0.002), '#2b2030', 0, (0, 0, -math.degrees(a)), shine=True)
    guard(f, -0.006, 0.045)
    f.pipe([(-0.05, 0.02, 0.03), (-0.058, -0.03, 0.07), (-0.02, -0.055, 0.12), (0, -0.01, 0.2)], 0.007, IRON, 6)


GUNS = {'pistol': (pistol, None), 'coach': (coach, (0.012, 0.33, 0.05)), 'arc': (arc, (0.012, 0.21, 0.07))}


def make(name, look):
    fn, front = GUNS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    f = Forge(3)
    fn(f)
    f.bake('gun', reach=0.16, sun=0.24)
    save(os.path.join(here, '..', 'assets', 'gun-' + name + '.glb'))
    gun = count(bpy.data.objects)
    c = Clay()
    right(c, 0.0, 0.0)
    if front:
        left(c, front[0] - 0.0, front[1], front[2])
    hands = bake(c, 'hands', 0.0055, 900 if not front else 1500, noise=0.02, shade=0.7)
    hands.vertex_groups.clear()
    path = os.path.join(here, '..', 'assets', 'hold-' + name + '.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', gun, 'gun', count(bpy.data.objects), 'all')
    if look:
        picture(os.path.join(look, name + '.png'), None, (), (90, -90, 180, 150, 205, 30), 0.95 if name == 'coach' else 0.68, 0.0, 660, 0.18 if name == 'coach' else 0.12, 3.0, 3)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
for n in [a for a in args if a in GUNS] or list(GUNS):
    make(n, look)
