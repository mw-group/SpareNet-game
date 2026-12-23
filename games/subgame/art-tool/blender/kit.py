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

import sculpt as S
from forge import Forge, count
from sculpt import Clay, bake, picture, save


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
