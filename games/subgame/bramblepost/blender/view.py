"""Pictures of the finished models of one region standing together, to judge size and colours. Makes nothing for the game.

    Blender -b --factory-startup -P view.py -- <region, 2 to 5> <picture.png>
"""

import math
import os
import sys

import bpy
from mathutils import Euler, Vector

here = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)


def ground(x, y):
    """Height of the land; every region sets its own `height`."""
    return height(x, y)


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


def land(color, wide=120, deep=110, n=60, near=-14):
    """`color(x, y, z)` gives red, green, blue of the ground."""
    verts = [((i / n - 0.5) * wide, j / n * deep + near) for j in range(n + 1) for i in range(n + 1)]
    verts = [(x, y, ground(x, y)) for x, y in verts]
    mesh = bpy.data.meshes.new("land")
    mesh.from_pydata(verts, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)])
    layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, p in enumerate(verts):
        layer.data[i].color = [*color(*p), 1]
    bpy.context.collection.objects.link(bpy.data.objects.new("land", mesh))


def water(level, near, far, wide=160):
    """A flat sea from colour `near` at the eye to `far` at the horizon."""
    mesh = bpy.data.meshes.new("sea")
    mesh.from_pydata([(-wide, -20, level), (wide, -20, level), (wide, 200, level), (-wide, 200, level)], [], [(0, 1, 2, 3)])
    layer = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate((near, near, far, far)):
        layer.data[i].color = [*c, 1]
    bpy.context.collection.objects.link(bpy.data.objects.new("sea", mesh))


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(a[k] * (1 - t) + b[k] * t for k in range(3))


def region2():
    global height
    height = lambda x, y: 0.03 * max(0, y - 12) ** 1.35 + 0.5 * math.sin(x * 0.11) * math.cos(y * 0.09) + 0.0025 * x * x  # noqa: E731

    def color(x, y, z):
        road = math.exp(-((x + 4 * math.sin(y * 0.12)) / 2.2) ** 2)
        return mix(mix((0.19, 0.24, 0.10), (0.27, 0.13, 0.27), 0.5 + 0.5 * math.sin(x * 0.31 + 2 * math.sin(y * 0.2)) * math.cos(y * 0.27)), (0.33, 0.33, 0.38), road)
    land(color)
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
    return (0, -15, 6.5), (1, 16, 4.2), (0.42, 0.5, 0.66)


def region3():
    global height
    height = lambda x, y: 1.5 - 0.075 * (x + 5) * (1 if x > -5 else 0.45) + 0.35 * math.sin(x * 0.23 + 1) * math.cos(y * 0.17) - 0.02 * max(0, y - 25)  # noqa: E731

    def color(x, y, z):
        return mix(mix((0.42, 0.36, 0.22), (0.72, 0.57, 0.33), (z + 0.6) / 1.6), (0.36, 0.42, 0.16), (z - 1.9) / 1.3)
    land(color, n=80)
    water(0.35, (0.10, 0.44, 0.42), (0.10, 0.34, 0.46))
    put("m3-seamark", 27, 44, 8, up=0.6 - height(27, 44)); put("m3-bell", 27 + 1.55, 44, 98, up=14.7 + 0.6 - height(28.55, 44))
    put("m3-house-a", 11, 19, -20, up=-height(11, 19)); put("m3-house-b", 22, 27, -40, up=-height(22, 27)); put("m3-house-a", 5, 33, 15, up=-height(5, 33))
    put("m3-jetty", 13, 9, 70, up=-height(13, 9)); put("m3-rowboat", 9.5, 4.6, 60, up=0.2 - height(9.5, 4.6)); put("m3-rowboat", 2.5, 8, 150)
    put("m3-net", -4, 11, 20); put("m3-net", -7.5, 14, 40); put("m3-trap", -1.8, 6.6, 30); put("m3-trap", -2.8, 7.8, 80); put("m3-wreck", -13, 27, 30)
    put("m3-gate", -21, 38, 25); put("m3-wall-long", -27, 35.5, 25); put("m3-wall-end", -15.5, 41, 25); put("m3-shutter", -27, 34.6, 25, up=1.4); put("m3-wall-low", -31, 30, 100)
    put("m3-stack-b", 36, 24, 0, up=-height(36, 24)); put("m3-stack-a", 31, 17, 40, up=-height(31, 17)); put("m3-stack-c", 17, 3, 0, up=-0.4 - height(17, 3)); put("m3-stack-b", 48, 60, 90, 1.5, up=-height(48, 60))
    put("m3-buoy", 21, 10, up=0.4 - height(21, 10)); put("m3-tidepost", 6, 13, 0); put("m3-snail", -6.5, 3.2, 20, 0.8); put("m3-shells", -1, 0.4, 10); put("m3-drift", 3.6, 1.5, 20)
    for x, y, k in ((-13, 13, 1), (-18, 20, 1.2), (-10, 34, 1.1), (-24, 12, 1.1)):
        put("m3-pine", x, y, 40 * x, k)
    put("m3-far-pine", -30, 52, 0, 1.3); put("m3-far-house-a", 14, 62, 20, up=-height(14, 62))
    put("m3-femke", -3.6, 5.4, 20, action="idle"); put("m3-joost", 0.9, 5, -15, action="wave"); put("m3-mirre", -4.6, 1.6, 25, action="talk")
    put("m3-crab", 5.2, -0.6, -20, action="idle"); put("m3-gull", 8, 8.5, -30, up=4, action="fly")
    for i in range(80):
        a, r = i * 2.4, 3.0 * i ** 0.5
        x, y = -14 + r * math.sin(a), 12 + r * math.cos(a)
        if height(x, y) > 1.5 and y > -3:
            put("m3-dune", x, y, i * 40, 1.0 + 0.3 * math.sin(i))
        elif 0.1 < height(x, y) < 0.7 and y > -3:
            put("m3-weed", x, y, i * 40)
    return (0, -15, 6.5), (3, 16, 4.0), (0.5, 0.72, 0.84)



