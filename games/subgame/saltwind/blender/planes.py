"""The three aeroplanes, their propellers and their cockpits.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P planes.py -- [name ...] [--look folder]

Writes assets/<name>.glb. The nose looks along z, 0 is the middle of the aeroplane, one unit is a metre. A cockpit is
seen from inside: its 0 is the pilot's eye. The pieces that fly about after a crash (bit-...) turn round their own middle.
Afterwards `python3 ../../windbend/blender/pack.py ../assets/*.glb` makes the files light (a third of the size).
"""

import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sculpt as S  # noqa: E402
from forge import Forge, count  # noqa: E402
from sculpt import picture, save  # noqa: E402

GLASS, GLASS2 = '#5d8fb3', '#a9d3e8'
TYRE, STEEL, STEEL2, DARK = '#2b2c33', '#b9c2cc', '#6b7582', '#23252d'
CREAM = '#f6ecd2'
F = (90, 0, 0)


def wheel(f, x, y, z, r, leg=None, spat=None):
    f.lathe((x - 0.07, y, z), [(r * 0.5, 0), (r * 0.96, 0.015), (r, 0.05), (r, 0.1), (r * 0.96, 0.135), (r * 0.5, 0.15)], TYRE, 12, turn=(0, 0, -90), smooth=False)
    f.lathe((x - 0.08, y, z), [(r * 0.46, 0), (r * 0.46, 0.17)], STEEL, 8, turn=(0, 0, -90), smooth=False)
    if spat:
        f.loft([(z - r * 1.9, y + r * 0.35, 0.03, 0.03, 2), (z - r * 0.9, y + r * 0.3, 0.12, r * 0.62, 2.2), (z + r * 0.2, y + r * 0.35, 0.15, r * 0.82, 2.4), (z + r * 1.1, y + r * 0.3, 0.09, r * 0.5, 2.2), (z + r * 1.4, y + r * 0.25, 0.02, 0.05, 2)], spat, 10)
    if leg:
        f.pipe([(x, y, z), leg], [0.05, 0.075], STEEL2 if not spat else spat, 6)


def lamp(f, at, color):
    # Red on the left wing. A .glb file has its right hand where the game has its left, so left is x > 0 here.
    f.lathe((at[0], at[1] - 0.05, at[2]), [(0.045, 0), (0.06, 0.05), (0.03, 0.1), (0, 0.11)], color, 6, shine=True)


def clover(f):
    """A little teacher: wing on top, held by struts, yellow with a green band."""
    Y, G = '#f4b63a', '#2f7d5b'
    f.loft([(-4.0, 0.36, 0.07, 0.13, 2.2), (-3.2, 0.31, 0.17, 0.24, 2.3), (-1.9, 0.19, 0.36, 0.43, 2.6), (-0.75, 0.06, 0.54, 0.66, 3.2), (0.1, 0.0, 0.58, 0.7, 3.4), (0.85, -0.08, 0.57, 0.6, 3.2), (1.3, -0.14, 0.54, 0.5, 2.8), (2.05, -0.16, 0.48, 0.44, 2.5), (2.45, -0.17, 0.33, 0.32, 2.2)], Y, 16, belly=CREAM, line=-0.35, line_color=G)
    # Cabin windows: the slanted front, the sides and the back.
    f.plate((0, 0.5, 1.12), [(-0.5, -0.34), (0.5, -0.34), (0.47, 0.36), (-0.47, 0.36)], 0.05, GLASS2, 0, (-40, 0, 0), GLASS)
    for s in (1, -1):
        f.plate((s * 0.575, 0.42, 0.32), [(-0.46, -0.2), (0.42, -0.2), (0.16, 0.24), (-0.46, 0.24)], 0.02, GLASS2, 0, (0, -90, 0), GLASS)
        f.plate((s * 0.53, 0.42, -0.62), [(-0.36, -0.14), (0.34, -0.2), (0.34, 0.22), (-0.2, 0.18)], 0.02, GLASS2, 0, (0, -90, 0), GLASS)
    f.wing((0, 0.86, 0.2), (5.2, 1.04, 0.2), (1.5, 1.24), 0.135, Y, G, 0.8)
    f.block((0, 0.82, 0.12), (1.0, 0.16, 1.5), Y, 0.05)
    for s in (1, -1):
        f.pipe([(s * 0.56, -0.42, 0.2), (s * 2.6, 0.9, 0.28)], 0.04, CREAM, 6)
        f.pipe([(s * 0.56, -0.42, 0.0), (s * 2.6, 0.9, -0.22)], 0.03, CREAM, 6)
        wheel(f, s * 1.12, -1.08, 0.0, 0.26, (s * 0.5, -0.5, 0.0), G)
        lamp(f, (s * 5.2, 1.04, 0.45), '#ff5a4a' if s > 0 else '#5dff9a')
    wheel(f, 0, -1.12, 1.75, 0.22, (0, -0.4, 1.75), G)
    f.wing((0, 0.38, -3.6), (1.6, 0.42, -3.7), (0.95, 0.66), 0.09, Y, G, 0.72)
    f.wing((0, 0.35, -3.45), (0, 1.62, -3.95), (1.25, 0.66), 0.09, Y, G, 0.66, both=False)
    f.lathe((0, -0.17, 2.4), [(0.2, 0), (0.17, 0.12), (0.08, 0.24), (0, 0.27)], G, 10, turn=F)
    for s in (1, -1):
        f.lathe((s * 0.2, -0.3, 2.44), [(0.085, 0), (0.085, 0.03)], DARK, 8, turn=F)
    f.pipe([(0.3, -0.5, 1.9), (0.34, -0.66, 1.7)], 0.05, STEEL2, 6)


