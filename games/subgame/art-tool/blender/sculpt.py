"""Sculpting by numbers for Blender without a window.

A model is a list of round shapes (capsules, eggs, boxes) that melt into each other. The surface where their joined
distance is zero becomes a mesh; every shape gives its colour and its bone to the part of the surface it made.
Shade in the folds is worked out here and kept in the corner colours, so the game needs neither pictures nor lamps.

Coordinates are those of the game: metres, x to the side, y up, z to the front.
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


# Which side is a little lighter: 1 the front (+z), -1 the back, for things that are seen from behind.
FRONT = 1


def rgb(text):
    return np.array([int(text[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def turn(rx=0, ry=0, rz=0):
    """Rotation in degrees: about x first, then z, then y."""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    x = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return y @ z @ x


class Clay:
    """One lump: shapes that are added, holes that are cut, and what they are painted with."""

    def __init__(self):
        self.shapes = []
        self.holes = []
        self.cloths = []  # skirts below the hips: thin cloth of its own that does not grow into the legs

    def _add(self, fn, color, bone, k, low, high, color2=None, span=None):
        self.shapes.append(dict(fn=fn, color=rgb(color), color2=rgb(color2) if color2 else None, span=span, bone=bone, k=k, low=np.array(low, float), high=np.array(high, float)))
        return self

    def rod(self, a, b, ra, rb, color, bone, k=0.03, color2=None, flat=1.0):
        """A capsule from a to b with its own radius at each end; `flat` below 1 makes it thin from front to back."""
        a, b = np.array(a, float), np.array(b, float)
        s = np.array([1, 1, 1 / flat])

        def fn(p):
            q, u, v = p * s, a * s, b * s
            d = v - u
            t = np.clip(((q - u) @ d) / max(d @ d, 1e-9), 0, 1)
            return (np.linalg.norm(q - u - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)) * (flat if flat < 1 else 1)
        r = max(ra, rb)
        return self._add(fn, color, bone, k, np.minimum(a, b) - r, np.maximum(a, b) + r, color2, (a, b))

    def egg(self, at, size, color, bone, k=0.03, rot=None, color2=None):
        at, size = np.array(at, float), np.array(size, float)

        def fn(p):
            q = (p - at) @ rot if rot is not None else p - at
            a, b = np.linalg.norm(q / size, axis=1), np.linalg.norm(q / size ** 2, axis=1)
            return np.where(b > 1e-9, a * (a - 1) / np.maximum(b, 1e-9), -size.min())
        r = size.max()
        return self._add(fn, color, bone, k, at - r, at + r, color2, (at - [0, size[1], 0], at + [0, size[1], 0]))

    def box(self, at, half, color, bone, k=0.01, round=0.02, rot=None, color2=None):
        at, half = np.array(at, float), np.array(half, float)

        def fn(p):
            q = np.abs((p - at) @ rot if rot is not None else p - at) - half + round
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - round
        r = np.linalg.norm(half)
        return self._add(fn, color, bone, k, at - r, at + r, color2, (at - [0, half[1], 0], at + [0, half[1], 0]))

    def skirt(self, top, low, rt, rl, color, bone, k=0.02, ragged=0.05, flat=0.75, color2=None, seed=0, open=0.0):
        """Cloth hanging in folds from y `top` to y `low` with a torn hem. `open` leaves a gap in front."""
        if bone == 'hips':
            self.cloths.append(dict(top=top, low=low, rt=rt, rl=rl, color=rgb(color), color2=rgb(color2 or color), ragged=ragged, flat=flat, seed=seed, open=open))
            return self

        def fn(p):
            a = np.arctan2(p[:, 0], p[:, 2])
            t = np.clip((top - p[:, 1]) / (top - low), 0, 1)
            r = rt + (rl - rt) * t ** 1.2 + 0.022 * t * np.cos(a * 9 + seed)
            d = np.linalg.norm(np.stack([p[:, 0], p[:, 2] / flat], 1), axis=1) - r
            hem = low + ragged * (0.5 + 0.35 * np.sin(a * 7 + seed * 3) + 0.4 * np.sin(a * 13 + seed))
            d = np.maximum(d * 0.8, np.maximum(hem - p[:, 1], p[:, 1] - top))
            if open:
                d = np.maximum(d, open * t - np.abs(p[:, 0]) - np.where(p[:, 2] < 0, 9, 0))
            return d
        r = max(rt, rl) + 0.03
        return self._add(fn, color, bone, k, [-r, low, -r], [r, top, r], color2, (np.array([0, low, 0]), np.array([0, top, 0])))

    def hole(self, at, size, color, k=0.012, rot=None):
        """An egg cut out of everything; the surface inside takes this colour."""
        at, size = np.array(at, float), np.array(size, float)

        def fn(p):
            q = (p - at) @ rot if rot is not None else p - at
            a, b = np.linalg.norm(q / size, axis=1), np.linalg.norm(q / size ** 2, axis=1)
            return np.where(b > 1e-9, a * (a - 1) / np.maximum(b, 1e-9), -size.min())
        self.holes.append(dict(fn=fn, color=rgb(color), k=k))
        return self

    # ── the joined distance ──
    def field(self, p):
        d = np.full(len(p), 9.0)
        for s in self.shapes:
            near = np.all((p > s['low'] - 0.25) & (p < s['high'] + 0.25), axis=1)
            if not near.any():
                continue
            e, o, k = s['fn'](p[near]), d[near], s['k']
            h = np.maximum(k - np.abs(o - e), 0) / k
            d[near] = np.minimum(o, e) - h * h * k / 4
        for s in self.holes:
            e, k = -s['fn'](p), s['k']
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.maximum(d, e) + h * h * k / 4
        return d

    def slope(self, p):
        e = 0.0015
        g = np.stack([self.field(p + v) - self.field(p - v) for v in np.eye(3) * e], 1)
        return g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]

    def surface(self, step):
        """Points and squares of the surface (one point in every cell the surface passes through)."""
        low = np.min([s['low'] for s in self.shapes], axis=0) - step * 3
        high = np.max([s['high'] for s in self.shapes], axis=0) + step * 3
        n = np.ceil((high - low) / step).astype(int) + 1
        axes = [low[i] + step * np.arange(n[i]) for i in range(3)]
        v = np.empty(n)
        for i, x in enumerate(axes[0]):
            y, z = np.meshgrid(axes[1], axes[2], indexing='ij')
            v[i] = self.field(np.stack([np.full(y.size, x), y.ravel(), z.ravel()], 1)).reshape(n[1], n[2])
        s = v < 0
        c = np.zeros(n - 1, int)
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1):
                    c += s[a:n[0] - 1 + a, b:n[1] - 1 + b, d:n[2] - 1 + d]
        cells = np.argwhere((c > 0) & (c < 8))
        ids = np.full(n - 1, -1)
        ids[tuple(cells.T)] = np.arange(len(cells))
        pts = low + (cells + 0.5) * step
        for _ in range(5):
            f = np.clip(self.field(pts), -step, step)
            pts = pts - (f * 0.9)[:, None] * self.slope(pts)
        quads = []
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            lo = [slice(None)] * 3
            hi = [slice(None)] * 3
            lo[ax], hi[ax] = slice(0, -1), slice(1, None)
            a, b = s[tuple(lo)], s[tuple(hi)]
            e = np.argwhere(a != b)
            e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < n[u] - 1) & (e[:, w] < n[w] - 1)]
            du, dw = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]
            q = np.stack([ids[tuple((e - du - dw).T)], ids[tuple((e - dw).T)], ids[tuple(e.T)], ids[tuple((e - du).T)]], 1)
            out = a[tuple(e.T)]
            quads.append(np.where(out[:, None], q, q[:, ::-1]))
        return pts, np.concatenate(quads)

    def paint(self, p):
        """Colour and bones of points on the surface."""
        ds, cs = [], []
        for s in self.shapes:
            ds.append(s['fn'](p))
            c = np.repeat(s['color'][None], len(p), 0)
            if s['color2'] is not None:
                a, b = s['span']
                t = np.clip(((p - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)[:, None]
                c = s['color'] * (1 - t) + s['color2'] * t
            cs.append(c)
        ds, cs = np.array(ds), np.array(cs)
        best = ds.min(axis=0)
        w = np.exp(-np.minimum((ds - best) / 0.006, 40))
        color = (w[:, :, None] * cs).sum(0) / w.sum(0)[:, None]
        for h in self.holes:
            e = h['fn'](p)
            t = np.clip((0.007 - e) / 0.01, 0, 1)[:, None]
            color = color * (1 - t) + h['color'] * t
        names = sorted({s['bone'] for s in self.shapes})
        soft = np.exp(-np.minimum((ds - best) / 0.022, 40))
        bones = {n: sum(soft[i] for i, s in enumerate(self.shapes) if s['bone'] == n) for n in names}
        total = sum(bones.values())
        return color, {n: b / total for n, b in bones.items()}


def to_blender(p):
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)


def from_blender(p):
    return np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)


MATERIALS = {}


def material(name):
    """'wax' takes the corner colours and the colour of the place; names ending in '_shine' keep theirs in the dark."""
    if name not in MATERIALS:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        shader = n['Principled BSDF']
        shader.inputs['Roughness'].default_value = 0.75
        c = n.new('ShaderNodeVertexColor')
        c.layer_name = 'Col'
        l.new(c.outputs['Color'], shader.inputs['Base Color'])
        if name.endswith('_shine'):
            l.new(c.outputs['Color'], shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = 1
        MATERIALS[name] = m
    return MATERIALS[name]


def bake(clay, name, step=0.013, faces=5000, glow=False, light=None, noise=0.05, shade=0.8, fine=(), bend=None, care=0.45, crisp=False):
    """Turns clay into a Blender object. `light` is (point, colour, radius, strength): the flame it carries.
    `crisp` gives every face one colour, so that stripes and buttons have clean edges instead of running into each other.
    Parts moved by the bones in `fine` keep more of their detail; `bend` gives points their bones in place of the shapes."""
    pts, quads = clay.surface(step)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(to_blender(pts).tolist(), [], quads.tolist())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    count = len(quads) * 2
    if count > faces:
        bpy.context.view_layer.objects.active = ob
        mod = ob.modifiers.new('less', 'DECIMATE')
        mod.ratio = faces / count
        if fine:
            _, bones = clay.paint(pts)
            w = np.clip(sum(bones[b] for b in fine if b in bones), 0, 1)
            g = ob.vertex_groups.new(name='fine')
            for i in np.nonzero(w > 0.05)[0]:
                g.add([int(i)], float(w[i]), 'REPLACE')
            mod.vertex_group = 'fine'
            mod.invert_vertex_group = True
            mod.vertex_group_factor = care
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier='less')
        mesh = ob.data
        ob.vertex_groups.clear()
    mesh.validate()
    n = len(mesh.vertices)
    flat = np.empty(n * 3)
    mesh.vertices.foreach_get('co', flat)
    p = from_blender(flat.reshape(-1, 3))
    color, bones = clay.paint(p)
    plain = np.maximum(color, 0.004)
    if bend:
        bones = bend(p)
    normal = clay.slope(p)
    if not glow:
        # Folds are dark: how much of the sky over every point is hidden by the model itself.
        tree = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
        rng = np.random.default_rng(7)
        rays = rng.normal(size=(28, 3))
        rays /= np.linalg.norm(rays, axis=1)[:, None]
        nb, pb = to_blender(normal), to_blender(p)
        dark = np.zeros(n)
        for i in range(n):
            hid = 0.0
            for r in rays:
                d = r if r @ nb[i] > 0 else -r
                hit = tree.ray_cast(Vector(pb[i] + nb[i] * 0.006), Vector(d), 0.4)
                if hit[0] is not None:
                    hid += 1 - hit[3] / 0.4
            dark[i] = hid / len(rays)
        color = color * (1 - shade * np.clip(dark * 1.35, 0, 1))[:, None]
        # Brushed look: broad soft spots, lighter on top.
        f = sum(np.sin(p @ (rng.normal(size=3) * 14 / s) + rng.uniform(0, 6)) * s for s in (1, 0.6, 0.35))
        color = color * (1 + noise * f + 0.2 * normal[:, 1] + 0.1 * FRONT * normal[:, 2])[:, None]
        if light:
            at, tint, radius, power = light
            to = np.array(at) - p
            d = np.linalg.norm(to, axis=1)
            k = np.clip(1 - d / radius, 0, 1) ** 1.6 * (0.35 + 0.65 * np.clip((to / np.maximum(d, 1e-6)[:, None] * normal).sum(1), 0, 1)) * power
            color = color * (1 + k[:, None] * rgb(tint) * 0.8) + k[:, None] * rgb(tint) * 0.08
    if crisp:
        # The colour of the middle of each face times the shade of each corner.
        loops = np.empty(len(mesh.loops), int)
        mesh.loops.foreach_get('vertex_index', loops)
        owner = np.repeat(np.arange(len(mesh.polygons)), [len(f.vertices) for f in mesh.polygons])
        middle = np.array([np.mean(p[list(f.vertices)], axis=0) for f in mesh.polygons])
        light_of = (color / plain).mean(axis=1)
        color = clay.paint(middle)[0][owner] * light_of[loops][:, None]
    finish(ob, color, bones, 'eyes_shine' if glow else 'wax')
    return ob


def finish(ob, color, bones, stuff):
    """Puts corner colours, material and bone weights on a mesh."""
    mesh = ob.data
    n = len(color)
    color = linear(np.clip(color, 0, 1))
    layer = mesh.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT' if n == len(mesh.vertices) else 'CORNER')
    layer.data.foreach_set('color', np.concatenate([color, np.ones((n, 1))], 1).ravel())
    mesh.color_attributes.active_color = layer
    mesh.materials.append(material(stuff))
    for f in mesh.polygons:
        f.use_smooth = True
    # The four strongest bones of every point.
    if bones:
        names = list(bones)
        w = np.array([bones[b] for b in names])
        order = np.argsort(-w, axis=0)[:4]
        keep = np.zeros_like(w)
        np.put_along_axis(keep, order, np.take_along_axis(w, order, 0), 0)
        keep[keep < 0.02] = 0
        keep /= keep.sum(0)
        for b, row in zip(names, keep):
            g = ob.vertex_groups.new(name=b)
            for i in np.nonzero(row)[0]:
                g.add([int(i)], float(row[i]), 'REPLACE')


def drape(c, name, bend, light=None, rings=6, around=22):
    """One of the cloths of a lump: rings of points from the waist to a torn hem, closed below by a dark floor."""
    p, color, faces = [], [], []
    for i in range(rings + 1):
        for j in range(around):
            a = 2 * math.pi * j / around
            hem = c['low'] + c['ragged'] * (0.5 + 0.5 * math.sin(j * 2.4 + c['seed'] * 3))
            front = abs((a + math.pi) % (2 * math.pi) - math.pi)
            if c['open'] and front < 0.42:
                hem += (c['top'] - hem) * 0.62 * (1 - front / 0.42)
            t = i / rings
            fold = math.cos(j * math.pi * 0.76 + c['seed'])
            y = c['top'] + (hem - c['top']) * t
            u = (c['top'] - y) / (c['top'] - c['low'])
            r = c['rt'] + (c['rl'] - c['rt']) * u ** 0.9 + 0.09 * c['rl'] * u * fold
            p.append([math.sin(a) * r, y, math.cos(a) * r * c['flat']])
            lit = (0.74 + 0.2 * fold * u) * (1 - 0.22 * u) + 0.12 * math.cos(a) + 0.12
            color.append((c['color'] * (1 - u) + c['color2'] * u) * lit)
    for i in range(rings):
        for j in range(around):
            k = (j + 1) % around
            faces.append([i * around + j, (i + 1) * around + j, (i + 1) * around + k, i * around + k])
    n = len(p)
    for q in range((rings - 1) * around, rings * around):  # the floor hangs from the ring above the hem
        p.append([p[q][0] * 0.94, p[q][1], p[q][2] * 0.94])
        color.append(np.full(3, 0.035))
    p.append([0, c['low'] + (c['top'] - c['low']) * 0.45, 0])
    color.append(np.full(3, 0.02))
    for j in range(around):
        k = (j + 1) % around
        faces.append([n + j, n + around, n + k])
        faces.append([rings * around + j, n + j, n + k, rings * around + k])
    p, color = np.array(p), np.array(color)
    if light:
        at, tint, radius, power = light
        k = np.clip(1 - np.linalg.norm(np.array(at) - p, axis=1) / radius, 0, 1)[:, None] * power
        color = color * (1 + k * rgb(tint) * 0.8)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(to_blender(p).tolist(), [], faces)
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    finish(ob, color, bend(p), 'wax')
    return ob


def weld(objects):
    """Makes one object of several; the first keeps its name."""
    if len(objects) > 1:
        with bpy.context.temp_override(active_object=objects[0], object=objects[0], selected_objects=objects, selected_editable_objects=objects):
            bpy.ops.object.join()
    return objects[0]


# ── bones and motion ──
def skeleton(name, bones):
    """bones: name -> (parent, head, tail) in game coordinates."""
    data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for b, (parent, head, tail) in bones.items():
        e = data.edit_bones.new(b)
        e.head = to_blender(np.array([head], float))[0]
        e.tail = to_blender(np.array([tail], float))[0]
        e.roll = 0
        if parent:
            e.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in arm.pose.bones:
        b.rotation_mode = 'QUATERNION'
    return arm


def dress(arm, objects):
    for ob in objects:
        ob.parent = arm
        if not ob.vertex_groups:
            continue
        m = ob.modifiers.new('bones', 'ARMATURE')
        m.object = arm


FPS = 30


def motion(arm, name, frames, loop=False):
    """frames: [(second, {bone: dict(turn=(rx, ry, rz), move=(x, y, z), size=(x, y, z))})]. Turns are about the axes of
    the game, whatever way the bone lies: rx tips forward, ry turns, rz leans. What is not named rests."""
    act = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = act
    used = sorted({b for _, pose in frames for b in pose})
    basis = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    for second, pose in frames:
        for b in used:
            pb, want = arm.pose.bones[b], pose.get(b, {})
            rest = pb.bone.matrix_local.to_3x3()
            r = Matrix.Identity(3)
            # One turn, or several, one after the other.
            t = want.get('turn', (0, 0, 0))
            for one in t if isinstance(t, list) else [t]:
                r = Matrix(turn(*one).tolist()) @ r
            r = basis @ r @ basis.transposed()
            pb.rotation_quaternion = (rest.transposed() @ r @ rest).to_quaternion()
            pb.location = rest.transposed() @ (basis @ Vector(want.get('move', (0, 0, 0))))
            pb.scale = want.get('size', (1, 1, 1))
            at = 1 + second * FPS
            for path in ('rotation_quaternion', 'location', 'scale'):
                pb.keyframe_insert(path, frame=at)
    act.use_fake_user = True
    act.use_frame_range = True
    act.frame_start, act.frame_end = 1, 1 + frames[-1][0] * FPS
    if loop:
        act.use_cyclic = True
    return act


def save(path, true_time=False):
    # Keys are set at FPS, but a fresh Blender runs at 24, so clips come out 1.25 times as long as written.
    # The figures of the listed games were tuned that way: they keep it. New figures pass true_time=True.
    if true_time:
        bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = FPS, 1.0
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_animations=True, export_animation_mode='ACTIONS', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_normals=True, export_texcoords=False, export_materials='EXPORT', export_skins=True, export_influence_nb=4, export_force_sampling=True, export_frame_step=2, export_optimize_animation_size=True, export_def_bones=False)


# ── a picture to look at ──
def picture(path, arm=None, poses=(), views=(0, 90, 180), size=1.0, center=1.0, tile=330, front=0.0, high=1.2, cols=6):
    """Rows of the model: from three sides at rest, then one picture for every (motion, second) in poses."""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    shading = scene.display.shading
    shading.light, shading.color_type = 'FLAT', 'VERTEX'  # as the game draws it: no lamps
    shading.show_shadows = False
    shading.show_cavity = False
    scene.render.resolution_x = scene.render.resolution_y = tile
    scene.view_settings.view_transform = 'Standard'
    scene.render.film_transparent = False
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.color = (0.05, 0.05, 0.09)
    shading.background_type = 'WORLD'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = size
    scene.camera = cam
    shots = []

    def shoot(angle):
        a = math.radians(angle)
        eye = Vector((math.sin(a) * 9, -math.cos(a) * 9 - front, center + high))
        cam.location = eye
        cam.rotation_euler = (Vector((0, -front, center)) - eye).to_track_quat('-Z', 'Y').to_euler()
        f = f'{path}.{len(shots)}.png'
        scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f)
        px = np.empty(tile * tile * 4, np.float32)
        im.pixels.foreach_get(px)
        shots.append(px.reshape(tile, tile, 4)[::-1])
        bpy.data.images.remove(im)
        import os
        os.remove(f)
    if arm:
        arm.data.pose_position = 'REST'
    for v in views:
        shoot(v)
    if arm:
        arm.data.pose_position = 'POSE'
        for name, second, angle in poses:
            arm.animation_data.action = bpy.data.actions[name]
            t = 1 + second * FPS
            scene.frame_set(int(t), subframe=t % 1)
            shoot(angle)
    while len(shots) % cols:
        shots.append(np.zeros_like(shots[0]))
    rows = [np.concatenate(shots[i:i + cols], 1) for i in range(0, len(shots), cols)]
    whole = np.concatenate(rows, 0)[::-1]
    out = bpy.data.images.new('out', whole.shape[1], whole.shape[0])
    out.pixels.foreach_set(whole.astype(np.float32).ravel())
    out.filepath_raw = path
    out.file_format = 'PNG'
    out.save()
