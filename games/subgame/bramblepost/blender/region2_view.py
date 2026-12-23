"""A picture of the finished models of region 2 standing together, to judge size and colours. Makes nothing for the game.

    Blender -b --factory-startup -P region2_view.py -- <picture.png>
"""

import math
import os
import sys

import bpy
from mathutils import Euler, Vector

here = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
stock = {}


def ground(x, y):
    """A hollow that rises to the back; y goes away from the eye."""
    return 0.03 * max(0, y - 12) ** 1.35 + 0.5 * math.sin(x * 0.11) * math.cos(y * 0.09) + 0.0025 * x * x


def put(name, x, y, deg=0, size=1.0, up=0.0, action=None, second=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(here, "..", "assets", name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    top = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(top)
    for o in new:
        if o.parent is None:
            o.parent = top
        if o.type == "ARMATURE" and action:
            for a in bpy.data.actions:
                if a.name.split(".")[0].split("_")[0] == action and a in [s.action for t in o.animation_data.nla_tracks for s in t.strips]:
                    for t in list(o.animation_data.nla_tracks):
                        o.animation_data.nla_tracks.remove(t)
                    o.animation_data.action = a
                    break
    top.location = (x, y, ground(x, y) + up)
    top.rotation_euler = Euler((0, 0, math.radians(deg)))
    top.scale = (size,) * 3
    return top


# land
n = 60
verts = [((i / n - 0.5) * 120, j / n * 110 - 14, 0) for j in range(n + 1) for i in range(n + 1)]
verts = [(x, y, ground(x, y)) for x, y, _ in verts]
mesh = bpy.data.meshes.new("land")
mesh.from_pydata(verts, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)])
layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
for i, (x, y, z) in enumerate(verts):
    road = math.exp(-((x + 4 * math.sin(y * 0.12)) / 2.2) ** 2)
    t = 0.5 + 0.5 * math.sin(x * 0.31 + 2 * math.sin(y * 0.2)) * math.cos(y * 0.27)
    a, b, r = (0.19, 0.24, 0.10), (0.27, 0.13, 0.27), (0.33, 0.33, 0.38)
    layer.data[i].color = [*((a[k] * (1 - t) + b[k] * t) * (1 - road) + r[k] * road for k in range(3)), 1]
land = bpy.data.objects.new("land", mesh)
bpy.context.collection.objects.link(land)

put("m2-winder", 15, 34, 20)
w = put("m2-wheel", 15 + math.sin(math.radians(20)) * 3.2, 34 - math.cos(math.radians(20)) * 3.2, 20, up=14.3)
put("m2-house-a", -11, 13, 35); put("m2-house-b", -13, 27, 60); put("m2-house-a", 9, 17, -40)
put("m2-mouth", 27, 24, -25); put("m2-rail", 24.5, 18.6, -25); put("m2-rail", 22, 13.2, -25); put("m2-tub-full", 22.6, 14.6, -25, up=0.2)
put("m2-heap", 33, 13); put("m2-crane", 16, 11, -60); put("m2-saw", 13, 7.5, 20); put("m2-peat", -9, 6); put("m2-peat", -11.5, 5)
put("m2-gatepost", 0, 24, 0); put("m2-slab-c", -26, 20, 20); put("m2-slab-a", -21, 10, -30); put("m2-slab-b", -17, 7, 60); put("m2-slab-c", -34, 46, 70, 1.3); put("m2-far-slab", 40, 60, 0, 1.6)
put("m2-bent", -18, 15, 0, 1.2); put("m2-bent", 6, 25, 20, 1.1); put("m2-bent", -6, 36, 10, 1.3); put("m2-far-bent", -20, 55, 0, 1.3); put("m2-far-bent", 5, 60, 0, 1.4)
put("m2-lamp", 3.4, 7, 200); put("m2-flame", 3.4, 7, 200); put("m2-lamp", -3.2, 18, 20); put("m2-flame", -3.2, 18, 20)
put("m2-berthe", 5.4, 4, 25, action="talk", second=0.4); put("m2-orlo", 2.2, 3.4, -20, action="idle"); put("m2-ebba", -7, 4, 30, action="idle"); put("m2-nils", -3.8, 1.6, 20, action="wave"); put("m2-goat", -2.2, 0.8, 60, action="idle", second=0.9)
put("m2-crab", 11.5, 1.5, 30, action="notice", second=0.32); put("m2-lantern", -13, 2, 20, action="idle")
for i in range(150):
    a, r = i * 2.4, 3.2 * i ** 0.5
    x, y = r * math.sin(a), 12 + r * math.cos(a)
    if abs(x + 4 * math.sin(y * 0.12)) > 2.6 and y > -4:
        put(("m2-heather-a", "m2-heather-b", "m2-heather-a", "m2-gorse", "m2-cotton")[i % 5], x, y, i * 40, 1.0 + 0.3 * math.sin(i))

s = bpy.context.scene
s.frame_set(8)
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light, sh.color_type, sh.background_type = "FLAT", "VERTEX", "WORLD"
s.world = bpy.data.worlds.new("w")
s.world.color = (0.42, 0.5, 0.66)
s.view_settings.view_transform = "Standard"
s.render.resolution_x, s.render.resolution_y = 1600, 900
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.collection.objects.link(cam)
cam.data.lens = 30
cam.location = (0, -15, 6.5)
cam.rotation_euler = (Vector((1, 16, 4.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
s.camera = cam
s.render.filepath = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
bpy.ops.render.render(write_still=True)
print("MADE", s.render.filepath)