def walnut(f):
    """A round freighter with two engines and a tail held high."""
    B, B2, T = '#8a5a3a', '#e9d7b0', '#2f6f86'
    f.loft([(-6.6, 1.0, 0.14, 0.2, 2.2), (-5.2, 0.75, 0.5, 0.55, 2.4), (-3.4, 0.38, 1.0, 1.05, 2.8), (-1.4, 0.08, 1.24, 1.36, 3.2), (1.4, 0.05, 1.26, 1.38, 3.2), (2.8, 0.0, 1.18, 1.26, 2.9), (3.9, -0.12, 0.92, 0.98, 2.5), (4.7, -0.28, 0.52, 0.56, 2.2), (4.95, -0.32, 0.2, 0.22, 2)], B2, 18, belly=B, line=-0.3, line_color=T)
    f.loft([(2.3, 0.95, 0.72, 0.42, 2.6), (3.0, 0.8, 0.86, 0.4, 2.6), (3.62, 0.52, 0.74, 0.22, 2.4)], GLASS2, 14, belly=GLASS, line=0.2)
    f.loft([(2.05, 0.98, 0.76, 0.46, 2.6), (2.42, 0.96, 0.78, 0.45, 2.6)], B2, 14)
    for s in (1, -1):
        for i in range(4):
            f.lathe((s * 1.255, 0.42, 1.2 - i * 0.95), [(0.2, -0.02), (0.2, 0.03)], GLASS2, 10, turn=(0, 0, -90 * s))
        x = s * 2.7
        engine(f, x, T, B2)
        wheel(f, s * 1.75, -1.72, 0.1, 0.42, (s * 1.0, -0.9, 0.1))
        lamp(f, (s * 9.0, 1.78, 0.5), '#ff5a4a' if s > 0 else '#5dff9a')
    f.wing((0, 1.32, 0.1), (9.0, 1.78, 0.1), (2.5, 1.5), 0.13, B2, T, 0.84)
    f.block((0, 1.3, 0.0), (2.1, 0.3, 2.4), B2, 0.08)
    wheel(f, 0, -1.76, 3.5, 0.34, (0, -0.8, 3.5))
    f.wing((0, 1.0, -5.9), (3.0, 1.12, -6.0), (1.6, 1.15), 0.09, B2)
    for s in (1, -1):
        f.wing((s * 3.0, 0.45, -5.95), (s * 3.0, 2.75, -6.3), (1.7, 0.95), 0.09, B2, T, 0.55, both=False)


