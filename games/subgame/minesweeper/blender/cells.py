"""Paints every cell of the field, one picture each, 132 px: glazed tiles, the stone under them with its inlaid numbers,
flags and mines. All seen from straight above in the same light from the upper left, so that they join without a seam.

    Blender -b --factory-startup -P cells.py -- [names] [--quick] [--out folder]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
QUICK = '--quick' in args
OUT = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, '..', 'assets', 'img')
names = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--out')]
FONT = os.path.join(HERE, '../../../../.data/fonts/ofl/lilitaone/LilitaOne-Regular.ttf')
SIZE = 132

# Far apart in lightness as well as in hue, for people who see few colours.
DIGITS = {1: '#2f6fc4', 2: '#2f8a45', 3: '#c93a2b', 4: '#3a2f8c', 5: '#8c3a16', 6: '#12808c', 7: '#25222a', 8: '#7b7681'}


def linear(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c] + [1]


def material(color, rough=0.5, metal=0.0, coat=0.0, grain=0.0, scale=6.0):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = linear(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    if grain:
        n, r = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeMixRGB')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, 5
        r.blend_type = 'MULTIPLY'
        r.inputs['Fac'].default_value = grain
        r.inputs['Color1'].default_value = linear(color)
        t.links.new(n.outputs['Fac'], r.inputs['Color2'])
        t.links.new(r.outputs['Color'], b.inputs['Base Color'])
    return m


def slab(size, high, z, mat, round_=0.12, soft=0.07):
    """A square plate with round corners and a soft upper edge."""
    c = bpy.data.curves.new('c', 'CURVE')
    c.dimensions, c.fill_mode = '2D', 'BOTH'
    s = c.splines.new('POLY')
    pts, h = [], size / 2 - round_
    for k, (x, y) in enumerate([(h, h), (-h, h), (-h, -h), (h, -h)]):
        for i in range(9):
            a = math.pi / 2 * (k + i / 8)
            pts.append((x + round_ * math.cos(a), y + round_ * math.sin(a)))
    s.points.add(len(pts) - 1)
    for p, (x, y) in zip(s.points, pts):
        # The bevel grows outwards, so the outline is drawn that much smaller.
        p.co = (x * (size - 2 * soft) / size, y * (size - 2 * soft) / size, 0, 1)
    s.use_cyclic_u = True
    c.extrude, c.bevel_depth, c.bevel_resolution = high / 2 - soft, soft, 6
    o = bpy.data.objects.new('slab', c)
    o.location.z = z + high / 2
    c.materials.append(mat)
    bpy.context.collection.objects.link(o)
    return o


def ball(at, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=at)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    return o


def rod(a, b, r, mat, r2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=r if r2 is None else r2, depth=d.length, location=(a + b) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler())
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mat)


def stone(color='#ece2cc'):
    slab(1.02, 0.2, -0.2, material(color, 0.75, grain=0.10, scale=5), 0.01, 0.012)
    # A fine groove between two cells.
    for x, y, w, h in ((0, 0.5, 1.04, 0.022), (0, -0.5, 1.04, 0.022), (0.5, 0, 0.022, 1.04), (-0.5, 0, 0.022, 1.04)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0), scale=(w, h, 0.012))
        bpy.context.object.data.materials.append(material('#b8a78a', 0.9))


def glaze(color, shift):
    """Celadon with the fine cracks of old glaze."""
    m = material(color, 0.3, coat=0.7, grain=0.2, scale=2.2)
    t = m.node_tree
    b = t.nodes['Principled BSDF']
    was = b.inputs['Base Color'].links[0].from_socket
    at, v, r, x = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeTexVoronoi'), t.nodes.new('ShaderNodeValToRGB'), t.nodes.new('ShaderNodeMixRGB')
    k = t.nodes.new('ShaderNodeMapping')
    k.inputs['Location'].default_value = (shift, shift * 0.7, 0)
    v.feature = 'DISTANCE_TO_EDGE'
    v.inputs['Scale'].default_value = 5.5
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.62, 0.62, 0.62, 1), (1, 1, 1, 1)
    r.color_ramp.elements[1].position = 0.035
    x.blend_type = 'MULTIPLY'
    x.inputs['Fac'].default_value = 0.6
    t.links.new(at.outputs['Object'], k.inputs['Vector'])
    t.links.new(k.outputs['Vector'], v.inputs['Vector'])
    t.links.new(v.outputs['Distance'], r.inputs['Fac'])
    t.links.new(was, x.inputs['Color1'])
    t.links.new(r.outputs['Color'], x.inputs['Color2'])
    t.links.new(x.outputs['Color'], b.inputs['Base Color'])
    return m


def tile(color='#5f9479', down=0.0, shift=0.0):
    slab(1.02, 0.1, -0.2, material('#2b2018', 0.9), 0.01, 0.01)
    slab(0.95, 0.22 - down, -0.1, glaze(color, shift), 0.13, 0.085)


def letter(text, color, size=0.98, z=0.0, mat=None):
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.align_x, c.align_y = text, size, 'CENTER', 'CENTER'
    c.font = bpy.data.fonts.load(FONT)
    c.extrude, c.bevel_depth, c.bevel_resolution = 0.012, 0.012, 3
    c.materials.append(mat or material(color, 0.3, coat=0.4))
    o = bpy.data.objects.new('t', c)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    # Centred by what is seen, not by the line it stands on.
    b = [Vector(v) for v in o.bound_box]
    o.location = (-(min(v.x for v in b) + max(v.x for v in b)) / 2, -(min(v.y for v in b) + max(v.y for v in b)) / 2, z)


def flag(color='#d2452f', z=0.12):
    brass = material('#d9a94a', 0.28, 1.0)
    ball((-0.17, -0.3, z + 0.02), 0.075, brass)
    # Lies a little on its back, or from above one would see only its edge.
    rod((-0.17, -0.3, z + 0.05), (-0.17, 0.33, z + 0.17), 0.032, brass)
    ball((-0.17, 0.335, z + 0.17), 0.05, brass)
    n, m = 12, 8
    v, f = [], []
    for i in range(n + 1):
        for j in range(m + 1):
            u, w = i / n, j / m - 0.5
            v.append((-0.14 + 0.48 * u, 0.13 + w * 0.36 * (1 - u * 0.92), z + 0.17 + 0.035 * math.sin(u * 5.2) * (0.3 + u)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            f.append((a, a + m + 1, a + m + 2, a + 1))
    me = bpy.data.meshes.new('cloth')
    me.from_pydata(v, [], f)
    me.materials.append(material(color, 0.7))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('cloth', me)
    o.modifiers.new('s', 'SOLIDIFY').thickness = 0.012
    bpy.context.collection.objects.link(o)


def mine():
    iron, brass = material('#2a2d35', 0.34, 0.55, coat=0.3), material('#d9a94a', 0.28, 1.0)
    ball((0, 0, 0.12), 0.27, iron)
    for k in range(8):
        a = math.pi / 4 * k
        d = Vector((math.cos(a), math.sin(a), 0.12)).normalized()
        rod(Vector((0, 0, 0.12)) + d * 0.24, Vector((0, 0, 0.12)) + d * 0.375, 0.045, brass, 0.03)
    ball((0, 0, 0.385), 0.055, brass)


def cross():
    m = material('#c2301f', 0.35, coat=0.4)
    for s in (1, -1):
        rod((-0.36, -0.36 * s, 0.5), (0.36, 0.36 * s, 0.5), 0.05, m)


CELLS = {
    'tile1': lambda: tile(), 'tile2': lambda: tile('#64997e', 0, 3.1), 'tile3': lambda: tile('#5b9076', 0, 6.7), 'down': lambda: tile('#477660', 0.1), 'open': stone,
    **{'n%d' % n: (lambda n=n: (stone(), letter(str(n), DIGITS[n]))) for n in DIGITS},
    'flag': lambda: (tile(), flag()), 'query': lambda: (tile(), letter('?', '#f6ecd2', 0.8, 0.13)),
    'mine': lambda: (stone('#e2d6bd'), mine()), 'hit': lambda: (stone('#dd7a5c'), mine()), 'wrong': lambda: (stone('#e2d6bd'), mine(), cross()),
    # Without a ground, for the column and the menus.
    'ic-mine': mine, 'ic-flag': lambda: flag(z=0.0),
}


def shoot(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 32 if QUICK else 256
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.86, 0.92, 1, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.62
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy, sun.angle, sun.color = 2.3, 0.25, (1, 0.94, 0.84)
    o = bpy.data.objects.new('sun', sun)
    o.rotation_euler = Vector((0.7, -0.8, -1.15)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)
    # A window that the glaze mirrors.
    a = bpy.data.lights.new('win', 'AREA')
    a.energy, a.size = 14, 1.4
    o = bpy.data.objects.new('win', a)
    o.location = (-1.6, 1.9, 2.6)
    o.rotation_euler = (-Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)
    cam = bpy.data.cameras.new('cam')
    cam.type, cam.ortho_scale = 'ORTHO', 1
    o = bpy.data.objects.new('cam', cam)
    o.location = (0, 0, 5)
    bpy.context.collection.objects.link(o)
    sc.camera = o
    CELLS[name]()
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    bare = name.startswith('ic-')
    sc.render.film_transparent = bare
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA' if bare else 'RGB'
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)


for n in names or CELLS:
    shoot(n)
