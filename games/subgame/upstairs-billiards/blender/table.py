"""The billiard table, the balls and the lamp over it, as models with their light painted on.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P table.py -- [part ...] [--quick] [--look]

Parts: balls, table, lamp. Metres; the middle of the cloth is 0, 0, 0, x along the table. In Blender z is up and the
game's forward is -y. The numbers of the rails and pockets are those of physics.ts.
"""
import math
import os
import sys

import bmesh
import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from room import OUT, active, Stuff, add_lamps, bake, boolean, box, clear, export, lathe, look, new, plain, wood, cloth, metal, extrude, join  # noqa: E402

R, LONG, WIDE = 0.028575, 1.27, 0.635
CORNER, SIDE = 0.088, 0.069
FLOOR = -0.79
BACK = 0.05          # depth of a cushion
RAIL = 0.165         # from the nose to the outer edge
COLORS = {'green': (0.012, 0.098, 0.06), 'blue': (0.014, 0.066, 0.17), 'wine': (0.165, 0.012, 0.028), 'sand': (0.27, 0.165, 0.08)}


def balls():
    for n in range(16):
        clear()
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=R)
        ob = bpy.context.object
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.materials.append(plain_picture(f'ball-{n}', os.path.join(here, 'tex', f'ball-{n}.png')))
        export([ob], f'ball-{n}', quality=88)


def plain_picture(name, path):
    m = bpy.data.materials.new(name + '_shine')
    m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path)
    b = m.node_tree.nodes['Principled BSDF']
    m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m


def holes(r, low, high, stuff=None):
    out = []
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            x, y, q = (sx * (LONG + 0.022), sy * (WIDE + 0.022), 0.062) if sx else (0, sy * (WIDE + 0.066), 0.06)
            bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=q + r, depth=high - low, location=(x, y, (low + high) / 2))
            out.append(bpy.context.object)
            if stuff:
                out[-1].data.materials.append(stuff.m)
    return out


