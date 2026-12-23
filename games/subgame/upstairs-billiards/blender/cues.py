"""The four cues, tip at 0, 0, 0 and the handle along the game's -z (Blender +y), with their light painted on.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P cues.py [-- --quick]
"""
import math
import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from room import Stuff, bake, box, clear, export, join, lathe, look, metal, wood  # noqa: E402

LONG = 1.46


def cue(name, points, wrap, ring, n):
    """Tip, ferrule, shaft, joint, forearm with points, wrap, butt."""
    clear()
    maple = wood('maple', (0.62, 0.40, 0.19), (0.48, 0.28, 0.12), 3, 'z')
    fore, metal_ring = wood('fore', *points, 3, 'z'), metal('ring', ring, 0.25)
    chalk, ivory, black = Stuff('tip', (0.03, 0.16, 0.34), 0.9), Stuff('ivory', (0.8, 0.74, 0.62), 0.35), Stuff('end', (0.01, 0.01, 0.011), 0.6)

    def part(profile, stuff):
        return lathe([(r, z) for r, z in profile], 20, stuff)
    parts = [
        part([(0.0, 0.0), (0.0035, 0.0006), (0.0056, 0.0028), (0.0063, 0.0065), (0.0063, 0.008)], chalk),
        part([(0.0063, 0.008), (0.0064, 0.03)], ivory),
        part([(0.0064, 0.03), (0.0068, 0.25), (0.0088, 0.55), (0.0104, 0.735)], maple),
        part([(0.0104, 0.735), (0.0109, 0.737), (0.0109, 0.75), (0.0105, 0.752)], metal_ring),
        part([(0.0105, 0.752), (0.0125, 1.0)], fore),
        part([(0.0125, 1.0), (0.0129, 1.002), (0.0129, 1.008), (0.0126, 1.01)], metal_ring),
        part([(0.0126, 1.01), (0.0142, 1.3)], Stuff('wrap', wrap, 0.9)),
        part([(0.0142, 1.3), (0.0146, 1.302), (0.0146, 1.308), (0.0143, 1.31)], metal_ring),
        part([(0.0143, 1.31), (0.0149, 1.43)], fore),
        part([(0.0149, 1.43), (0.0149, 1.452), (0.012, LONG), (0.0, LONG)], black),
    ]
    # Long points of the pale wood run into the dark one.
    for a in range(4):
        w = a * math.pi / 2 + 0.4
        v, f = [], []
        for i in range(9):
            k = i / 8
            r, half = 0.01065 + 0.0019 * k * 0.8 + 0.00008, 0.62 * (1 - k)
            for s in (-1, 0, 1):
                v.append((math.cos(w + s * half) * r, math.sin(w + s * half) * r, 0.753 + 0.2 * k))
            if i:
                b = 3 * i
                f += [(b - 3, b - 2, b + 1, b), (b - 2, b - 1, b + 2, b + 1)]
        from room import new
        parts.append(new('point', v, f, maple, smooth=True))
    ob = join(parts, name)
    # Lying under the lamps, handle towards the player (Blender +y is the game's -z).
    ob.rotation_euler.x = math.radians(-90)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    for x in (-0.5, 0.5):
        l = bpy.data.lights.new('l', 'AREA')
        l.shape, l.size, l.size_y, l.energy, l.color = 'RECTANGLE', 0.5, 1.8, 13, (1, 0.86, 0.66)
        o = bpy.data.objects.new('l', l)
        o.location, o.rotation_euler = (x, 0.7, 1.0), (0, math.atan2(x, 1.0), 0)
        bpy.context.scene.collection.objects.link(o)
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.4, 0.3, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
    bake(ob, (512, 512), n, name, angle=70)
    export([ob], name, quality=88)
    look([ob], name, [((0.25, 0.75, 0.6), (0, 0.72, 0))])


if __name__ == '__main__':
    n = 64 if '--quick' in sys.argv else 300
    cue('cue-maple', ((0.12, 0.035, 0.016), (0.05, 0.014, 0.008)), (0.012, 0.045, 0.03), (0.8, 0.52, 0.2), n)
    cue('cue-ebony', ((0.02, 0.016, 0.015), (0.008, 0.006, 0.006)), (0.16, 0.015, 0.025), (0.75, 0.74, 0.72), n)
    cue('cue-sea', ((0.02, 0.10, 0.16), (0.008, 0.045, 0.08)), (0.02, 0.022, 0.035), (0.8, 0.79, 0.76), n)
    cue('cue-plum', ((0.18, 0.022, 0.075), (0.08, 0.008, 0.032)), (0.05, 0.03, 0.02), (0.85, 0.6, 0.26), n)
