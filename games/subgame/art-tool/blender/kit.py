"""Makes a list of small models that do not move, one .glb each. A game's own script says what they look like.

    from kit import run
    run({'crate': (maker, 400, 3)}, folder, scale=0.4)

`maker(f, c)` puts hard pieces into the Forge `f` and soft ones into the Clay `c`; 400 is the number of faces of the soft
part, 3 the width of the picture. An entry may have a dict as its fourth part: soft=True lets colours run into each other,
step=0.02 sets how fine the soft part is worked out, shine=True keeps the colours at night, shade=0.3 how dark corners get, reach=0.3 how far that goes.
Names and `--look folder` come from the command line.
"""

import os
import sys

import bpy
import numpy as np

import sculpt as S
from forge import Forge, count
from sculpt import Clay, bake, picture, save


def sheet(name, xs, zs, height, color, stuff='solid'):
    """Land: a net of corners at (x, z) as high as `height(x, z)`, painted by `color(x, y, z, up)` with values from 0 to 1.
    `up` is 1 where the land is level. Both take whole rows of numbers at once. Call it from a maker."""
    x, z = (a.ravel() for a in np.meshgrid(np.asarray(xs, float), np.asarray(zs, float)))
    y, e, w = height(x, z), 0.05, len(xs)
    slope = np.hypot((height(x + e, z) - height(x - e, z)) / (2 * e), (height(x, z + e) - height(x, z - e)) / (2 * e))
    faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(zs) - 1) for i in range(w - 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(S.to_blender(np.stack([x, y, z], 1)).tolist(), [], [f[::-1] for f in faces])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    S.finish(ob, color(x, y, z, 1 / np.sqrt(1 + slope ** 2)), {}, stuff)
    return ob


def blend(a, b, t):
    """From colour a to colour b, one t for every corner."""
    t = np.clip(t, 0, 1)[:, None]
    return S.rgb(a) * (1 - t) + S.rgb(b) * t


def run(table, out, scale=1.0, view=205, high=3.4):
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    look = args[args.index('--look') + 1] if '--look' in args else None
    for name in [a for a in args if a in table] or [n for n in table if '--only' not in args]:
        fn, faces, size, *more = table[name]
        opt = more[0] if more else {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S.MATERIALS.clear()
        f, c = Forge(len(name) * 7 + sum(map(ord, name))), Clay()
        fn(f, c)
        soft = []
        if c.shapes:
            big = max(s['high'].max() for s in c.shapes) - min(s['low'].min() for s in c.shapes)
            soft = [bake(c, 'soft', opt.get('step', max(0.014, big / 90)), faces, noise=opt.get('noise', 0.03), shade=opt.get('shade', 0.7), crisp=not opt.get('soft'))]
            soft[0].vertex_groups.clear()
        if f.pieces:
            f.bake('hard', reach=opt.get('reach', min(0.6, size * 0.12)), others=soft)
        if opt.get('shine'):
            for m in bpy.data.materials:
                m.name = 'all_shine'
        meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        if look:
            ends = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
            picture(os.path.join(look, name + '.png'), None, (), (view,), size, (max(ends) + min(ends)) / 2, 300, 0, high, 1)
        for o in meshes:
            for v in o.data.vertices:
                v.co *= scale
        path = os.path.join(out, name + '.glb')
        save(path)
        print('MADE', name, os.path.getsize(path) // 1024, 'KB', count(meshes))