def region4():
    global height
    height = lambda x, y: 0.055 * max(0, y - 8) ** 1.25 + 0.0045 * (x - 2) ** 2 + 0.4 * math.sin(x * 0.21 + 1) * math.cos(y * 0.15)  # noqa: E731

    def color(x, y, z):
        way = math.exp(-((x - 2 + 4 * math.sin(y * 0.11)) / 2.0) ** 2)
        return mix(mix((0.80, 0.88, 0.96), (0.62, 0.74, 0.88), 0.5 + 0.5 * math.sin(x * 0.27 + y * 0.2)), (0.55, 0.56, 0.62), 0.55 * way)
    land(color, n=80)
    put("m4-station", 9, 46, -20, 1.0); put("m4-bullwheel", 9, 46, -20, up=8.6); put("m4-sock", 9 + 0.7, 49.8, 20, up=15.3)
    put("m4-mast", 1, 24, 160); put("m4-mast", 17, 26, 30)
    put("m4-cabin", 12, 21, 25, up=8.4); put("m4-cabin", -4, 14, -20, up=6.5)
    put("m4-house-a", -13, 17, 30); put("m4-house-b", -20, 27, 40); put("m4-house-a", 17, 13, -45); put("m4-sled", -7, 8.5, 50)
    put("m4-fall", 28, 36, -30); put("m4-rock-b", 33, 34, 0, 1.4); put("m4-rock-b", 23.5, 38, 60, 1.3); put("m4-rock-a", 12, 5.5, 20); put("m4-rock-c", 9.4, 4.6, 80); put("m4-rock-a", -26, 14, 200, 1.2)
    put("m4-gate", -27, 40, 30); put("m4-wall-long", -33.5, 36, 30); put("m4-wall-end", -21.5, 43, 30); put("m4-pillar", -24, 34)
    put("m4-lever-base", 4.8, 8.6, 200); put("m4-lever", 4.8, 8.6, 200, up=1.0); put("m4-cairn", -1.4, 12); put("m4-flags", 11, 11, 15); put("m4-whirl", 7, 15.5); put("m4-whirl-sails", 7, 15.5, 10, up=3.0)
    put("m4-snowman", -5.6, 3.6, 25); put("m4-fence", -13, 8, -20); put("m4-fence", -17, 9.4, -20); put("m4-drift", 6.5, 2, 20); put("m4-drift", -11, 3, 80)
    for x, y, k in ((-9, 22, 1), (-17, 13, 1.1), (-24, 21, 1.3), (22, 19, 1.2), (25, 25, 1.4), (14, 30, 1), (-12, 34, 1.2), (20, 7, 1.1), (-30, 26, 1.5), (30, 16, 1.4)):
        put("m4-fir", x, y, 30 * x, k)
    for i in range(16):
        put("m4-far-fir", -45 + 6 * i, 58 + 5 * math.sin(i * 2), 0, 1.4)
    put("m4-halvar", 2.6, 4.2, 15, action="talk", second=0.4); put("m4-signe", -9.6, 10.6, 30, action="wave"); put("m4-tove", -4.1, 1.8, 30, action="idle")
    put("m4-boar", 7.6, -1.5, -35, action="idle"); put("m4-owl", 4.5, 3, -20, up=3.4, action="fly")
    for i in range(70):
        a, r = i * 2.4, 3.3 * i ** 0.5
        x, y = r * math.sin(a), 10 + r * math.cos(a)
        if abs(x - 2 + 4 * math.sin(y * 0.11)) > 2.6 and y > -4:
            put(("m4-tuft", "m4-tuft", "m4-star")[i % 3], x, y, i * 40, 1.1 + 0.3 * math.sin(i))
    return (0, -15, 6.5), (1, 16, 4.6), (0.45, 0.66, 0.86)


