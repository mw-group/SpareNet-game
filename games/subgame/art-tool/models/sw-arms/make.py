"""Build both game assets and the sheet using node blender.mjs make.py.

The two original inputs for the artwork are concept.png and swatches.png.
The design is transcribed into forms.py and paint.py. Only swatches.png
and the supplied GLB references are needed at build time.
Optional arguments: inspect (mesh only), fast (no sheet), draft (5 samples),
proof (extra turnarounds). Use proof fast to render only the checks.
"""
import os
import sys
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0, str(here))
from forms import maul, pole
from check import all_models
import paint, pack, stage


def create(model):
    data = bpy.data.meshes.new(model.name)
    data.from_pydata(np.array(model.P) * .001, [], model.F)
    u = data.uv_layers.new(name='Ink')
    uv = (np.array(model.T) / 512) * [1,-1] + [0,1]
    u.data.foreach_set('uv', uv.astype('f').ravel())
    data.update()

    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_contiguous for e in bm.edges)
    bm.to_mesh(data)
    data.update()
    bv = BVHTree.FromBMesh(bm)
    tris = [set(p.vertices) for p in data.polygons]
    faces = [(a,b) for a,b in bv.overlap(bv) if a < b and not tris[a] & tris[b]]
    print(model.name, len(model.P), 'vertices', len(model.F), 'triangles', len(faces), 'intersections')
    assert not faces, faces[:10]
    bm.free()

    obj = bpy.data.objects.new(model.name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def notes():
    f,n,g,m = all_models()
    Path('out/notes.md').write_text(f"""# The Weighing Gate

| Asset | Triangles | Closed shells | Grip diameter |
| --- | ---: | ---: | ---: |
| sw-maul | {f} | {n} | 40 mm |
| sw-pole | {g} | {m} | 39 mm |

Each GLB embeds the same 512 × 512 JPEG atlas. The pole’s three loose shells are the three interlocked links. Both weapons use the right-hand grip as the origin.

The close-ups show the rope turns painted over shaped ridges. I’d like more depth where they pass over the maul’s shoulders. The last link loses its open shape when seen edge-on.

Rebuild with `node blender.mjs make.py`.
""", encoding='utf8')


def main(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for directory in ['out','tmp']:
        Path(directory).mkdir(exist_ok=True)
    weapons = [create(m) for m in (maul(), pole())]
    if 'inspect' in args:
        return

    paint.bake()
    for ob in weapons:
        pack.export(ob)
        bpy.context.collection.objects.unlink(ob)
    notes()
    if 'proof' in args:
        stage.proof()
    if 'fast' not in args:
        stage.sheet(5 if 'draft' in args else 36)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