def cushion(ends, along, sign, stuff):
    """One cushion: its section swept between two jaws. ends: ((start, slope), (end, slope)); slope is how the jaw runs off with depth."""
    section = [(0, 0.030), (0, 0.0375), (0.007, 0.0405), (0.022, 0.0415), (BACK, 0.042), (BACK, 0.0), (0.015, 0.0), (0.004, 0.024)]
    v, f, n = [], [], len(section)
    steps = 24
    for i in range(steps + 1):
        k = i / steps
        for d, z in section:
            a, b = ends[0][0] + ends[0][1] * d, ends[1][0] + ends[1][1] * d
            u = a + (b - a) * k
            v.append((u, sign * (WIDE + d), z) if along == 'x' else (sign * (LONG + d), u, z))
    for i in range(steps):
        for j in range(n):
            q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
            f.append(q)
    f.append(tuple(range(n)))
    f.append(tuple(steps * n + j for j in range(n))[::-1])
    ob = new('cushion', v, f, stuff)
    active(ob)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # The back and the underside are never seen.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i * n + j] for i in range(steps) for j in (4, 5)], context='FACES')
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def table(quick):
    clear()
    felt = cloth('felt')
    mahogany, dark = wood('mahogany', (0.20, 0.052, 0.022), (0.065, 0.014, 0.008), 9, gloss=0.3), wood('dark', (0.085, 0.024, 0.012), (0.03, 0.008, 0.005), 9)
    brass, black, pearl, hide = metal('brass', (0.78, 0.48, 0.16), 0.32), Stuff('black', (0.006, 0.006, 0.007), 0.7), Stuff('pearl', (0.82, 0.78, 0.68), 0.25), Stuff('hide', (0.035, 0.014, 0.008), 0.55)

    bed = box((0, 0, -0.02), (2 * (LONG + BACK + 0.01), 2 * (WIDE + BACK + 0.01), 0.04), felt)
    bed = boolean(bed, holes(0, -0.2, 0.2))
    slopes = {'corner': 0.788 / 0.6157, 'side': -0.2419 / 0.9703}
    cs = []
    for s in (-1, 1):
        cs.append(cushion(((SIDE, slopes['side']), (LONG - CORNER, slopes['corner'])), 'x', s, felt))
        cs.append(cushion(((-SIDE, -slopes['side']), (-(LONG - CORNER), -slopes['corner'])), 'x', s, felt))
        cs.append(cushion(((-(WIDE - CORNER), -slopes['corner']), (WIDE - CORNER, slopes['corner'])), 'y', s, felt))
    felts = join([bed] + cs, 'felt')

    # The wooden frame with its rounded edge, open over the pockets.
    X, Y = LONG + RAIL, WIDE + RAIL
    frame = box((0, 0, -0.042), (2 * X, 2 * Y, 0.172), mahogany, bevel=0.022, segments=4)
    inner = box((0, 0, 0), (2 * (LONG + BACK), 2 * (WIDE + BACK), 0.6), mahogany)
    frame = boolean(frame, [inner] + holes(0.004, -0.5, 0.5, stuff=hide))
    parts = [frame]
    apron = box((0, 0, -0.205), (2 * (X - 0.075), 2 * (Y - 0.075), 0.17), dark, bevel=0.01)
    parts.append(boolean(apron, holes(0.002, -0.17, 0.5)))
    parts.append(box((0, 0, -0.135), (2 * (X - 0.03), 2 * (Y - 0.03), 0.02), brass, bevel=0.006, cut=[box((0, 0, -0.135), (2 * (X - 0.08), 2 * (Y - 0.08), 0.3), brass)] + holes(0.002, -0.3, 0.3)))
    # Pockets: a leather throat, a brass rim.
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            x, y, q = (sx * (LONG + 0.022), sy * (WIDE + 0.022), 0.062) if sx else (0, sy * (WIDE + 0.066), 0.06)
            cup = lathe([(q + 0.004, 0.036), (q + 0.001, 0.0), (q, -0.05), (q - 0.004, -0.11), (q - 0.02, -0.15), (0.0, -0.16)], 40, hide, inside=True)
            cup.location = (x, y, 0)
            parts.append(cup)
            # The rim lies on the wood, open towards the cloth.
            face, half = math.atan2(sy, sx) if sx else sy * math.pi / 2, math.radians(118 if sx else 82)
            pts = [(x + math.cos(face + half * k / 14) * (q + 0.009), y + math.sin(face + half * k / 14) * (q + 0.009), 0.0445) for k in range(-14, 15)]
            parts.append(extrude(pts, 0.0065, brass, flat=0.55))
    # Marks on the rails: eighths of the length, quarters of the width.
    for s in (-1, 1):
        for i in range(1, 8):
            if i != 4:
                parts.append(diamond(-LONG + i * LONG / 4, s * (WIDE + 0.108), pearl))
        for i in range(1, 4):
            parts.append(diamond(s * (LONG + 0.108), -WIDE + i * WIDE / 2, pearl))
    plate = box((0, 0, 0), (0.17, 0.003, 0.05), brass, bevel=0.001)
    plate.location = (0, -(Y - 0.0735), -0.205)
    parts.append(plate)
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            leg = lathe([(0.062, FLOOR), (0.066, FLOOR + 0.02), (0.05, FLOOR + 0.05), (0.042, FLOOR + 0.08), (0.056, FLOOR + 0.11), (0.052, FLOOR + 0.14), (0.062, FLOOR + 0.2), (0.078, FLOOR + 0.3), (0.082, FLOOR + 0.36), (0.066, FLOOR + 0.42), (0.056, FLOOR + 0.44), (0.074, FLOOR + 0.455), (0.074, FLOOR + 0.475)], 20, mahogany)
            leg.location = (sx * (X - 0.19), sy * (Y - 0.19), 0)
            parts.append(leg)
            parts.append(box((sx * (X - 0.19), sy * (Y - 0.19), -0.303), (0.17, 0.17, 0.03), mahogany, bevel=0.008))
            foot = lathe([(0.058, FLOOR), (0.058, FLOOR + 0.012), (0.05, FLOOR + 0.016), (0, FLOOR + 0.016)], 20, brass)
            foot.location = (sx * (X - 0.19), sy * (Y - 0.19), 0)
            parts.append(foot)
    frame = join(parts, 'frame')
    floor = box((0, 0, FLOOR - 0.05), (9, 7, 0.1), wood('boards', (0.12, 0.05, 0.02), (0.05, 0.02, 0.01), 3))
    room = box((0, 0, FLOOR + 1.6), (8.4, 6.4, 3.2), Stuff('air', (0.10, 0.075, 0.06), 0.9), hollow=True)
    add_lamps()
    n = 48 if quick else 600
    light = bake(felts, (2048, 1024), n, 'felt', flat=(LONG + 0.095, WIDE + 0.095, WIDE + BACK, LONG + BACK), white=True)
    bake(frame, (2048, 2048) if not quick else (1024, 1024), n, 'frame')
    export([frame], 'table', quality=84)
    import numpy as np
    from room import paint
    for name, c in COLORS.items():
        im = light * np.array(c)[None, None, :]
        paint(felts, im, 'felt-' + name)
        export([felts], 'felt-' + name, quality=84)
    paint(felts, light * np.array(COLORS['green'])[None, None, :], 'felt-look')
    look([frame, felts], 'table', [((0.2, -2.6, 1.25), (0, 0, -0.1)), ((-1.75, 0.5, 0.5), (0.2, -0.05, 0)), ((0, -0.001, 3.3), (0, 0, 0)), ((-0.8, -0.1, 0.35), (-1.3, -0.68, 0))])


