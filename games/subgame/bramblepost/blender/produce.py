"""Writes a list of models with bones into assets, one file each, and their look pictures. For the lands from the second on."""

import os
import sys

import bpy

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, "..", "..", "art-tool", "blender")]
import sculpt as S  # noqa: E402
import people  # noqa: E402
from people import person, resident_moves  # noqa: E402

# Several of them stand together on a phone, so a person has about 1300 triangles: body, head, and eyes with brows and mouth.
BODY, SKULL, MARKS = 640, 440, 220


def resident(name, look):
    """A maker for someone who stands and talks; `look` is what person() of people.py wants to know."""
    def make():
        bake = people.bake
        people.bake = lambda clay, part, step, faces, **k: bake(clay, part, step, MARKS if part == "marks" else faces, **k)
        arm = person(dict(dict(faces=BODY, skull=SKULL), name=name, **look))
        people.bake = bake
        resident_moves(arm)
        return arm, [("idle", 0, 40), ("talk", 0.4, 20), ("wave", 0.25, 0)], 2.3, 0.9
    return make


def produce(table):
    """`table` has a maker for every name; it gives the skeleton or None, the shots, the width of the picture and its middle.
    Names and `--look folder` come from the command line."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    look = args[args.index("--look") + 1] if "--look" in args else None
    for name in [a for a in args if a in table] or list(table):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S.MATERIALS.clear()
        arm, shots, size, mid = table[name]()
        path = os.path.join(here, "..", "assets", name + ".glb")
        S.save(path)
        print("MADE", name, os.path.getsize(path) // 1024, "KB", {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"})
        if look:
            S.picture(os.path.join(look, name + ".png"), arm, shots, (0, 35, 180), size, mid, 250, cols=6)
            shield = bpy.data.objects.get("shield")
            if shield:
                shield.hide_render = True
                S.picture(os.path.join(look, name + "-bare.png"), arm, shots[:1] + shots[-1:], (0,), size, mid, 250, cols=3)
