"""The hall upstairs: tools for building, painting with light and saving, and the room itself.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P room.py -- [--quick]

Everything is lit once by Cycles and the light is kept in one picture per model, so the game draws it as it is.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, '../assets')
LOOK = os.path.join(here, '../../art-tool/build/p02c-look')
TEX = os.path.join(here, 'tex')


# ───────── tools ─────────

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    STUFF.clear()


STUFF = {}


class Stuff:
    """What a thing is made of: colour, how rough, whether it glows. `m` is the material."""

    def __init__(self, name, color, rough=0.6, metal=0.0, glow=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        self.m, self.t = m, m.node_tree
        self.b = self.t.nodes['Principled BSDF']
        self.b.inputs['Base Color'].default_value = (*color, 1)
        self.b.inputs['Roughness'].default_value = rough
        self.b.inputs['Metallic'].default_value = 0  # shine cannot be painted on, so metal is a colour here
        self.b.inputs['Specular IOR Level'].default_value = 0.0
        if glow:
            self.b.inputs['Emission Color'].default_value = (*color, 1)
            self.b.inputs['Emission Strength'].default_value = glow

    def color(self, socket):
        self.t.links.new(socket, self.b.inputs['Base Color'])
        return self

    def node(self, kind, **k):
        n = self.t.nodes.new(kind)
        for a, v in k.items():
            if hasattr(n, a):
                setattr(n, a, v)
            else:
                n.inputs[a.replace('_', ' ')].default_value = v
        return n

    def link(self, a, b):
        self.t.links.new(a, b)


def plain(name, color, rough=0.6):
    return Stuff(name, color, rough)


def metal(name, color, rough=0.3):
    """Brass and steel: bright where they look up or sideways into the light."""
    s = Stuff(name, color, rough)
    lw = s.node('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    geo, sep = s.node('ShaderNodeNewGeometry'), s.node('ShaderNodeSeparateXYZ')
    s.link(geo.outputs['Normal'], sep.inputs[0])
    ramp = s.node('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.0, 1.0
    e[0].color, e[1].color = (*[c * 0.35 for c in color], 1), (*[min(1, c * 1.5 + 0.12) for c in color], 1)
    mid = ramp.color_ramp.elements.new(0.55)
    mid.color = (*[c * 0.8 for c in color], 1)
    mr = s.node('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -1
    s.link(sep.outputs['Z'], mr.inputs['Value'])
    s.link(mr.outputs['Result'], ramp.inputs['Fac'])
    return s.color(ramp.outputs['Color'])


def wood(name, light, dark, grain=6, along=None, planks=None, gloss=0.4):
    """Grain that runs along x, y or z of the thing (guessed by the longest side when None)."""
    s = Stuff(name, light, gloss)
    s.grain = (light, dark, grain, planks)
    co = s.node('ShaderNodeTexCoord')
    mp = s.node('ShaderNodeMapping')
    st = {'x': (0.12, 1, 1), 'y': (1, 0.12, 1), 'z': (1, 1, 0.12)}[along or 'x']
    mp.inputs['Scale'].default_value = tuple(v * grain for v in st)
    s.link(co.outputs['Object'], mp.inputs['Vector'])
    n1 = s.node('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value, n1.inputs['Detail'].default_value, n1.inputs['Distortion'].default_value = 2.2, 7, 0.9
    s.link(mp.outputs['Vector'], n1.inputs['Vector'])
    w = s.node('ShaderNodeTexWave')
    w.wave_type, w.bands_direction = 'BANDS', 'Y' if (along or 'x') != 'y' else 'X'
    w.inputs['Scale'].default_value, w.inputs['Distortion'].default_value, w.inputs['Detail'].default_value = 0.9, 7.5, 3
    s.link(mp.outputs['Vector'], w.inputs['Vector'])
    mix = s.node('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = 0.4
    s.link(w.outputs['Fac'], mix.inputs[0])
    half = s.node('ShaderNodeMath')
    half.operation = 'MULTIPLY'
    half.inputs[1].default_value = 0.72
    s.link(n1.outputs['Fac'], half.inputs[0])
    s.link(half.outputs[0], mix.inputs[2])
    r = s.node('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.22, 0.8
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    s.link(mix.outputs[0], r.inputs['Fac'])
    out = r.outputs['Color']
    if planks:
        b = s.node('ShaderNodeTexBrick')
        b.inputs['Scale'].default_value = 1
        b.inputs['Brick Width'].default_value, b.inputs['Row Height'].default_value, b.inputs['Mortar Size'].default_value = planks[0], planks[1], 0.0035
        b.inputs['Color1'].default_value, b.inputs['Color2'].default_value, b.inputs['Mortar'].default_value = (0.75, 0.75, 0.75, 1), (1.25, 1.2, 1.15, 1), (0.1, 0.08, 0.07, 1)
        s.link(co.outputs['Object'], b.inputs['Vector'])
        m = s.node('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
        m.inputs[0].default_value = 1
        s.link(out, m.inputs[6])
        s.link(b.outputs['Color'], m.inputs[7])
        out = m.outputs[2]
    return s.color(out)


def cloth(name):
    """White here: the light is baked once and dyed afterwards."""
    s = Stuff(name, (0.8, 0.8, 0.8), 1)
    co, n, n2 = s.node('ShaderNodeTexCoord'), s.node('ShaderNodeTexNoise'), s.node('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 420, 2
    n2.inputs['Scale'].default_value, n2.inputs['Detail'].default_value = 5, 4
    s.link(co.outputs['Object'], n.inputs['Vector'])
    s.link(co.outputs['Object'], n2.inputs['Vector'])
    add = s.node('ShaderNodeMath')
    add.operation = 'ADD'
    s.link(n.outputs['Fac'], add.inputs[0])
    s.link(n2.outputs['Fac'], add.inputs[1])
    mr = s.node('ShaderNodeMapRange')
    for k, v in (('From Min', 0.6), ('From Max', 1.4), ('To Min', 0.66), ('To Max', 0.94)):
        mr.inputs[k].default_value = v
    s.link(add.outputs[0], mr.inputs['Value'])
    return s.color(mr.outputs['Result'])


def new(name, verts, faces, stuff, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(stuff.m)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    return ob


def active(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def box(at, size, stuff, bevel=0.0, segments=2, hollow=False, cut=None, turn=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=segments, affect='EDGES', profile=0.5, clamp_overlap=True)
    if hollow:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('box')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('box', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(stuff.m)
    ob.location = at
    ob.rotation_euler.z = math.radians(turn)
    return boolean(ob, cut) if cut else ob


def boolean(ob, cutters):
    active(ob)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for c in cutters:
        if not c.data.materials:
            c.data.materials.append(ob.data.materials[0])
        m = ob.modifiers.new('cut', 'BOOLEAN')
        m.operation, m.object, m.solver = 'DIFFERENCE', c, 'EXACT'
        active(ob)
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c)
    return ob


def lathe(profile, sides, stuff, inside=False, at=(0, 0, 0), squash=1.0):
    v, f, rings = [], [], []
    for r, z in profile:
        if r < 1e-5:
            rings.append([len(v)])
            v.append((0, 0, z))
        else:
            rings.append(list(range(len(v), len(v) + sides)))
            v += [(math.cos(a / sides * 2 * math.pi) * r, math.sin(a / sides * 2 * math.pi) * r * squash, z) for a in range(sides)]
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            q = list(dict.fromkeys(q))
            f.append(q if not inside else q[::-1])
    me = bpy.data.meshes.new('turned')
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new('turned', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(stuff.m)
    for p in me.polygons:
        p.use_smooth = True
    ob.location = at
    return ob


def extrude(points, r, stuff, sides=8, closed=False, flat=1.0):
    """A round bar along points; `flat` presses it down."""
    p, n = [Vector(q) for q in points], len(points)
    v, f = [], []
    for i in range(n):
        d = (p[(i + 1) % n] - p[i - 1]) if closed else (p[min(i + 1, n - 1)] - p[max(i - 1, 0)])
        d.normalize()
        side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
        up = side.cross(d)
        for k in range(sides):
            a = k / sides * 2 * math.pi
            v.append(tuple(p[i] + side * math.cos(a) * r + up * math.sin(a) * r * flat))
    for i in range(n if closed else n - 1):
        for k in range(sides):
            a, b = i * sides, ((i + 1) % n) * sides
            f.append((a + k, a + (k + 1) % sides, b + (k + 1) % sides, b + k))
    if not closed:
        f += [tuple(range(sides))[::-1], tuple((n - 1) * sides + k for k in range(sides))]
    return new('bar', v, f, stuff, smooth=True)


def join(obs, name):
    for o in obs:
        active(o)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = obs[0].data.name = name
    return obs[0]


def add_lamps(power=1.0):
    """The three shades over the table, a little of the room, and the night outside."""
    for x in (-0.8, 0, 0.8):
        l = bpy.data.lights.new('shade', 'AREA')
        l.shape, l.size, l.energy, l.color = 'DISK', 0.34, 15 * power, (1, 0.83, 0.6)
        o = bpy.data.objects.new('shade', l)
        o.location = (x, 0, 0.995)
        bpy.context.scene.collection.objects.link(o)
    # Lamps on the walls, and the soft glow they throw back from the ceiling.
    for x, y, z, e in ((-4.0, -1.5, 1.05, 9), (-4.0, 1.5, 1.05, 9), (4.0, -1.5, 1.05, 9), (4.0, 1.5, 1.05, 9), (-1.7, 2.95, 1.35, 8), (1.7, 2.95, 1.35, 8)):
        l = bpy.data.lights.new('wall', 'POINT')
        l.energy, l.color, l.shadow_soft_size = e * power, (1, 0.72, 0.42), 0.09
        o = bpy.data.objects.new('wall', l)
        o.location = (x, y, z)
        bpy.context.scene.collection.objects.link(o)
    l = bpy.data.lights.new('fill', 'AREA')
    l.shape, l.size, l.size_y, l.energy, l.color = 'RECTANGLE', 6.5, 4.5, 34 * power, (1, 0.8, 0.62)
    o = bpy.data.objects.new('fill', l)
    o.location = (0, 0, 2.25)
    bpy.context.scene.collection.objects.link(o)
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.16, 0.2, 0.34, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.25


def curve(x, exposure=1.0):
    """From light to screen: bright places bend over softly instead of burning out."""
    x = np.clip(x * exposure, 0, None)
    lum = np.maximum(x.max(-1, keepdims=True), 1e-6)
    y = lum * (1 + lum / 3.2) / (1 + lum)
    x = x / lum * y
    x = x + np.clip(y - 0.7, 0, None) * 0.35 * (y - x)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, 1) ** (1 / 2.4) - 0.055)


def bake(ob, size, samples, name, flat=None, white=False, margin=6, angle=60):
    """Unfold the thing and paint its light on it. `flat` lays it out as seen from above."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'
    p.get_devices()
    for d in p.devices:
        d.use = True
    sc.cycles.device, sc.cycles.samples, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling = 'GPU', samples, 6, False
    me = ob.data
    # 'own' places the pictures and is still needed while the light is painted.
    for n in [l.name for l in me.uv_layers if l.name != 'own']:
        me.uv_layers.remove(me.uv_layers[n])
    me.uv_layers.new(name='light')
    uv = me.uv_layers['light']
    me.uv_layers.active, uv.active_render = uv, True
    active(ob)
    if flat:
        for l in me.loops:
            c = me.vertices[l.vertex_index].co
            uv.data[l.index].uv = (0.5 + c.x / flat[0] / 2, 0.5 + c.y / flat[1] / 2)
        # What lies under the nose of a cushion would share its place with the top: it gets the margin outside.
        for p in me.polygons:
            if p.normal.z < -0.05 or (abs(p.normal.z) < 0.3 and p.center.z < 0.03 and p.center.z > 0.005):
                for i in p.loop_indices:
                    c = me.vertices[me.loops[i].vertex_index].co
                    long_side = abs(p.normal.y) > abs(p.normal.x)
                    x, y = (c.x, math.copysign(flat[2] + 0.006 + 0.03 - c.z, c.y)) if long_side else (math.copysign(flat[3] + 0.006 + 0.03 - c.z, c.x), c.y)
                    uv.data[i].uv = (0.5 + x / flat[0] / 2, 0.5 + y / flat[1] / 2)
    else:
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin / size[0] / 2, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
    im = bpy.data.images.new(name, *size, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    for m in me.materials:
        n = m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image = im
        m.node_tree.nodes.active = n
        n.select = True
    sc.render.bake.margin = margin
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True
    active(ob)
    bpy.ops.object.bake(type='COMBINED', pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE', 'COLOR'}, use_clear=True, margin=margin)
    a = np.empty(size[0] * size[1] * 4, 'f')
    im.pixels.foreach_get(a)
    a = a.reshape(size[1], size[0], 4)[..., :3]
    if 'own' in me.uv_layers:
        me.uv_layers.remove(me.uv_layers['own'])
    if white:
        return a / 0.8
    paint(ob, a, name)
    return a


def paint(ob, light, name, exposure=1.0):
    """Give the thing one material that shows this picture, unlit."""
    h, w = light.shape[:2]
    im = bpy.data.images.new(name, w, h)
    px = np.ones((h, w, 4), 'f')
    px[..., :3] = curve(light, exposure)
    im.pixels.foreach_set(px.ravel())
    os.makedirs(LOOK, exist_ok=True)
    path = os.path.join(LOOK, name + '.png')
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    im = bpy.data.images.load(path, check_existing=False)
    m = bpy.data.materials.new(name + '_shine')
    m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = im
    m.node_tree.links.new(t.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    ob.data.materials.clear()
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.material_index = 0


def export(obs, name, quality=85):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
        o.data.calc_loop_triangles()
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_normals=True, export_texcoords=True, export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=quality, export_image_quality=quality, export_vertex_color='NONE', export_apply=True)
    print('MADE', name, sum(len(o.data.loop_triangles) for o in obs), 'triangles', os.path.getsize(os.path.join(OUT, name + '.glb')) // 1024, 'KB')


def look(obs, name, views, size=(960, 540)):
    """Pictures of the painted thing, as the game shows it: no lamps."""
    sc = bpy.context.scene
    keep = set(obs)
    for o in bpy.data.objects:
        o.hide_render = o not in keep
    sc.render.engine = 'BLENDER_WORKBENCH'
    s = sc.display.shading
    s.light, s.color_type, s.show_shadows, s.show_cavity, s.show_object_outline = 'FLAT', 'TEXTURE', False, False, False
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = size
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.angle, cam.data.clip_start = math.radians(62), 0.01
    for i, (eye, at) in enumerate(views):
        cam.location = eye
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(LOOK, f'{name}-{i}.png')
        bpy.ops.render.render(write_still=True)


# ───────── the room ─────────
X, Y, LOW, HIGH = 4.2, 3.2, -0.79, 2.4


def picture(name, at, size, turn, frame=None, glow=0.0, spare=(0.1, 0.12, 0.16), lie=False):
    """A picture on the wall (turn: where it looks, 0 is towards -y) or lying on the floor. Without its file a plain colour."""
    path = os.path.join(TEX, name + '.png')
    s = Stuff('pic-' + name, spare, 0.9)
    if os.path.exists(path):
        t = s.node('ShaderNodeTexImage')
        t.image = bpy.data.images.load(path)
        uv = s.node('ShaderNodeUVMap')
        uv.uv_map = 'own'
        s.link(uv.outputs[0], t.inputs[0])
        s.color(t.outputs['Color'])
        if glow:
            s.link(t.outputs['Color'], s.b.inputs['Emission Color'])
    if glow:
        if not os.path.exists(path):
            s.b.inputs['Emission Color'].default_value = (*spare, 1)
        s.b.inputs['Emission Strength'].default_value = glow
    w, h = size[0] / 2, size[1] / 2
    v = [(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)] if lie else [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='own')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = q
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(s.m)
    ob.location, ob.rotation_euler.z = at, math.radians(turn)
    out = [ob]
    if frame:
        a, t = math.radians(turn), 0.05
        for dx, dz, sx, sz in ((0, h + t / 2, 2 * w + 2 * t, t), (0, -h - t / 2, 2 * w + 2 * t, t), (w + t / 2, 0, t, 2 * h), (-w - t / 2, 0, t, 2 * h)):
            out.append(box((at[0] + math.cos(a) * dx, at[1] + math.sin(a) * dx, at[2] + dz), (sx, 0.05, sz), frame, bevel=0.008, turn=turn))
    return out


def stripes(name, a, b, wide):
    """Wallpaper: broad stripes with a small figure, unless tex/wallpaper.png is there."""
    s = Stuff(name, a, 0.9)
    co, sep = s.node('ShaderNodeTexCoord'), s.node('ShaderNodeSeparateXYZ')
    s.link(co.outputs['Object'], sep.inputs[0])
    path = os.path.join(TEX, 'wallpaper.png')
    add = s.node('ShaderNodeMath')
    add.operation = 'ADD'
    s.link(sep.outputs['X'], add.inputs[0])
    s.link(sep.outputs['Y'], add.inputs[1])
    if os.path.exists(path):
        com, t = s.node('ShaderNodeCombineXYZ'), s.node('ShaderNodeTexImage')
        t.image = bpy.data.images.load(path)
        for n, o in ((0, add.outputs[0]), (1, sep.outputs['Z'])):
            m = s.node('ShaderNodeMath')
            m.operation = 'DIVIDE'
            m.inputs[1].default_value = wide
            s.link(o, m.inputs[0])
            s.link(m.outputs[0], com.inputs[n])
        s.link(com.outputs[0], t.inputs[0])
        return s.color(t.outputs['Color'])
    m = s.node('ShaderNodeMath')
    m.operation = 'PINGPONG'
    m.inputs[1].default_value = wide / 4
    s.link(add.outputs[0], m.inputs[0])
    g = s.node('ShaderNodeMath')
    g.operation = 'GREATER_THAN'
    g.inputs[1].default_value = wide / 8
    s.link(m.outputs[0], g.inputs[0])
    mix = s.node('ShaderNodeMix', data_type='RGBA')
    mix.inputs[6].default_value, mix.inputs[7].default_value = (*a, 1), (*b, 1)
    s.link(g.outputs[0], mix.inputs[0])
    return s.color(mix.outputs[2])


def shell():
    oak = wood('oak', (0.17, 0.066, 0.026), (0.07, 0.022, 0.01), 5, 'z')
    rail = wood('rail', (0.16, 0.06, 0.024), (0.06, 0.02, 0.009), 5, 'x')
    boards = wood('boards', (0.20, 0.092, 0.042), (0.095, 0.036, 0.016), 3.2, 'x', planks=(1.6, 0.13))
    paper, plaster = stripes('paper', (0.036, 0.085, 0.075), (0.048, 0.108, 0.094), 0.62), Stuff('plaster', (0.36, 0.29, 0.2), 0.9)
    out = [box((0, 0, LOW - 0.05), (2 * X, 2 * Y, 0.1), boards), box((0, 0, HIGH + 0.05), (2 * X, 2 * Y, 0.1), plaster)]
    for x in (-2.8, -1.4, 0, 1.4, 2.8):
        out.append(box((x, 0, HIGH - 0.07), (0.16, 2 * Y, 0.14), oak, bevel=0.012))
    for s in (-1, 1):
        out += [box((s * (X + 0.05), 0, 0.8), (0.1, 2 * Y, 3.3), paper), box((0, s * (Y + 0.05), 0.8), (2 * X, 0.1, 3.3), paper)]
        # Panels of oak up to the height of the table and a little more.
        for size, z, deep in ((0.86, LOW + 0.43, 0.03), (0.16, LOW + 0.08, 0.055), (0.06, LOW + 0.9, 0.07), (0.12, HIGH - 0.06, 0.09), (0.05, HIGH - 0.15, 0.05)):
            out += [box((s * (X - deep / 2), 0, z), (deep, 2 * Y, size), rail, bevel=0.008), box((0, s * (Y - deep / 2), z), (2 * X, deep, size), rail, bevel=0.008)]
        for i in range(-9, 10):
            out.append(box((i * 0.44, s * (Y - 0.035), LOW + 0.5), (0.07, 0.03, 0.7), oak, bevel=0.008))
        for i in range(-7, 8):
            out.append(box((s * (X - 0.035), i * 0.44, LOW + 0.5), (0.03, 0.07, 0.7), oak, bevel=0.008))
    out += picture('rug', (0, 0, LOW + 0.012), (4.5, 3.1), 0, lie=True, spare=(0.12, 0.022, 0.022))
    return out


def things():
    oak, dark = wood('oak2', (0.18, 0.07, 0.028), (0.07, 0.024, 0.011), 6, 'x'), wood('dark2', (0.09, 0.03, 0.014), (0.035, 0.011, 0.006), 6, 'x')
    brass, steel, hide, hide2 = metal('brass2', (0.75, 0.46, 0.15)), metal('steel2', (0.5, 0.52, 0.56)), Stuff('hide2', (0.2, 0.045, 0.022), 0.5), Stuff('hide3', (0.13, 0.028, 0.015), 0.5)
    glow, cream, green, red, black = Stuff('glow', (1, 0.72, 0.4), 0.5, glow=2.6), Stuff('cream', (0.6, 0.52, 0.4), 0.8), Stuff('leaf', (0.03, 0.12, 0.04), 0.8), Stuff('red', (0.3, 0.02, 0.025), 0.8), Stuff('black2', (0.012, 0.011, 0.012), 0.6)
    curtain = Stuff('curtain', (0.17, 0.02, 0.03), 0.95)
    out = []
    # South, in the game's far side when one looks along +z: two tall windows on the street, night and rain.
    for n, x in enumerate((-1.9, 1.9)):
        out += picture(f'window{n}', (x, -Y + 0.02, 0.82), (1.25, 2.0), 180, glow=0.85, spare=(0.02, 0.035, 0.09))
        for dx in (-0.66, 0, 0.66):
            out.append(box((x + dx, -Y + 0.05, 0.82), (0.05 if dx == 0 else 0.09, 0.08, 2.1), oak, bevel=0.006))
        for z in (-0.2, 0.62, 1.2, 1.86):
            out.append(box((x, -Y + 0.05, z), (1.4, 0.075, 0.05 if 0 < z < 1.5 else 0.1), oak, bevel=0.006))
        out.append(box((x, -Y + 0.1, -0.23), (1.5, 0.24, 0.04), oak, bevel=0.01))
        out.append(extrude([(x - 1.05, -Y + 0.16, 2.06), (x + 1.05, -Y + 0.16, 2.06)], 0.018, brass))
        for s in (-1, 1):
            v, f, k = [], [], 26
            for i in range(k + 1):
                u = i / k
                for z in (2.04, 1.0, 0.1, LOW + 0.04):
                    pull = 1 if z > 1.5 else 0.62 if 0 < z < 0.5 else 0.8
                    v.append((x + s * (0.98 - u * 0.36 * pull), -Y + 0.16 + 0.035 * math.sin(u * 34) * pull, z))
            for i in range(k):
                for j in range(3):
                    f.append((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4))
            c = new('curtain', v, f, curtain, smooth=True)
            m = c.modifiers.new('t', 'SOLIDIFY')
            m.thickness = 0.012
            active(c)
            bpy.ops.object.modifier_apply(modifier='t')
            out.append(c)
    # Between them the board for the score, with its brass hands.
    out += picture('board', (0, -Y + 0.05, 0.95), (1.3, 0.8), 180, frame=oak, spare=(0.015, 0.03, 0.026))
    out.append(box((0, -Y + 0.12, 0.47), (1.3, 0.1, 0.03), oak, bevel=0.006))
    for i, x in enumerate((-0.5, -0.38, 0.3)):
        out.append(box((x, -Y + 0.13, 0.497), (0.024, 0.024, 0.024), Stuff('chalk%d' % i, (0.03, 0.16, 0.36), 0.9), bevel=0.003, turn=i * 25))
    # North: the bar.
    out.append(box((0, Y - 0.85, LOW + 0.52), (3.6, 0.5, 1.04), dark, bevel=0.012))
    out.append(box((0, Y - 0.85, LOW + 1.07), (3.76, 0.66, 0.06), oak, bevel=0.02, segments=3))
    out.append(extrude([(-1.7, Y - 1.18, LOW + 0.2), (1.7, Y - 1.18, LOW + 0.2)], 0.02, brass))
    for i in range(-3, 4):
        out.append(box((i * 0.5, Y - 1.105, LOW + 0.55), (0.42, 0.02, 0.72), oak, bevel=0.012))
    for z in (0.62, 1.05, 1.48):
        out.append(box((0, Y - 0.14, z), (3.0, 0.24, 0.035), oak, bevel=0.006))
    for x in (-1.5, 1.5):
        out.append(box((x, Y - 0.14, 1.0), (0.06, 0.26, 1.7), dark, bevel=0.008))
    out.append(box((0, Y - 0.14, 1.88), (3.2, 0.3, 0.1), dark, bevel=0.015))
    out += picture('mirror', (0, Y - 0.02, 1.05), (2.9, 0.95), 0, glow=0.25, spare=(0.20, 0.15, 0.09))
    rnd = np.random.default_rng(4)
    tints = [(0.24, 0.10, 0.02), (0.02, 0.12, 0.05), (0.35, 0.22, 0.05), (0.18, 0.02, 0.02), (0.05, 0.09, 0.16), (0.42, 0.36, 0.26)]
    liquor = [Stuff(f'liquor{i}', c, 0.2, glow=0.35) for i, c in enumerate(tints)]
    for z in (0.64, 1.07, 1.5):
        x = -1.38
        while x < 1.4:
            r, h, s = rnd.uniform(0.028, 0.042), rnd.uniform(0.2, 0.29), liquor[rnd.integers(6)]
            out.append(lathe([(0, z), (r, z), (r, z + h * 0.6), (r * 0.42, z + h * 0.76), (r * 0.38, z + h), (0, z + h)], 9, s, at=(x, Y - 0.14 + rnd.uniform(-0.03, 0.03), 0)))
            out.append(lathe([(r * 1.03, z + h * 0.16), (r * 1.03, z + h * 0.44)], 9, cream, at=out[-1].location))
            x += rnd.uniform(0.085, 0.17)
    for x in (-1.25, -0.42, 0.42, 1.25):
        at = (x, Y - 1.55, 0)
        out += [lathe([(0.17, LOW), (0.17, LOW + 0.02), (0.03, LOW + 0.05), (0.025, LOW + 0.66), (0.05, LOW + 0.68)], 16, brass, at=at), lathe([(0, LOW + 0.67), (0.17, LOW + 0.68), (0.19, LOW + 0.72), (0.18, LOW + 0.76), (0, LOW + 0.78)], 18, hide, at=at), extrude([(x + 0.13 * math.cos(a / 14 * 6.2832), Y - 1.55 + 0.13 * math.sin(a / 14 * 6.2832), LOW + 0.24) for a in range(14)], 0.009, brass, sides=6, closed=True)]
    for x, h in ((-1.6, 0.0), (1.15, 0.0)):
        out.append(lathe([(0, LOW + 1.1), (0.035, LOW + 1.1), (0.04, LOW + 1.2), (0.036, LOW + 1.2), (0.03, LOW + 1.12), (0, LOW + 1.12)], 14, liquor[2 if x < 0 else 0], at=(x, Y - 0.95, 0)))
    # West: the door, the cues in their rack, the clock.
    out.append(box((-X + 0.05, -1.95, LOW + 1.04), (0.06, 0.95, 2.08), oak, bevel=0.01))
    for z, h in ((LOW + 0.5, 0.7), (LOW + 1.42, 0.92)):
        for y in (-2.16, -1.74):
            out.append(box((-X + 0.085, y, z), (0.02, 0.32, h), dark, bevel=0.012))
    out += [box((-X + 0.06, -1.95 + s * 0.53, LOW + 1.05), (0.1, 0.1, 2.2), dark, bevel=0.01) for s in (-1, 1)] + [box((-X + 0.06, -1.95, LOW + 2.18), (0.12, 1.24, 0.12), dark, bevel=0.012)]
    out.append(lathe([(0, 0), (0.032, 0.0), (0.036, 0.03), (0.02, 0.045), (0, 0.05)], 12, brass, at=(-X + 0.14, -1.6, LOW + 1.0)))
    out += [box((-X + 0.08, 0, z), (0.12, 1.3, 0.1), oak, bevel=0.015) for z in (LOW + 0.35, LOW + 1.35)] + [box((-X + 0.06, 0, LOW + 0.85), (0.05, 1.3, 1.1), dark, bevel=0.01)]
    for i in range(7):
        y, c = -0.54 + i * 0.18, [hide, black, green, hide2, cream, black, red][i]
        if i == 2:
            continue
        out.append(lathe([(0.015, LOW + 0.4), (0.0145, LOW + 0.72), (0.0105, LOW + 1.15), (0.0065, LOW + 1.84), (0.0, LOW + 1.85)], 9, Stuff(f'shaft{i}', (0.55, 0.36, 0.16), 0.5), at=(-X + 0.13, y, 0)))
        out.append(lathe([(0.0157, LOW + 0.4), (0.0152, LOW + 0.74)], 9, c, at=(-X + 0.13, y, 0)))
    out += [lathe([(0, 0), (0.2, 0), (0.2, 0.05), (0.17, 0.06), (0, 0.06)], 28, dark)]
    out[-1].rotation_euler.y, out[-1].location = math.radians(90), (-X, 0, 1.55)
    out += picture('clock', (-X + 0.066, 0, 1.55), (0.33, 0.33), 90, spare=(0.6, 0.54, 0.42))
    out += picture('poster0', (-X + 0.03, 2.1, 1.0), (0.7, 0.95), 90, frame=brass, spare=(0.35, 0.2, 0.09))
    # East: a leather sofa, a low table, paintings.
    out += [box((X - 0.5, 0.2, LOW + 0.24), (0.85, 2.1, 0.3), hide2, bevel=0.05, segments=3), box((X - 0.17, 0.2, LOW + 0.62), (0.26, 2.1, 0.62), hide, bevel=0.09, segments=4)]
    out += [box((X - 0.56, 0.2 + y, LOW + 0.44), (0.72, 0.66, 0.16), hide, bevel=0.055, segments=4) for y in (-0.68, 0, 0.68)]
    out += [box((X - 0.5, 0.2 + s * 1.12, LOW + 0.4), (0.86, 0.22, 0.5), hide, bevel=0.09, segments=4) for s in (-1, 1)]
    out += [box((X - 0.48, 0.2 + s * 0.98, LOW + 0.05), (0.7, 0.08, 0.1), dark) for s in (-1, 1)]
    out.append(box((X - 0.32, 0.72, LOW + 0.66), (0.14, 0.4, 0.4), red, bevel=0.05, segments=3, turn=18))
    out += [box((X - 1.35, 0.3, LOW + 0.42), (0.55, 0.9, 0.04), oak, bevel=0.01)] + [box((X - 1.35 + a * 0.22, 0.3 + b * 0.38, LOW + 0.2), (0.045, 0.045, 0.4), dark) for a in (-1, 1) for b in (-1, 1)]
    out += [box((X - 1.3, 0.5, LOW + 0.455), (0.2, 0.27, 0.025), red, turn=14), box((X - 1.31, 0.5, LOW + 0.48), (0.18, 0.25, 0.02), cream, turn=-6)]
    out += picture('paint0', (X - 0.03, 0.2, 1.05), (1.5, 0.85), -90, frame=brass, spare=(0.08, 0.12, 0.16))
    out += picture('paint1', (X - 0.03, 2.35, 0.95), (0.6, 0.8), -90, frame=oak, spare=(0.3, 0.12, 0.05))
    out += picture('poster1', (X - 0.03, -2.2, 0.98), (0.7, 0.95), -90, frame=oak, spare=(0.05, 0.12, 0.12))
    # The lamps on the walls.
    for x, y in ((-X, -1.12), (-X, 1.35), (X, -1.4), (X, 1.75)):
        s = -1 if x > 0 else 1
        out += [box((x + s * 0.02, y, 1.0), (0.03, 0.09, 0.2), brass, bevel=0.01), extrude([(x + s * 0.03, y, 0.95), (x + s * 0.12, y, 0.93), (x + s * 0.17, y, 0.99)], 0.009, brass), lathe([(0.05, 1.0), (0.085, 1.09), (0.09, 1.17), (0.075, 1.2)], 16, glow, at=(x + s * 0.17, y, 0)), lathe([(0, 1.0), (0.05, 1.0)], 16, glow, at=(x + s * 0.17, y, 0))]
    # Plants in the corners.
    for x, y in ((X - 0.45, -Y + 0.5), (-X + 0.45, Y - 0.5)):
        out.append(lathe([(0, LOW), (0.15, LOW), (0.2, LOW + 0.36), (0.18, LOW + 0.36), (0.16, LOW + 0.31), (0, LOW + 0.31)], 18, brass, at=(x, y, 0)))
        for i in range(17):
            a, l, up = i * 2.4, 0.42 + 0.3 * rnd.random(), 0.5 + 0.75 * rnd.random()
            pts = [(x + math.cos(a) * l * q * 0.75, y + math.sin(a) * l * q * 0.75, LOW + 0.3 + up * (q * 1.7 - q * q * 0.75)) for q in (0, 0.3, 0.6, 0.85, 1)]
            v, f = [], []
            for j, (q, w) in enumerate(zip(pts, (0.006, 0.03, 0.045, 0.032, 0.002))):
                v += [(q[0] - math.sin(a) * w, q[1] + math.cos(a) * w, q[2]), (q[0] + math.sin(a) * w, q[1] - math.cos(a) * w, q[2])]
                if j:
                    f.append((2 * j - 2, 2 * j - 1, 2 * j + 1, 2 * j))
            leaf = new('leaf', v, f, green, smooth=True)
            m = leaf.modifiers.new('t', 'SOLIDIFY')
            m.thickness = 0.003
            active(leaf)
            bpy.ops.object.modifier_apply(modifier='t')
            out.append(leaf)
    return out


def main(quick):
    clear()
    a, b = join(shell(), 'hall'), join(things(), 'things')
    box((0, 0, -0.12), (2.86, 1.6, 0.3), Stuff('table', (0.05, 0.14, 0.08), 0.9))
    for x in (-1.2, 0, 1.2):
        for y in (-0.6, 0.6):
            box((x, y, -0.5), (0.14, 0.14, 0.6), Stuff('leg', (0.09, 0.03, 0.02), 0.9))
    add_lamps(1.45)
    n = 40 if quick else 500
    side = 1024 if quick else 2048
    bake(a, (side, side), n, 'hall', angle=45)
    bake(b, (side, side), n, 'things', margin=4)
    export([a, b], 'room', quality=82)
    look([a, b], 'room', [((-2.6, 0, 0.5), (3, 0, 0.3)), ((2.6, 0, 0.5), (-3, 0, 0.3)), ((0, 1.9, 0.6), (0, -3, 0.5)), ((0, -1.9, 0.6), (0, 3, 0.5))])


if __name__ == '__main__' and 'room.py' in ' '.join(sys.argv):
    main('--quick' in sys.argv)