def engine(f, x, color, ring):
    rows = [(-1.7, 1.42, 0.08, 0.1), (-0.8, 1.32, 0.34, 0.36), (0.9, 1.24, 0.54, 0.55), (1.75, 1.22, 0.55, 0.55), (1.98, 1.22, 0.42, 0.42)]
    prof = [(w, z) for z, _, w, _ in rows]
    f.lathe((x, 1.24, 0), prof, color, 14, turn=F)
    f.lathe((x, 1.24, 1.74), [(0.56, 0), (0.57, 0.08), (0.52, 0.2)], ring, 14, turn=F)
    f.lathe((x, 1.24, 1.9), [(0.17, 0), (0.15, 0.2), (0.07, 0.36), (0, 0.4)], ring, 10, turn=F)


def pepper(f):
    """Quick and red: wing below, a glass bubble, a pointed nose."""
    R, W, D = '#d8362c', '#fff3dc', '#7f1b1e'
    f.loft([(-3.5, 0.26, 0.05, 0.1, 2), (-2.7, 0.2, 0.17, 0.24, 2.2), (-1.4, 0.08, 0.35, 0.42, 2.4), (-0.2, 0.0, 0.45, 0.5, 2.6), (0.9, -0.03, 0.46, 0.48, 2.6), (1.9, -0.07, 0.41, 0.41, 2.4), (2.6, -0.1, 0.31, 0.31, 2.2), (2.8, -0.1, 0.23, 0.23, 2)], R, 16, belly=D, line=-0.45, line_color=W)
    f.loft([(-1.45, 0.42, 0.06, 0.04, 2), (-0.9, 0.52, 0.26, 0.24, 2.2), (-0.1, 0.56, 0.36, 0.38, 2.3), (0.55, 0.52, 0.34, 0.32, 2.2), (1.15, 0.36, 0.2, 0.1, 2)], GLASS2, 14, belly=GLASS, line=0.35)
    f.loft([(-0.36, 0.55, 0.375, 0.39, 2.3), (-0.28, 0.555, 0.375, 0.395, 2.3)], R, 14)
    f.wing((0, -0.28, 0.15), (4.2, 0.02, -0.05), (1.45, 0.8), 0.12, R, W, 0.72)
    for s in (1, -1):
        wheel(f, s * 1.15, -1.02, 0.35, 0.22, (s * 0.95, -0.25, 0.3), D)
        lamp(f, (s * 4.2, 0.03, 0.1), '#ff5a4a' if s > 0 else '#5dff9a')
    wheel(f, 0, -1.0, 1.85, 0.2, (0, -0.3, 1.8), D)
    f.wing((0, 0.24, -3.05), (1.45, 0.28, -3.2), (0.85, 0.5), 0.09, R, W, 0.65)
    f.wing((0, 0.25, -2.85), (0, 1.35, -3.4), (1.15, 0.55), 0.09, R, W, 0.62, both=False)
    f.lathe((0, -0.1, 2.76), [(0.2, 0), (0.17, 0.16), (0.09, 0.34), (0, 0.4)], W, 12, turn=F)
    for s in (1, -1):
        f.pipe([(s * 0.36, -0.28, 2.2), (s * 0.44, -0.32, 1.9), (s * 0.45, -0.33, 1.6)], 0.045, STEEL2, 6)


def prop(f, n, r, wide, color, tip):
    for i in range(n):
        a = 360 / n * i
        f.plate((0, 0, 0), [(-wide * 0.35, 0), (wide * 0.35, 0), (wide * 0.6, r * 0.45), (wide * 0.42, r * 0.84), (-wide * 0.3, r * 0.84), (-wide * 0.5, r * 0.45)], 0.035, color, 0.008, (0, 0, a))
        f.plate((0, 0, 0), [(-wide * 0.3, r * 0.84), (wide * 0.42, r * 0.84), (wide * 0.22, r * 0.98), (0, r), (-wide * 0.16, r * 0.98)], 0.035, tip, 0.008, (0, 0, a))
    f.lathe((0, 0, -0.05), [(0.1, 0), (0.1, 0.1)], STEEL2, 8, turn=F)


# ── from inside ──

