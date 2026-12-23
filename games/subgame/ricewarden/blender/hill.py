"""Paints the hills: each map once dry (assets/hill/N.png) and its water cut into small pieces (assets/hill/wN.png), one
piece for every cell of a ditch and every basin, so that the game can fill and empty them.

    Blender -b --factory-startup -P hill.py -- [numbers] [--quick] [--out folder]

x is to the right, y away from the viewer, z up. The camera looks down without perspective, so a point lies on the screen at
(x * S, LOW + y * S * 0.8 + z * S * 0.6): view.ts uses the same sum.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
QUICK = '--quick' in args
OUT = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, '..', 'assets', 'hill')
S, LOW, STEP = 58.0, -335.0, 0.55
WIDE, HIGH = 1600, 900  # what one picture shows, in game pixels; wider than the screen for long phones
SCALE = 1.3
PIECE = 72  # side of one water piece in game pixels
rnd = np.random.default_rng(1)


def linear(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def edge(k, base, x):
    """The front edge of terrace k; view.ts has the same curve."""
    return base + 0.34 * np.sin(x * 0.55 + k * 1.7) + 0.13 * np.sin(x * 1.25 + k * 2.9)


def ground(steps, x, y, width=0.1):
    z = np.zeros_like(x)
    for k, base in enumerate(steps):
        z += STEP * smooth(-width, width, y - edge(k, base, x))
    return z


def noise(x, y, seed=0):
    """Soft unevenness made of a few waves."""
    r = np.random.default_rng(seed)
    v = np.zeros_like(x)
    for _ in range(14):
        a, f, p = r.uniform(0, 6.28), r.uniform(0.6, 5), r.uniform(0, 6.28)
        v += np.sin((x * math.cos(a) + y * math.sin(a)) * f + p) / (1 + f * 0.4)
    return v / 5


def far(points, x, y):
    """Distance to a line through points."""
    best = np.full_like(x, 1e9)
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def soft(points):
    """The same line with rounded corners, for the eye."""
    return points


def material(name, rough=0.9, metal=0.0, spec=0.3, bump=0.0, scale=30):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes['Principled BSDF']
    c = t.nodes.new('ShaderNodeVertexColor')
    c.layer_name = 'Col'
    t.links.new(c.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if bump:
        n, u = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeBump')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 6
        g = t.nodes.new('ShaderNodeNewGeometry')
        t.links.new(g.outputs['Position'], n.inputs['Vector'])
        u.inputs['Strength'].default_value = bump
        u.inputs['Distance'].default_value = 0.05
        t.links.new(n.outputs['Fac'], u.inputs['Height'])
        t.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m


def mesh(name, v, f, col, mat, flat=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist() if hasattr(v, 'tolist') else v, [], f)
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).ravel())
    me.materials.append(mat)
    if not flat:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def grid(xs, ys, z, col, mat, name, keep=None):
    w, n = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys)
    v = np.stack([X.ravel(), Y.ravel(), z.ravel()], 1)
    i = (np.arange(n - 1)[:, None] * w + np.arange(w - 1)[None]).ravel()
    f = np.stack([i, i + 1, i + w + 1, i + w], 1)
    if keep is not None:
        k = keep.ravel()
        f = f[k[f].any(1)]
    return mesh(name, v, f.tolist(), col.reshape(-1, 3), mat)


def ball(at, size, color, mat, seed=0, bumpy=0.12, rings=10, low=None):
    """A lump: bushes, stones, crowns of trees."""
    r = np.random.default_rng(seed)
    v, f, sides = [], [], rings * 2
    for j in range(rings + 1):
        for i in range(sides):
            a, b = 2 * math.pi * i / sides, math.pi * j / rings
            v.append((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)))
    v = np.array(v)
    k = 1 + bumpy * noise(v[:, 0] * 2.2 + seed, v[:, 1] * 2.2 + v[:, 2] * 1.7, seed)
    p = v * k[:, None] * np.array(size) + np.array(at)
    for j in range(rings):
        for i in range(sides):
            f.append((j * sides + i, (j + 1) * sides + i, (j + 1) * sides + (i + 1) % sides, j * sides + (i + 1) % sides))
    c = linear(color)
    lowc = linear(low) if low else c * 0.55
    t = np.clip(v[:, 2] * 0.5 + 0.5, 0, 1)
    return mesh('lump', p, f, mix(np.tile(lowc, (len(v), 1)), np.tile(c, (len(v), 1)), t) * r.uniform(0.9, 1.1), mat)


def tree(x, y, z, s, seed):
    r = np.random.default_rng(seed)
    leaf, bark = material('leaf', 0.95, bump=0.9, scale=9), material('bark', 0.9)
    ball((x, y, z + 0.35 * s), (0.09 * s, 0.09 * s, 0.45 * s), '#7a5636', bark, seed, 0.05, 6)
    tone = r.choice(['#6f9f3f', '#5d9142', '#86ab45', '#4f8548'])
    for _ in range(5):
        a = r.uniform(0, 6.28)
        q = s * r.uniform(0.32, 0.5)
        ball((x + math.cos(a) * 0.3 * s, y + math.sin(a) * 0.3 * s, z + s * r.uniform(0.75, 1.15)), (q, q, q * 0.85), tone, leaf, seed + _, 0.35, 9, '#2f5a33')


def hut(x, y, z, s=1.0, turn=0.3):
    """A farmhouse with a thatched roof."""
    wall, roof, dark = linear('#e8d6b0'), linear('#b08a4c'), linear('#6b4a2c')
    plain = material('plain', 0.9, bump=0.4, scale=25)
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(s, 4)

    def box(a, b, c, taper=None):
        v = [(px, py, pz) for pz in (a[2], b[2]) for py in (a[1], b[1]) for px in (a[0], b[0])]
        if taper:
            v = [(px * (taper[0] if pz == b[2] else 1), py * (taper[1] if pz == b[2] else 1), pz) for px, py, pz in v]
        v = np.array([(m @ Vector(p))[:] for p in v])
        mesh('box', v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], np.tile(c, (8, 1)), plain, True)
    box((-0.7, -0.45, 0), (0.7, 0.45, 0.55), wall)
    box((-0.18, -0.47, 0), (0.18, -0.44, 0.42), dark)
    box((0.32, -0.47, 0.2), (0.56, -0.44, 0.42), dark)
    box((-0.95, -0.75, 0.5), (0.95, 0.75, 1.15), roof, (0.62, 0.06))
    box((-0.62, -0.09, 1.1), (0.62, 0.09, 1.22), dark)


def setup(transparent=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24 if QUICK else 96
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'METAL'
        p.get_devices()
        for d in p.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e:  # no graphics card: slower, same picture
        print('CPU', e)
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    # A bright sky, warmer towards the light: it is what the water mirrors.
    t = w.node_tree
    bg = t.nodes['Background']
    g, r, c = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeValToRGB')
    t.links.new(g.outputs['Incoming'], r.inputs['Vector'])
    c.color_ramp.elements[0].position, c.color_ramp.elements[0].color = 0.0, (0.35, 0.6, 0.85, 1)
    c.color_ramp.elements[1].position, c.color_ramp.elements[1].color = 0.9, (0.85, 0.92, 1, 1)
    q = t.nodes.new('ShaderNodeMath')
    q.operation = 'ABSOLUTE'
    t.links.new(r.outputs['Z'], q.inputs[0])
    t.links.new(q.outputs[0], c.inputs['Fac'])
    t.links.new(c.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.62
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy, sun.angle, sun.color = 2.7, 0.06, (1, 0.93, 0.8)
    o = bpy.data.objects.new('sun', sun)
    o.rotation_euler = Vector((0.75, -0.42, -1.0)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)


def camera(wide, high, px, py, scale):
    """Shows `wide` x `high` game pixels around the game point (px, py)."""
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('cam')
    cam.type, cam.ortho_scale = 'ORTHO', max(wide, high) / S
    cam.clip_end = 200
    o = bpy.data.objects.new('cam', cam)
    bpy.context.collection.objects.link(o)
    # Up on the screen is (0, 0.8, 0.6), towards the viewer (0, -0.6, 0.8).
    up, back, right = Vector((0, 0.8, 0.6)), Vector((0, -0.6, 0.8)), Vector((1, 0, 0))
    at = right * (px / S) + up * ((py - LOW) / S) + back * 40
    o.matrix_world = Matrix((right, up, back)).transposed().to_4x4()
    o.location = at
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = round(wide * scale), round(high * scale)
    sc.render.resolution_percentage = 100


def shoot(path):
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if sc.render.film_transparent else 'RGB'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def read(path):
    im = bpy.data.images.load(path, check_existing=False)
    im.colorspace_settings.name = 'Non-Color'
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], -1)
    bpy.data.images.remove(im)
    return a


def write(path, a):
    im = bpy.data.images.new('out', a.shape[1], a.shape[0], alpha=True)
    im.colorspace_settings.name = 'Non-Color'
    im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(a.astype(np.float32).ravel())
    im.file_format = 'PNG'
    im.filepath_raw = path
    im.save()
    bpy.data.images.remove(im)


FIELD, POND = (1.75, 0.82), (1.25, 0.72)


def oval(x, y, at, half):
    """1 on the rim of a field: a rounded, slightly squarish shape."""
    return (np.abs((x - at[0]) / half[0]) ** 2.6 + np.abs((y - at[1]) / half[1]) ** 2.6) ** (1 / 2.6)


def hill(n, m):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup()
    fine = 0.06 if QUICK else 0.032
    xs, ys = np.arange(-15, 15, fine), np.arange(-4, 16.5, fine)
    x, y = np.meshgrid(xs, ys)
    steps = [-2.6, -0.6] + m['steps'] + [m['steps'][-1] + 2, m['steps'][-1] + 3.6]
    shift = -2  # the added steps in front must not change the numbers of the others

    def base(a, b, width=0.1):
        z = np.zeros_like(a) - 2 * STEP
        for k, s in enumerate(steps):
            z += STEP * smooth(-width, width, b - edge(k + shift, s, a))
        return z
    z = base(x, y)
    lines = []
    for r in m['runs']:
        p = [list(q) for q in r['points']]
        if r['to'] == 'mouth':
            p.append([p[-1][0], -6])
        lines.append(p)
    d = np.full_like(x, 1e9)
    for p in lines:
        d = np.minimum(d, far(p, x, y))
    basins = [p for p in m['places'] if p['kind'] in ('fork', 'spring')]
    for p in basins:
        d = np.minimum(d, np.hypot(x - p['x'], y - p['y']) - (0.16 if p['kind'] == 'fork' else 0.3))
    flat = base(x, y, 0.02)
    front = np.full_like(x, 9.0)  # distance behind the nearest terrace edge
    under = np.full_like(x, 9.0)
    for k, s in enumerate(steps):
        e = y - edge(k + shift, s, x)
        front = np.where(e >= -0.02, np.minimum(front, np.abs(e)), front)
        under = np.where(e < 0.02, np.minimum(under, np.abs(e)), under)
    wall = smooth(0.14, 0.06, np.minimum(front, under))
    rough = noise(x, y, m['seed'])
    fineness = noise(x * 5, y * 5, m['seed'] + 1)
    # Grass, with the curved rows of young rice on the level parts.
    grass = mix(np.broadcast_to(linear('#8fae58'), x.shape + (3,)), np.broadcast_to(linear('#a8bb68'), x.shape + (3,)), np.clip(rough * 0.8 + 0.5, 0, 1))
    rows = 0.5 + 0.5 * np.sin(front * 2 * math.pi / 0.2)
    between = smooth(0.22, 0.32, front) * smooth(0.12, 0.3, under)
    planted = between * smooth(0.55, 0.8, d) * (np.clip(rough * 3 + 1.1, 0, 1))
    for p in m['places']:
        if p['kind'] in ('field', 'pond'):
            planted *= smooth(1.12, 1.3, oval(x, y, (p['x'], p['y']), FIELD if p['kind'] == 'field' else POND))
    for px, py in m['pads']:
        planted *= smooth(0.55, 0.75, np.hypot(x - px, y - py))
    col = mix(grass, np.broadcast_to(linear('#6d9543'), grass.shape), planted * smooth(0.35, 0.75, rows) * 0.75)
    col = mix(col, np.broadcast_to(linear('#aab07a'), grass.shape), planted * smooth(0.5, 0.1, rows) * 0.45)
    z = z + planted * rows * 0.05 + rough * 0.015
    # Some terraces far from the play stand under water and mirror the sky.
    pools = smooth(0.17, 0.24, noise(x * 0.5, y * 0.9, m['seed'] + 7) + 0.25 * smooth(6, 9, np.abs(x)) - 0.05) * smooth(0.24, 0.3, front) * smooth(0.18, 0.26, under) * smooth(0.75, 0.85, d) * (planted > 0.02)
    z = z - pools * 0.16
    # A raised, light rim along every terrace, an earthen wall below it.
    rim = smooth(0.2, 0.13, front) * smooth(0.0, 0.06, front)
    z = z + rim * 0.05
    col = mix(col, np.broadcast_to(linear('#c3cb86'), grass.shape), rim * 0.6)
    earth = mix(np.broadcast_to(linear('#9c7850'), grass.shape), np.broadcast_to(linear('#7d5e41'), grass.shape), np.clip(fineness + 0.5, 0, 1))
    col = mix(col, earth, wall)
    # Pads: round flat stones where a device can stand.
    for px, py in m['pads']:
        e = np.hypot(x - px, (y - py))
        top = base(np.array([[px]]), np.array([[py]]))[0, 0]
        z = np.where(e < 0.52, top + 0.07 * smooth(0.52, 0.46, e), z)
        col = mix(col, np.broadcast_to(linear('#cfc7b4'), grass.shape), smooth(0.52, 0.49, e))
        col = mix(col, np.broadcast_to(linear('#a89f8c'), grass.shape), smooth(0.03, 0.01, np.abs(e - 0.36)))
    # Fields and ponds: sunk, with a rim of earth.
    for p in m['places']:
        if p['kind'] not in ('field', 'pond'):
            continue
        half = FIELD if p['kind'] == 'field' else POND
        e = oval(x, y, (p['x'], p['y']), half)
        top = base(np.array([[p['x']]]), np.array([[p['y']]]))[0, 0]
        inside = smooth(1.16, 1.1, e)
        z = z * (1 - inside) + (top + 0.09) * inside
        low = smooth(1.02, 0.94, e)
        z = z - low * (0.2 if p['kind'] == 'field' else 0.34)
        stone = p['kind'] == 'pond'
        col = mix(col, np.broadcast_to(linear('#b3a78f' if stone else '#c08f57'), grass.shape) * (1 + 0.25 * fineness[..., None]), inside)
        col = mix(col, np.broadcast_to(linear('#8a8370' if stone else '#8c6440'), grass.shape) * (1 + 0.2 * fineness[..., None]), low)
        d = np.where(e < 0.97, 9, d)
    # Ditches: a bed between two rows of stones.
    bank = smooth(0.47, 0.41, d)
    stones = 0.5 + 0.5 * np.sin(x * 21 + 2 * np.sin(y * 9)) * np.sin(y * 21 + 2 * np.sin(x * 9))
    z = z + bank * 0.05 - smooth(0.33, 0.26, d) * 0.17
    col = mix(col, mix(np.broadcast_to(linear('#8e8676'), grass.shape), np.broadcast_to(linear('#cdc5b2'), grass.shape), stones), bank)
    col = mix(col, np.broadcast_to(linear('#94714c'), grass.shape) * (1 + 0.2 * fineness[..., None]), smooth(0.32, 0.26, d))
    grid(xs, ys, z, np.clip(col, 0, 1), material('earth', 0.95, bump=0.35, scale=14), 'land')
    tufts = pools * smooth(0.62, 0.9, rows) * (np.sin(x * 34 + 3 * np.sin(y * 7)) > -0.2)
    mirror = mix(np.broadcast_to(linear('#a9c6c4'), grass.shape), np.broadcast_to(linear('#7fa85a'), grass.shape), tufts * 0.9)
    grid(xs, ys, flat - 0.045 + tufts * 0.08, mirror, material('mirror', 0.2, spec=0.6), 'mirror', pools > 0.03)
    # What stands about: trees and huts at the rims, stones and bushes on the walls, never in the way.
    r = np.random.default_rng(m['seed'])

    def high(a, b):
        return float(base(np.array([[a]]), np.array([[b]]))[0, 0])

    def room(a, b):
        q = min(float(far(p, np.array([a]), np.array([b]))[0]) for p in lines)
        for p in m['places']:
            if p['kind'] in ('field', 'pond'):
                q = min(q, (float(oval(np.array([a]), np.array([b]), (p['x'], p['y']), FIELD)[0]) - 1) * 1.2)
        for u, v in m['pads']:
            q = min(q, math.hypot(a - u, b - v) - 0.5)
        return q
    got = 0
    for i in range(400):
        a = r.choice([-1, 1]) * r.uniform(8.6, 14) if i % 3 else r.uniform(-12, 12)
        b = r.uniform(-1, 14) if i % 3 else r.uniform(m['steps'][-1] + 1.2, 14.5)
        s = r.uniform(0.75, 1.25)
        if room(a, b) > 1.3 * s and room(a, b + 1.2) > 0.9 and got < 34:
            tree(a, b, high(a, b), s, i)
            got += 1
    for i in range(260):
        a, b = r.uniform(-14, 14), r.uniform(-2, 14)
        if room(a, b) < 0.55:
            continue
        if i % 2:
            ball((a, b, high(a, b)), (r.uniform(0.07, 0.2),) * 2 + (r.uniform(0.05, 0.14),), '#b3ad9f', material('stone', 0.9, bump=0.5), i, 0.25, 6)
        elif r.random() < 0.45:
            q = r.uniform(0.12, 0.26)
            ball((a, b, high(a, b) + 0.05), (q, q, q * 0.8), r.choice(['#7fae48', '#93b84f', '#6a9c44']), material('leaf', 0.95, bump=0.9, scale=9), i, 0.35, 7, '#3f6b35')
    for i in range(60):
        a, b = r.choice([-1, 1]) * r.uniform(6.5, 9), r.uniform(1, 11)
        if room(a, b) > 1.25 and room(a, b + 0.9) > 0.9:
            hut(a, b, high(a, b), 0.85, r.uniform(-0.4, 0.4))
            break
    camera(WIDE, HIGH, 0, 0, SCALE)
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(bpy.app.tempdir, 'wet.png')
    shoot(os.path.join(OUT, f'{n}.png'))
    # The same with water in every ditch; only the water is kept.
    wet = d < 0.35
    slope = np.hypot(*np.gradient(z, fine))
    level = z + 0.085 - 0.02 * (1 - smooth(0.3, 0.0, np.minimum(d, 0.3)))
    foam = np.clip(smooth(0.8, 2.2, slope) * 0.9 + smooth(0.2, 0.3, d) * 0.15, 0, 1)
    blue = mix(np.broadcast_to(linear('#2f9fc4'), grass.shape), np.broadcast_to(linear('#f2fbff'), grass.shape), foam)
    grid(xs, ys, level + 0.012 * noise(x * 6, y * 6, 5), blue, material('water', 0.16, spec=0.9, bump=0.25, scale=9), 'wet', wet)
    shoot(tmp)
    cut(n, m, read(tmp), lines, base)


def cut(n, m, a, lines, base):
    """Cuts the water into pieces. Every pixel belongs to the nearest cell."""
    spots, owner = [], []
    for r in m['runs']:
        spots += r['cells']
    spots += [[p['x'], p['y']] for p in m['places'] if p['kind'] in ('fork', 'spring')]
    h, w = a.shape[:2]
    X, Y = np.meshgrid((np.arange(w) + 0.5) / SCALE - WIDE / 2, (np.arange(h) + 0.5) / SCALE - HIGH / 2)
    # From the screen back to the hill: the height depends on y, so it is found by trying a few times.
    gx, gy = X / S, (Y - LOW) / S / 0.8
    for _ in range(12):
        gy = 0.5 * gy + 0.5 * ((Y - LOW) / S - 0.6 * (base(gx, gy) - 0.06)) / 0.8
    d = np.full_like(gx, 1e9)
    for p in lines:
        d = np.minimum(d, far(p, gx, gy))
    for p in m['places']:
        if p['kind'] in ('fork', 'spring'):
            d = np.minimum(d, np.hypot(gx - p['x'], gy - p['y']) - (0.16 if p['kind'] == 'fork' else 0.3))
        elif p['kind'] in ('field', 'pond'):
            d = np.where(oval(gx, gy, (p['x'], p['y']), FIELD if p['kind'] == 'field' else POND) < 1.0, 9, d)
    cover = smooth(0.32, 0.28, d)
    side = round(PIECE * SCALE)
    columns = 12
    rows = math.ceil(len(spots) / columns)
    out = np.zeros((rows * side, columns * side, 4), np.float32)
    near, who = np.full_like(gx, 1e9), np.zeros(gx.shape, int)
    for i, (sx, sy) in enumerate(spots):
        e = np.hypot(gx - sx, gy - sy) - (0.0 if i < len(spots) - sum(p['kind'] in ('fork', 'spring') for p in m['places']) else 0.12)
        who = np.where(e < near, i, who)
        near = np.minimum(near, e)
    for i, (sx, sy) in enumerate(spots):
        cx = (sx * S + WIDE / 2) * SCALE
        cy = (LOW + sy * S * 0.8 + float(base(np.array([[sx]]), np.array([[sy]]))[0, 0]) * S * 0.6 + HIGH / 2) * SCALE
        x0, y0 = round(cx - side / 2), round(cy - side / 2)
        ys, xs = np.arange(y0, y0 + side), np.arange(x0, x0 + side)
        ok = np.ix_((ys >= 0) & (ys < h), (xs >= 0) & (xs < w))
        yy, xx = np.clip(ys, 0, h - 1), np.clip(xs, 0, w - 1)
        mine = (who[np.ix_(yy, xx)] == i).astype(np.float32)
        # One pixel over the border, so that no line shows between two pieces.
        grown = mine.copy()
        grown[1:] = np.maximum(grown[1:], mine[:-1])
        grown[:, 1:] = np.maximum(grown[:, 1:], mine[:, :-1])
        alpha = cover[np.ix_(yy, xx)] * grown
        inside = np.zeros_like(alpha)
        inside[ok] = 1
        r, c = i // columns, i % columns
        tile = np.concatenate([a[np.ix_(yy, xx)][..., :3], (alpha * inside)[..., None]], 2)
        top = rows - 1 - r
        out[top * side:(top + 1) * side, c * side:(c + 1) * side] = tile
    write(os.path.join(OUT, f'w{n}.png'), out)
    print('CUT', n, len(spots), 'pieces', side)


if __name__ == '__main__':
    maps = json.load(open(os.path.join(HERE, 'hills.json')))
    for n in [int(a) for a in args if a.isdigit()] or range(1, len(maps) + 1):
        hill(n, maps[n - 1])
