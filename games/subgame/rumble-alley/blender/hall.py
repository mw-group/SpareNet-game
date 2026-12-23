"""Everything of the alleys that does not move by itself: pin, balls, sweep bar and the four halls.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P hall.py -- [name ...] [--look folder]

Writes assets/pin.glb, ball0-3.glb, bar.glb, hall0-3.glb. One unit is one metre: x right, y up, z down the lane. The foul
line is z = 0, the head pin stands at 18.29. The lane itself is built by look.ts, the halls leave it free.
"""

import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import forge  # noqa: E402
import sculpt  # noqa: E402
from kit import blend, run  # noqa: E402
from sculpt import turn  # noqa: E402

forge.FRONT = sculpt.FRONT = -1  # the player looks along +z
WALL, FRONT, END = 0.78, 17.55, 20.5
CG = 0.147

# ── pin and ball ──
OUTLINE = [(0.0255, 0), (0.029, 0.006), (0.0395, 0.03), (0.0498, 0.057), (0.0588, 0.0857), (0.0605, 0.114), (0.0562, 0.149), (0.0454, 0.184), (0.0365, 0.206), (0.0323, 0.22), (0.0285, 0.234), (0.0258, 0.247), (0.0238, 0.26), (0.0228, 0.272), (0.0244, 0.289), (0.0303, 0.318), (0.0323, 0.343), (0.0302, 0.36), (0.0225, 0.374), (0.01, 0.3805), (0, 0.381)]


def pin(f, c):
    def part(a, b, color):
        f.lathe((0, -CG, 0), OUTLINE[a:b + 1], color, 12, vary=0)
    part(0, 1, '#d8cdb8'); part(1, 9, '#fffaf0'); part(9, 10, '#d8332e'); part(10, 11, '#fffaf0'); part(11, 13, '#d8332e'); part(13, 20, '#fffaf0')


def ball(main, swirl, dark):
    """A smooth ball, painted corner by corner: pearly clouds that make the rolling visible, and three finger holes."""
    def make(f, c):
        n, m, r = 30, 18, 0.1085
        rows = [np.array([[math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), math.cos(math.pi * j / m), math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n)] for i in range(n)]) for j in range(m + 1)]
        p = np.concatenate(rows)
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
        mesh = bpy.data.meshes.new('ball')
        mesh.from_pydata(sculpt.to_blender(p * r).tolist(), [], faces)
        ob = bpy.data.objects.new('ball', mesh)
        bpy.context.collection.objects.link(ob)
        x, y, z = p.T
        cloud = np.sin(3.1 * x + 2.2 * np.sin(2.4 * y + 1) + 1.7 * z) + 0.7 * np.sin(4.3 * z - 2.6 * np.sin(3.1 * x) + 2 * y)
        color = blend(main, swirl, np.clip(np.abs(cloud) * 1.1 - 0.75, 0, 0.75) ** 1.2)
        for hx, hz in ((-0.17, 0.1), (0.17, 0.1), (0.0, -0.22)):
            h = np.array([hx, 1.0, hz]) / math.sqrt(hx * hx + 1 + hz * hz)
            color[np.arccos(np.clip(p @ h, -1, 1)) < 0.1] = sculpt.rgb(dark)
        sculpt.finish(ob, color, {}, 'ball')
        for poly in mesh.polygons:
            poly.use_smooth = True
        for hx, hz in ((-0.17, 0.1), (0.17, 0.1), (0.0, -0.22)):
            h = np.array([hx, 1.0, hz]) / math.sqrt(hx * hx + 1 + hz * hz)
            f.lathe(tuple(h * (r - 0.0015)), [(0.0125, 0), (0.011, 0.0025), (0, 0.0025)], dark, 9, turn=(math.degrees(math.atan2(h[2], h[1])), 0, -math.degrees(math.asin(h[0]))), vary=0)
    return make


def bar(f, c):
    """Comes down behind the last throw and sweeps the deck."""
    f.block((0, 0.12, 0), (1.5, 0.2, 0.05), '#c23b34', 0.012)
    f.block((0, 0.13, -0.03), (1.36, 0.07, 0.02), '#fff3dc', 0.005)
    for x in (-0.7, 0.7):
        f.block((x, 0.62, 0.02), (0.05, 1.0, 0.05), '#c9a15a', 0.008)