def seat_frame(f, wide, sill, top, front, post, hood, lining):
    """The board in front, its hood, the sides and the window posts. The game draws the dials over the board."""
    # The board leans a little towards the eye; its middle is left calm for the instruments.
    f.block((0, sill - 0.23, front), (wide * 2 + 0.1, 0.46, 0.05), lining, 0.01, (-12, 0, 0), '#1d1c22')
    f.block((0, sill + 0.012, front + 0.06), (wide * 2 + 0.16, 0.035, 0.3), hood, 0.014)
    f.pipe([(-wide - 0.05, sill + 0.005, front - 0.09), (wide + 0.05, sill + 0.005, front - 0.09)], 0.018, '#17161b', 8)
    for s in (1, -1):
        f.pipe([(s * (wide + 0.03), sill, front + 0.12), (s * (wide - 0.02), top, front - 0.32)], post, hood, 8)
        f.pipe([(s * (wide - 0.02), top, front - 0.32), (s * (wide - 0.02), top, -0.6)], post * 0.9, hood, 8)
        f.block((s * (wide + 0.06), sill - 0.25, front - 0.6), (0.05, 0.5, 1.3), lining, 0.01, (0, 0, 0), '#1d1c22')
        f.pipe([(s * (wide + 0.04), sill, front + 0.1), (s * (wide + 0.04), sill - 0.02, -0.6)], post * 0.8, hood, 8)
    f.pipe([(-wide + 0.02, top, front - 0.32), (0, top + 0.02, front - 0.3), (wide - 0.02, top, front - 0.32)], post, hood, 8)


def in_clover(f):
    Y, G = '#f4b63a', '#2f7d5b'
    seat_frame(f, 0.52, -0.2, 0.33, 0.72, 0.022, '#4a3a2c', '#5a4534')
    f.loft([(0.95, -0.36, 0.5, 0.2, 2.6), (1.5, -0.39, 0.47, 0.2, 2.5), (2.0, -0.46, 0.36, 0.17, 2.3)], Y, 16, belly=G, line=-0.1)
    for s in (1, -1):
        f.wing((s * 0.75, 0.42, 0.1), (s * 5.2, 0.56, 0.1), (1.4, 1.2), 0.12, Y, G, 0.8, both=False)
        f.pipe([(s * 0.62, -0.75, 0.25), (s * 2.6, 0.42, 0.3)], 0.035, CREAM, 6)


def in_walnut(f):
    T, B2 = '#2f6f86', '#e9d7b0'
    seat_frame(f, 0.66, -0.2, 0.34, 0.74, 0.03, '#3d3a3a', '#544a42')
    f.loft([(0.95, -0.55, 0.62, 0.24, 2.6), (1.3, -0.62, 0.42, 0.2, 2.4)], B2, 14)
    for s in (1, -1):
        f.lathe((s * 2.6, 0.1, -1.6), [(0.34, 0), (0.54, 1.2), (0.55, 2.0), (0.42, 2.25)], T, 14, turn=F)
        f.wing((s * 1.3, 0.36, -1.2), (s * 9.0, 0.78, -1.2), (2.5, 1.5), 0.13, B2, T, 0.84, both=False)


def in_pepper(f):
    R, W = '#d8362c', '#fff3dc'
    seat_frame(f, 0.4, -0.21, 0.36, 0.7, 0.016, '#2a2530', '#3c3440')
    f.loft([(0.9, -0.34, 0.4, 0.19, 2.4), (1.7, -0.38, 0.35, 0.18, 2.4), (2.4, -0.45, 0.24, 0.13, 2.2)], R, 16, belly=W, line=-0.2)
    for s in (1, -1):
        f.wing((s * 0.6, -0.92, -0.1), (s * 4.2, -0.64, -0.3), (1.4, 0.8), 0.12, R, W, 0.72, both=False)


# ── after a crash ──

def bit_wing(f, half, chord, thick, color, tip):
    f.wing((-half, 0, 0), (half, 0.08, 0), chord, thick, color, tip, 0.74, both=False)


