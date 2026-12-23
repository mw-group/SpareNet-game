"""Blender 5.1. Run from this directory via node blender.mjs make.py
Default builds and verifies all eleven GLBs, the contact sheet, and notes.
Additional views: node blender.mjs make.py check, far or hero <name>.
One-off builds: node blender.mjs make.py export <name>.
Use 'verify' alone to test importing every GLB in clean Blender scenes.
"""
import sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import bpy
import atlas
from plants import build,limits
from render import render,material
from audit import check
from export import write
from verify import validate,reopen

def mesh_object(m,mat):
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(m.vert,[],m.tri)
    mesh.update()
    assert not mesh.validate()
    tex=mesh.uv_layers.new(name='UVMap')
    for p,c in zip(tex.data,m.uv):p.uv=c
    for p in mesh.polygons:p.use_smooth=True
    ob=bpy.data.objects.new('hard',mesh)
    ob.data.materials.append(mat)
    return ob

def notes(rows):
    content=['# Valley plants','',
        'All eleven GLBs embed the same opaque 512 × 512 JPEG. The double-sided material is `set`. Shells count connected parts before UV splits, including parts joined at a vertex.','',
        '| Model | Triangles | Limit | Shells |','| --- | ---: | ---: | ---: |']
    for name,(tris,shells) in rows.items():
        content.append(f'| {name} | {tris} | {limits[name]} | {shells} |')
    content.extend(['',
        'The sheet shows the plants at the soil line. The files retain the buried sections and the reference fern’s 0.295 m clearance above its origin.',
        '',
        'The sharpest bends in the grass and cabbage still look angular up close. Some wheat ears and flower stems become very thin when viewed edge-on.',
        '',
        'Rebuild from the project folder with `node blender.mjs make.py`.'])
    Path('out/notes.md').write_text('\n'.join(content)+'\n')

def run():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    args=[a for a in args if a!='--']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for path in ['out','tmp']:Path(path).mkdir(exist_ok=True)
    if args==['verify']:return reopen()
    if not args or 'atlas' in args or 'export' in args or not Path('tmp/atlas.jpg').is_file():
        atlas.bake()
    if args==['atlas']:return
    mat=material()
    objects={};stats={}
    names=[a for a in args if a in limits] or list(limits)
    for name in names:
        m=build(name)
        shells=check(m)
        ob=mesh_object(m,mat)
        objects[name]=ob
        if not args or 'export' in args:
            write(ob,name)
            stats[name]=(validate(name),shells)
    if len(stats)==len(limits):notes(stats)
    if not args:render(objects,'sheet')
    else:
        for mode in ('check','far','hero','sheet'):
            if mode in args:render(objects,mode)
run()