# ── the house of the pins, the same everywhere but for its colours ──
def house(f, wood, dark, trim):
    for s in (-1, 1):
        f.block((s * (WALL + 0.06), 0.5, (FRONT + END) / 2 + 0.05), (0.12, 1.3, END - FRONT), wood, 0.015, color2=dark)
        f.block((s * (WALL + 0.08), 0.62, FRONT - 0.05), (0.2, 1.5, 0.14), trim, 0.03)
    f.block((0, 1.33, FRONT - 0.02), (2.1, 0.62, 0.16), wood, 0.03, color2=dark)
    f.block((0, 1.66, FRONT - 0.04), (2.26, 0.07, 0.24), trim, 0.02)
    f.block((0, 1.02, FRONT - 0.05), (2.0, 0.045, 0.2), trim, 0.012)
    f.block((0, 0.45, END - 0.05), (1.6, 1.4, 0.1), '#40303c', 0, color2='#241a24')
    f.block((0, 0.2, END - 0.12), (1.56, 0.1, 0.04), '#5a4450', 0.01)
    f.block((0, -0.306, 19.95), (1.6, 0.05, 1.3), '#5a4652', 0)


def strips(f, x0, x1, z0, z1, wide, colors, long=4.0, top=0.0, across=False):
    """A floor of boards."""
    n, k = 0, 0
    x = x0
    while x < x1 - 0.01:
        w = min(wide, x1 - x)
        z = z0 - (k % 3) * long / 3
        while z < z1:
            a, b = max(z, z0), min(z + long, z1)
            if b - a > 0.05:
                f.block((x + w / 2, top - 0.05, (a + b) / 2), (w - 0.008, 0.1, b - a - 0.01), colors[(n * 7 + k * 3) % len(colors)], 0, vary=0.09)
            z += long
            n += 1
        x += wide
        k += 1


def sides(f, colors, wide=0.32, out=4.6, trim='#5d3a24', long=4.0, z0=-0.02):
    """Floors on both sides of the lane, the approach before the foul line, and a rail along the gutter."""
    strips(f, 0.86, out, z0, 23.5, wide, colors, long)
    strips(f, -out, -0.86, z0, 23.5, wide, colors, long)
    strips(f, -out, out, -9, -0.06, wide * 0.8, colors, 2.6)
    f.block((0, -0.045, -0.03), (2 * out, 0.1, 0.05), '#2a1a16', 0)
    for s in (-1, 1):
        for i in range(6):
            f.block((s * 0.81, 0.0, 1.5 + i * 3.0), (0.09, 0.11, 2.98), trim, 0.012, vary=0.08)


def bulb(f, at, color='#ffdf94', q=0.05):
    f.lathe((at[0], at[1] - q, at[2]), [(0, 0), (q * 0.8, q * 0.35), (q, q), (q * 0.7, q * 1.7), (0.0, q * 2)], color, 8, shine=True, vary=0)
    f.lathe((at[0], at[1] + q * 0.8, at[2]), [(q * 0.5, 0), (q * 0.45, q * 0.7), (0, q * 0.8)], '#5b4630', 6)


def rope(f, a, b, sag, lamps, colors, q=0.012, size=0.05):
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t))
    f.pipe(pts, q, '#6b4f38', 5)
    for i in range(lamps):
        t = (i + 0.5) / lamps
        bulb(f, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t) - size * 1.4, a[2] + (b[2] - a[2]) * t), colors[i % len(colors)], size)


def return_box(f, body, trim):
    """Where the balls come back, to the right of the approach."""
    f.block((1.35, 0.3, -1.6), (0.42, 0.5, 1.5), body, 0.08)
    f.block((1.35, 0.57, -1.6), (0.36, 0.05, 1.4), trim, 0.02)
    for z, color in ((-2.1, '#c8322f'), (-1.75, '#1f8f93'), (-1.4, '#f2b632')):
        f.lathe((1.35, 0.6, z), [(0, 0)] + [(0.1085 * math.sin(math.radians(a)), 0.1085 - 0.1085 * math.cos(math.radians(a))) for a in range(20, 180, 20)] + [(0, 0.217)], color, 14)