def bit_tail(f, long, w, h, fin, color, trim, twin=0.0):
    f.loft([(-long, h * 0.5, w * 0.3, h * 0.4, 2.2), (-long * 0.2, h * 0.2, w * 0.7, h * 0.75, 2.3), (long * 0.8, 0, w, h, 2.6)], color, 12)
    f.wing((0, h * 0.5, -long * 0.6), (long * 1.1, h * 0.55, -long * 0.7), (long * 0.7, long * 0.45), 0.09, color, trim, 0.7)
    for s in ((1, -1) if twin else (0,)):
        f.wing((s * twin, h * 0.4, -long * 0.55), (s * twin, h * 0.4 + fin, -long * 0.9), (long * 0.85, long * 0.45), 0.09, color, trim, 0.65, both=False)


def bit_nose(f, long, w, h, color, belly, trim):
    f.loft([(-long, 0, w, h, 3), (long * 0.1, -0.03, w * 0.95, h * 0.9, 2.7), (long * 0.8, -0.06, w * 0.66, h * 0.62, 2.3), (long, -0.06, w * 0.4, h * 0.4, 2.1)], color, 14, belly=belly, line=-0.3, line_color=trim)
    f.lathe((0, -0.06, long), [(w * 0.34, 0), (w * 0.28, 0.12), (0, 0.3)], trim, 10, turn=F)


BITS = {
    'bit-clover-wing': (lambda f: bit_wing(f, 2.4, (1.45, 1.25), 0.135, '#f4b63a', '#2f7d5b'), 5), 'bit-clover-tail': (lambda f: bit_tail(f, 1.2, 0.34, 0.4, 1.2, '#f4b63a', '#2f7d5b'), 4), 'bit-clover-nose': (lambda f: bit_nose(f, 1.1, 0.56, 0.62, '#f4b63a', CREAM, '#2f7d5b'), 3),
    'bit-walnut-wing': (lambda f: bit_wing(f, 3.9, (2.4, 1.6), 0.13, '#e9d7b0', '#2f6f86'), 8), 'bit-walnut-tail': (lambda f: bit_tail(f, 2.2, 0.8, 0.85, 1.7, '#e9d7b0', '#2f6f86', 2.4), 7), 'bit-walnut-nose': (lambda f: bit_nose(f, 1.9, 1.15, 1.2, '#e9d7b0', '#8a5a3a', '#2f6f86'), 5),
    'bit-pepper-wing': (lambda f: bit_wing(f, 1.9, (1.35, 0.85), 0.12, '#d8362c', '#fff3dc'), 4), 'bit-pepper-tail': (lambda f: bit_tail(f, 1.0, 0.3, 0.36, 1.0, '#d8362c', '#fff3dc'), 3.4), 'bit-pepper-nose': (lambda f: bit_nose(f, 1.1, 0.44, 0.46, '#d8362c', '#7f1b1e', '#fff3dc'), 3),
    'bit-wheel': (lambda f: wheel(f, 0, 0, 0, 0.3, (0.1, 0.8, 0)), 1.6),
}
ALL = {
    'clover': (clover, 11), 'walnut': (walnut, 18.6), 'pepper': (pepper, 9),
    'prop2': (lambda f: prop(f, 2, 0.95, 0.2, '#4b3a30', '#f6ecd2'), 2.2), 'prop3': (lambda f: prop(f, 3, 1.15, 0.24, '#3a3c44', '#f4b63a'), 2.6), 'prop4': (lambda f: prop(f, 3, 0.95, 0.24, '#2d2e36', '#fff3dc'), 2.2),
    'in-clover': (in_clover, 3), 'in-walnut': (in_walnut, 3), 'in-pepper': (in_pepper, 3),
    **BITS,
}


def make(name, look):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    f = Forge(5)
    fn, size = ALL[name]
    fn(f)
    f.bake('hull', shade=0.55, sun=0.2, reach=0.7)
    path = os.path.join(here, '..', 'assets', name + '.glb')
    save(path)
    print('MADE', name, os.path.getsize(path) // 1024, 'KB', count(bpy.data.objects))
    if look:
        picture(os.path.join(look, name + '.png'), None, (), (30, 90, 180 + 35, 0), size, 0.1, 330, 0, 3.2, 4)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
for n in [a for a in args if a in ALL] or list(ALL):
    make(n, look)