def diamond(x, y, stuff):
    return new('mark', [(x - 0.0075, y, 0.0443), (x, y - 0.0075, 0.0443), (x + 0.0075, y, 0.0443), (x, y + 0.0075, 0.0443)], [(0, 1, 2, 3)], stuff)


def lamp(quick):
    clear()
    brass, glass, white = metal('brass', (0.72, 0.42, 0.13), 0.3), Stuff('glass', (0.012, 0.11, 0.055), 0.15), Stuff('bulb', (1, 0.86, 0.6), 0.5, glow=9)
    parts, out = [], []
    parts.append(extrude([(-1.0, 0, 1.32), (1.0, 0, 1.32)], 0.014, brass))
    for x in (-0.55, 0.55):
        parts.append(extrude([(x, 0, 1.32), (x, 0, 2.4)], 0.007, brass))
    for x in (-0.8, 0, 0.8):
        shade = lathe([(0.205, 1.0), (0.2, 1.03), (0.165, 1.1), (0.1, 1.17), (0.05, 1.2), (0.04, 1.24), (0.03, 1.245)], 28, glass)
        inner = lathe([(0.2, 1.001), (0.195, 1.028), (0.16, 1.096), (0.097, 1.165), (0.0, 1.18)], 28, Stuff('white', (0.9, 0.8, 0.62), 0.6), inside=True)
        rim = extrude([(math.cos(a / 28 * 2 * math.pi) * 0.205, math.sin(a / 28 * 2 * math.pi) * 0.205, 1.0) for a in range(28)], 0.005, brass, closed=True)
        stem = lathe([(0.02, 1.2), (0.034, 1.23), (0.034, 1.255), (0.012, 1.27), (0.012, 1.32)], 14, brass)
        for o in (shade, inner, rim, stem):
            o.location.x = x
            parts.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.05, location=(x, 0, 1.075))
        bulb = bpy.context.object
        bulb.data.materials.append(white.m)
        parts.append(bulb)
    ob = join(parts, 'lamp')
    bed = box((0, 0, -0.05), (2.6, 1.3, 0.1), Stuff('under', (0.03, 0.2, 0.12), 0.9))
    room = box((0, 0, 0.8), (8.4, 6.4, 3.2), Stuff('air', (0.12, 0.09, 0.07), 0.9), hollow=True)
    add_lamps()
    bake(ob, (1024, 1024), 64 if quick else 500, 'lamp')
    export([ob], 'lamp', quality=84)
    look([ob], 'lamp', [((0.4, -2.0, 0.7), (0, 0, 1.15)), ((0, -2.2, 1.6), (0, 0, 1.15))])


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    quick = '--quick' in args
    names = [a for a in args if not a.startswith('--')] or ['balls', 'table', 'lamp']
    for n in names:
        {'balls': balls, 'table': lambda: table(quick), 'lamp': lambda: lamp(quick)}[n]()