def boathouse(f, c):
    house(f, '#8a5230', '#5f351f', '#e0b063')
    sides(f, ['#9c6639', '#955f35', '#a56e40', '#8e5932', '#99633a'], 0.34)
    return_box(f, '#7a4527', '#e0b063')
    # Posts with braces and roof beams, the sea wind comes through between them.
    for i in range(7):
        z = 0.5 + i * 3.4
        for s in (-1, 1):
            f.block((s * 2.9, 1.8, z), (0.22, 3.7, 0.22), '#7d4a2a', 0.03, color2='#5a321c', rough=0.008)
            f.block((s * 2.55, 3.25, z), (0.9, 0.12, 0.12), '#8a5230', 0.02, turn=(0, 0, s * 42))
            f.block((s * 2.9, 0.62, z + 1.7), (0.1, 0.12, 3.3), '#95603a', 0.02)
            f.block((s * 2.9, 0.25, z + 1.7), (0.08, 0.1, 3.3), '#95603a', 0.02)
        f.block((0, 3.62, z), (6.4, 0.24, 0.24), '#7d4a2a', 0.03, rough=0.01)
        if i < 6:
            for s in (-1, 1):
                rope(f, (s * 2.8, 3.1, z), (s * 2.8, 3.1, z + 3.4), 0.35, 4, ['#ffe09a', '#ffcf7a'])
    # What stands about: barrels, crates, rings, an anchor, a small boat on the floor.
    for x, z in ((2.2, 5.2), (2.45, 5.9), (-2.35, 9.1), (2.3, 14.2), (-2.2, 15.4)):
        f.lathe((x, 0, z), [(0.24, 0), (0.3, 0.2), (0.31, 0.38), (0.27, 0.66), (0.24, 0.68), (0, 0.67)], '#a9743f', 12, color2='#7c4d28')
        for y in (0.12, 0.54):
            f.hoop((x, y, z), 0.292, 0.018, '#6d6f78', (0, 0, 0), 12, 5)
    for x, z, k in ((-2.2, 4.6, 0.5), (-2.3, 5.2, 0.42), (-2.15, 4.75, 0.3), (2.25, 10.6, 0.5), (2.2, 11.2, 0.4)):
        f.block((x, k / 2 + (0.5 if k == 0.3 else 0), z), (k, k, k), '#b98a55', 0.015, turn=(0, x * 9, 0))
    for s, z in ((-1, 7.3), (1, 7.3), (-1, 14.1)):
        f.hoop((s * 2.74, 1.5, z), 0.24, 0.06, '#e8573f', (0, 0, 90), 16, 7)
        for a in (0, 90, 180, 270):
            p = math.radians(a + 45)
            f.block((s * 2.74, 1.5 + 0.24 * math.sin(p), z + 0.24 * math.cos(p)), (0.135, 0.11, 0.11), '#fff3dc', 0.02, turn=(a + 45, 0, 0))
    f.block((-2.7, 1.62, 11.0), (0.06, 1.5, 0.12), '#5f6670', 0.02)


def icecave(f, c):
    house(f, '#3f86b8', '#245a8c', '#c7f1ff')
    sides(f, ['#9fd8f0', '#8bcbe8', '#b4e4f6', '#96d2ed'], 0.6, 4.6, '#5fa9d2', 3.0)
    return_box(f, '#3f86b8', '#c7f1ff')
    rng = f.rng
    # Pillars like organ pipes on both sides, glowing veins at their feet, spikes from the roof.
    for i in range(12):
        z = 0.2 + i * 1.95
        for s in (-1, 1):
            for k in range(3):
                x, q, h = s * (2.75 + k * 0.42 + rng.uniform(-0.1, 0.1)), rng.uniform(0.18, 0.34), rng.uniform(1.6, 3.9) + k * 0.4
                f.lathe((x, 0, z + rng.uniform(-0.6, 0.6)), [(q * 1.2, 0), (q, h * 0.4), (q * 0.82, h * 0.86), (0, h)], ['#7cc6ea', '#5fb0dd', '#a6e0f6', '#7fa8ea'][(i * 3 + k) % 4], 6, turn=(rng.uniform(-6, 6), rng.uniform(0, 60), rng.uniform(-5, 5)), color2='#2f6ea8', smooth=False)
            q = rng.uniform(0.05, 0.1)
            f.lathe((s * rng.uniform(2.0, 2.4), 0, z + 0.8), [(q, 0), (q * 0.9, q * 3), (0, q * 5)], ['#8ff5e6', '#c9a5ff'][i % 2], 6, turn=(0, 0, rng.uniform(-22, 22)), shine=True, smooth=False)
            if i % 2:
                h = rng.uniform(0.7, 1.5)
                f.lathe((s * rng.uniform(0.9, 2.6), 4.4, z), [(0.26, 0), (0.13, -h * 0.5), (0, -h)][::-1], '#a6e0f6', 6, smooth=False, color2='#ffffff')
    for i in range(8):
        rope(f, (-2.6, 3.3, 1 + i * 2.6), (2.6, 3.3, 1 + i * 2.6), 0.5, 5, ['#9ff7e8', '#d0b0ff', '#ffffff'], 0.008, 0.045)