def region5():
    global height
    height = lambda x, y: 0.0035 * (x - 1) ** 2 + 0.25 * math.sin(x * 0.2 + 1) * math.cos(y * 0.15)  # noqa: E731

    def color(x, y, z):
        way = math.exp(-((x - 1 + 2 * math.sin(y * 0.14)) / 3.0) ** 2)
        return mix(mix((0.40, 0.17, 0.22), (0.62, 0.36, 0.34), 0.5 + 0.5 * math.sin(x * 0.27 + y * 0.2)), (0.86, 0.76, 0.60), way)
    land(color, n=80)
    put("m5-front", 3, 36, 0); put("m5-hand", 3, 33.55, 40, up=9.6); put("m5-hand", 3, 33.5, 170, 0.7, up=9.6); put("m5-oldest", -52, 150, 10, up=-4 - height(-52, 150))
    put("m5-root-a", 1, 19, 10, 1.1); put("m5-root-b", -13, 25, 40, 1.3); put("m5-root-b", 21, 27, 200, 1.4); put("m5-root-c", 18, 16, -30); put("m5-root-c", -22, 16, 40, 1.3)
    put("m5-shelf", -9.5, 9, 35); put("m5-shelf-low", 10.8, 8.6, -30); put("m5-desk", 6.2, 6.4, -20); put("m5-chute", 12.6, 12, -30); put("m5-trolley", -4.8, 4.4, 40)
    put("m5-heap-b", -10, 4.2, 0); put("m5-heap-a", 9.4, 2.8, 20); put("m5-heap-a", -4, 12, 80); put("m5-loose", 0.4, 1.4); put("m5-loose", 3.2, 9, 50); put("m5-loose", -2, 7, 100)
    put("m5-pillar", -5.4, 27); put("m5-pillar", 7.4, 27); put("m5-wall-high", -14.5, 33, 20); put("m5-wall-long", 17.5, 33, -15); put("m5-arch", -20.5, 30, 25); put("m5-stairs", 25, 22, -60)
    for x, y, k in ((-7.5, 17, 1.1), (9.5, 19, 1.2), (-16, 12, 1.2), (15.5, 7, 1.1), (-25, 24, 1.4), (27, 32, 1.4)):
        put("m5-tree", x, y, 30 * x, k)
    for i in range(14):
        put("m5-far-tree", -42 + 6.5 * i, 56 + 4 * math.sin(i * 2), 0, 1.7)
    put("m5-jorun", 4.0, 3.6, -15, action="talk", second=0.4); put("odila", 1.8, 2.6, 25, action="idle"); put("m5-letter", 2.9, 2.0, -10, 1.0, up=1.5)
    put("m4-owl", -3, 11, 20, up=4.4, action="fly")
    for i in range(80):
        a, r = i * 2.4, 2.9 * i ** 0.5
        x, y = r * math.sin(a), 9 + r * math.cos(a)
        if abs(x - 1 + 2 * math.sin(y * 0.14)) > 3.4 and y > -4:
            put(("m5-grass", "m5-grass", "m5-rose", "m5-sapling")[i % 4], x, y, i * 40, 1.1 + 0.3 * math.sin(i))
    return (0, -15, 6.5), (1.5, 16, 5.0), (0.93, 0.74, 0.66)

number, path = sys.argv[sys.argv.index("--") + 1:][:2]
eye, aim, sky = globals()["region" + number]()
s = bpy.context.scene
s.frame_set(8)
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light, sh.color_type, sh.background_type = "FLAT", "VERTEX", "WORLD"
s.world = bpy.data.worlds.new("w")
s.world.color = sky
s.view_settings.view_transform = "Standard"
s.render.resolution_x, s.render.resolution_y = 1600, 900
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.collection.objects.link(cam)
cam.data.lens = 30
cam.location = eye
cam.rotation_euler = (Vector(aim) - cam.location).to_track_quat("-Z", "Y").to_euler()
s.camera = cam
s.render.filepath = os.path.abspath(path)
bpy.ops.render.render(write_still=True)
print("MADE", s.render.filepath)