def cactus(f, x, z, h, color='#4c9a5b'):
    f.lathe((x, 0, z), [(0.15, 0), (0.17, h * 0.5), (0.15, h * 0.9), (0.08, h), (0, h + 0.02)], color, 9, color2='#2f6b48')
    for s, y, k in ((-1, h * 0.45, 0.45), (1, h * 0.6, 0.36)):
        f.pipe([(x, y, z), (x + s * 0.27, y + 0.02, z), (x + s * 0.34, y + 0.1, z), (x + s * 0.34, y + k, z)], 0.085, color, 8)
    for i in range(7):
        a = i * 1.9
        bulb(f, (x + 0.18 * math.cos(a), 0.25 + i * h * 0.12, z + 0.18 * math.sin(a)), ['#ffd257', '#ff7a9a', '#6ff0e0'][i % 3], 0.034)


def desert(f, c):
    house(f, '#d8506e', '#8f2f56', '#6ff0e0')
    # Checked tiles beside the lane, sand further out.
    for i in range(24):
        for j in range(3):
            for s in (-1, 1):
                f.block((s * (1.16 + j * 0.6), -0.05, 0.3 + i * 0.6), (0.59, 0.1, 0.59), '#8a7399' if (i + j) % 2 else '#5a5288', 0, vary=0.05)
    for s in (-1, 1):
        for i in range(3):
            for j in range(3):
                f.block((s * (1.16 + j * 0.6), -0.05, 14.7 + i * 3.0 + 0.7), (0.6, 0.1, 3.0), '#5a5288', 0)
        for i in range(8):
            f.block((s * 4.0, -0.07, 1.5 + i * 3.0), (2.5, 0.1, 3.0), '#c98a58', 0, vary=0.06, color2='#a9683f')
    for i in range(15):
        for j in range(-7, 8):
            f.block((j * 0.6, -0.05, -0.36 - i * 0.6), (0.59, 0.1, 0.59), '#8a7399' if (i + j) % 2 else '#5a5288', 0, vary=0.05)
    f.block((0, -0.045, -0.03), (9, 0.1, 0.05), '#1a1c3a', 0)
    for s in (-1, 1):
        for i in range(6):
            f.block((s * 0.81, 0.0, 1.5 + i * 3.0), (0.09, 0.11, 2.98), '#6ff0e0', 0.012, vary=0, shine=True)
    return_box(f, '#d8506e', '#fff3dc')
    for i in range(6):
        z = 1.2 + i * 3.6
        for s in (-1, 1):
            f.lathe((s * 2.95, 0, z), [(0.1, 0), (0.05, 0.08), (0.045, 2.9), (0.08, 2.95), (0, 3.0)], '#b9bfd2', 8)
            if i < 5:
                rope(f, (s * 2.95, 2.9, z), (s * 2.95, 2.9, z + 3.6), 0.45, 6, ['#ffd257', '#ff7a9a', '#6ff0e0'], 0.01, 0.055)
        rope(f, (-2.95, 2.95, z), (2.95, 2.95, z), 0.4, 8, ['#6ff0e0', '#ffd257', '#ff7a9a'], 0.01, 0.05)
    for x, z, h in ((-3.4, 3, 1.7), (3.5, 5.4, 2.1), (-3.6, 8.7, 2.3), (3.4, 11.8, 1.5), (-3.3, 14.6, 1.6), (3.7, 17, 2.4), (-3.8, 19.5, 2.2)):
        cactus(f, x, z, h)
    for x, z, k in ((3.3, 2.6, 0.3), (-3.3, 6.0, 0.4), (3.5, 8.6, 0.45), (-3.6, 11.9, 0.5), (3.4, 14.4, 0.35)):
        f.lathe((x, 0, z), [(k, 0), (k * 0.9, k * 0.5), (k * 0.5, k * 0.95), (0, k)], '#b5533c', 7, smooth=False, color2='#7e3437', squash=0.8)
    # Stools and a small round table.
    for s, z in ((1, 7.0), (-1, 4.4), (1, 13.0)):
        f.lathe((s * 2.3, 0, z), [(0.2, 0), (0.05, 0.04), (0.05, 0.7), (0.34, 0.72), (0.36, 0.76), (0, 0.77)], '#fff3dc', 14)
        for d in (-0.62, 0.62):
            f.lathe((s * 2.3, 0, z + d), [(0.14, 0), (0.035, 0.03), (0.035, 0.42), (0.17, 0.43), (0.18, 0.5), (0, 0.53)], '#d8506e', 12)


def leaf(f, at, long, color, ry, up, wide=0.3):
    pts = [(0, 0), (wide * 0.5, long * 0.35), (wide * 0.42, long * 0.65), (0, long), (-wide * 0.42, long * 0.65), (-wide * 0.5, long * 0.35)]
    f.plate(at, pts, 0.012, color, 0, turn=(up, ry, 0), color2='#2f7a45', vary=0.12)


def glasshouse(f, c):
    house(f, '#5f9a6b', '#3d6f4e', '#fdf6e6')
    sides(f, ['#d9c7a8', '#cdb995', '#e2d3b8', '#d3c09e'], 0.55, 4.6, '#fdf6e6', 1.1)
    return_box(f, '#5f9a6b', '#fdf6e6')
    rng = f.rng
    for i in range(8):
        z = 0.4 + i * 3.0
        pts = [(-2.9, 0, z), (-2.9, 2.2, z)] + [(-2.9 * math.cos(math.radians(a)), 2.2 + 1.9 * math.sin(math.radians(a)), z) for a in range(15, 180, 15)] + [(2.9, 2.2, z), (2.9, 0, z)]
        f.pipe(pts, 0.055, '#fdf6e6', 7)
        for s in (-1, 1):
            f.hoop((s * 2.55, 2.5, z), 0.18, 0.02, '#fdf6e6', (90, 0, 0), 12, 5)
            if i < 7:
                for y in (0.75, 2.2):
                    f.pipe([(s * 2.9, y, z), (s * 2.9, y, z + 3.0)], 0.03, '#fdf6e6', 6)
                # Beds with big leaves and flowers.
                f.block((s * 2.62, 0.17, z + 1.5), (0.5, 0.36, 2.5), '#c98a62', 0.03, color2='#a5674a')
                f.block((s * 2.62, 0.35, z + 1.5), (0.42, 0.04, 2.4), '#5b3c2b', 0)
                for k in range(9):
                    leaf(f, (s * (2.62 + rng.uniform(-0.12, 0.12)), 0.35, z + 0.4 + k * 0.27), rng.uniform(0.7, 1.5), ['#4f9e52', '#6fbf5c', '#3f8a50', '#87cf6a'][k % 4], rng.uniform(0, 360), rng.uniform(12, 48), rng.uniform(0.24, 0.44))
                for k in range(4):
                    x, zz, y = s * (2.5 + rng.uniform(-0.1, 0.1)), z + 0.5 + k * 0.65, rng.uniform(0.65, 1.05)
                    f.pipe([(x, 0.35, zz), (x + 0.03, y, zz)], 0.012, '#4f8c3a', 5)
                    f.lathe((x + 0.03, y, zz), [(0, 0), (0.1, 0.05), (0.13, 0.09), (0.05, 0.06), (0, 0.07)], ['#ff9a62', '#ff86a6', '#ffd257'][(i + k) % 3], 7, smooth=False)
        # Hanging baskets.
        for s in (-1, 1):
            x, zz = s * 1.7, z + 1.5
            if i < 7:
                f.pipe([(x, 3.7, zz), (x, 2.95, zz)], 0.008, '#8f7a5c', 4)
                f.lathe((x, 2.72, zz), [(0, 0), (0.14, 0.05), (0.2, 0.2), (0.18, 0.21), (0, 0.19)], '#b98a55', 10)
                for k in range(8):
                    a = k * math.pi / 4
                    leaf(f, (x + 0.12 * math.sin(a), 2.92, zz + 0.12 * math.cos(a)), 0.42, ['#6fbf5c', '#4f9e52'][k % 2], math.degrees(a), 118, 0.12)
                    f.lathe((x + 0.21 * math.sin(a + 0.4), 2.9 - 0.08 * (k % 3), zz + 0.21 * math.cos(a + 0.4)), [(0, 0), (0.05, 0.02), (0.05, 0.05), (0, 0.07)], ['#ff9a62', '#ff86a6'][(i + k) % 2], 6, smooth=False)


TABLE = {
    'pin': (pin, 0, 0.45, dict(shine=True)),
    'ball0': (ball('#b3242c', '#ff8f7d', '#3a0c12'), 0, 0.3, dict(shine=True)),
    'ball1': (ball('#137d86', '#8fe9e0', '#06303a'), 0, 0.3, dict(shine=True)),
    'ball2': (ball('#e09a14', '#fff0a8', '#5a3606'), 0, 0.3, dict(shine=True)),
    'ball3': (ball('#6a42b0', '#d3b4ff', '#241046'), 0, 0.3, dict(shine=True)),
    'bar': (bar, 0, 2, {}),
    'hall0': (boathouse, 0, 9, dict(reach=0.5)), 'hall1': (icecave, 0, 9, dict(reach=0.5)), 'hall2': (desert, 0, 9, dict(reach=0.5)), 'hall3': (glasshouse, 0, 9, dict(reach=0.5)),
}
run(TABLE, os.path.join(here, '..', 'assets'), scale=1.0)
